"""
Orchestrator Agent - Coordinates the multi-agent workflow
"""
import time
from typing import Optional
from pathlib import Path

from app.agents.base import BaseAgent
from app.agents.document_processor import DocumentProcessorAgent
from app.agents.context_analyzer import ContextAnalyzerAgent
from app.agents.test_generator import TestCaseGeneratorAgent
from app.agents.validator import ValidatorAgent
from app.agents.export_agent import ExportAgent
from app.agents.bdd_converter import BDDConverterAgent
from app.agents.step_definition_generator import StepDefinitionGeneratorAgent
from app.models.schemas import (
    AgentContext, InputType, ExportFormat,
    GenerateResponse, ExportResponse
)
from app.core.config import settings


class OrchestratorAgent(BaseAgent):
    """
    Orchestrator coordinates the entire test case generation workflow
    """
    
    def __init__(self):
        super().__init__("Orchestrator")
        
        # Initialize all agents
        self.document_processor = DocumentProcessorAgent()
        self.context_analyzer = ContextAnalyzerAgent()
        self.test_generator = TestCaseGeneratorAgent(self.context_analyzer)
        self.validator = ValidatorAgent()
        self.export_agent = ExportAgent()
        self.bdd_converter = BDDConverterAgent()
        self.step_definition_generator = StepDefinitionGeneratorAgent()
        
        self.logger.info("Orchestrator initialized with all agents")
    
    async def execute(self, context: AgentContext) -> AgentContext:
        """
        Execute the complete workflow
        
        Workflow:
        1. Document Processing (handles multiple files if present)
        2. Context Analysis (RAG)
        3. Test Case Generation
        4. Validation
        """
        
        start_time = time.time()
        
        try:
            # Step 1: Process document(s)
            if 'multiple_files' in context.metadata:
                # Process multiple files
                file_paths = context.metadata['multiple_files']
                self.logger.info(f"Step 1: Processing {len(file_paths)} documents")
                
                all_content = []
                for i, file_path in enumerate(file_paths, 1):
                    self.logger.info(f"Processing file {i}/{len(file_paths)}: {file_path}")
                    temp_context = AgentContext(
                        session_id=context.session_id,
                        input_type=context.input_type,
                        raw_content=file_path,
                        metadata=context.metadata.copy()
                    )
                    temp_context = await self.document_processor.run(temp_context)
                    if temp_context.processed_content:
                        all_content.append(temp_context.processed_content)
                
                # Combine all processed content
                context.processed_content = "\n\n=== COMBINED CONTENT FROM MULTIPLE FILES ===\n\n".join(all_content)
                self.logger.info(f"Combined content from {len(all_content)} files")
            else:
                # Single document processing
                self.logger.info(f"Step 1: Processing document (type: {context.input_type})")
                context = await self.document_processor.run(context)
            
            if not context.processed_content:
                raise ValueError("Document processing failed - no content extracted")
            
            # Step 2: Analyze context using RAG
            self.logger.info("Step 2: Analyzing context with RAG")
            context = await self.context_analyzer.run(context)
            
            if not context.features:
                self.logger.warning("No features extracted, using generic feature")
                context.features = ["General Functionality"]
            
            # Step 3: Generate test cases
            self.logger.info("Step 3: Generating test cases")
            context = await self.test_generator.run(context)
            
            if not context.test_cases:
                raise ValueError("Test case generation failed - no test cases created")
            
            # Step 4: Validate test cases
            self.logger.info("Step 4: Validating test cases")
            context = await self.validator.run(context)
            
            # Step 5: Convert to BDD format (optional, doesn't affect main flow)
            self.logger.info("Step 5: Converting to BDD format")
            try:
                context = await self.bdd_converter.run(context)
                bdd_count = context.metadata.get('bdd_feature_count', 0)
                self.logger.info(f"BDD conversion successful: {bdd_count} feature files")
                
                # Step 6: Generate Java step definitions from BDD features
                if context.metadata.get('bdd_features'):
                    self.logger.info("Step 6: Generating Java step definitions")
                    try:
                        context = await self.step_definition_generator.execute(context)
                        step_def_count = len(context.metadata.get('step_definitions', {}))
                        self.logger.info(f"Generated {step_def_count} Java step definition files")
                    except Exception as e:
                        self.logger.error(f"Step definition generation failed: {str(e)}", exc_info=True)
                        context.metadata['step_definition_error'] = str(e)
                        
            except Exception as e:
                self.logger.error(f"BDD conversion failed: {str(e)}", exc_info=True)
                # Don't fail the whole workflow if BDD conversion fails
                context.metadata['bdd_conversion_error'] = str(e)
            
            # Calculate processing time
            processing_time = time.time() - start_time
            context.metadata['processing_time'] = processing_time
            context.metadata['status'] = 'completed'
            
            self.logger.info(
                f"Workflow completed in {processing_time:.2f}s. "
                f"Generated {len(context.test_cases)} test cases."
            )
            
            return context
            
        except Exception as e:
            self.logger.error(f"Workflow failed: {str(e)}")
            context.metadata['status'] = 'failed'
            context.metadata['error'] = str(e)
            context.metadata['processing_time'] = time.time() - start_time
            raise
    
    async def generate_test_cases(
        self,
        input_type: InputType,
        content: Optional[str] = None,
        file_path: Optional[str] = None,
        session_id: Optional[str] = None,
        metadata: dict = None
    ) -> GenerateResponse:
        """
        Main entry point for generating test cases
        
        Args:
            input_type: Type of input
            content: Text content or URL (for text/url inputs)
            file_path: Path to uploaded file (for file inputs)
            session_id: Session identifier
            metadata: Additional metadata
            
        Returns:
            GenerateResponse with test cases
        """
        
        import uuid
        if not session_id:
            session_id = str(uuid.uuid4())
        
        # Create context
        context = AgentContext(
            session_id=session_id,
            input_type=input_type,
            metadata=metadata or {}
        )
        
        # Set content based on input type
        if input_type in [InputType.TEXT, InputType.URL]:
            context.raw_content = content
        elif file_path:
            context.raw_content = file_path
        
        # Add any additional metadata
        if metadata:
            context.metadata.update(metadata)
        
        try:
            # Execute workflow
            context = await self.execute(context)
            
            # Create response
            response = GenerateResponse(
                session_id=session_id,
                status="success",
                message=f"Successfully generated {len(context.test_cases)} test cases",
                test_cases=context.test_cases,
                total_count=len(context.test_cases),
                processing_time=context.metadata.get('processing_time'),
                metadata=context.metadata
            )
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error in generate_test_cases: {str(e)}")
            
            return GenerateResponse(
                session_id=session_id,
                status="error",
                message=f"Failed to generate test cases: {str(e)}",
                test_cases=[],
                total_count=0,
                metadata={'error': str(e)}
            )
    
    async def export_test_cases(
        self,
        session_id: str,
        test_cases: list,
        export_format: ExportFormat = ExportFormat.EXCEL,
        include_metadata: bool = True
    ) -> ExportResponse:
        """
        Export test cases to file
        
        Args:
            session_id: Session identifier
            test_cases: List of test cases to export
            export_format: Export format (excel or csv)
            include_metadata: Include metadata in export
            
        Returns:
            ExportResponse with file details
        """
        
        try:
            # Export using export agent
            file_path = await self.export_agent.export_to_file(
                test_cases=test_cases,
                session_id=session_id,
                export_format=export_format,
                include_metadata=include_metadata
            )
            
            # Get file info
            file_path_obj = Path(file_path)
            file_name = file_path_obj.name
            file_size = file_path_obj.stat().st_size
            
            # Create download URL (relative to export directory)
            download_url = f"/api/v1/download/{file_name}"
            
            return ExportResponse(
                session_id=session_id,
                download_url=download_url,
                format=export_format,
                file_name=file_name,
                file_size=file_size
            )
            
        except Exception as e:
            self.logger.error(f"Error exporting test cases: {str(e)}")
            raise
    
    async def export_bdd_features(
        self,
        session_id: str,
        bdd_features: dict = None
    ) -> ExportResponse:
        """
        Export test cases as BDD feature files
        
        Args:
            session_id: Session identifier
            bdd_features: Dict of feature files
            
        Returns:
            ExportResponse with ZIP file containing all .feature files
        """
        
        try:
            import zipfile
            import tempfile
            import shutil
            
            # Validate input
            if not bdd_features:
                raise ValueError("No BDD features provided for export")
            
            # Create temp directory for feature files
            temp_dir = Path(tempfile.mkdtemp())
            
            # Write each feature file
            feature_files = []
            for filename, content in bdd_features.items():
                feature_path = temp_dir / filename
                with open(feature_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                feature_files.append(feature_path)
                self.logger.info(f"Created feature file: {filename}")
            
            # Create ZIP file
            exports_dir = Path(settings.EXPORT_DIR)
            exports_dir.mkdir(parents=True, exist_ok=True)
            
            zip_filename = f"bdd_features_{session_id}.zip"
            zip_path = exports_dir / zip_filename
            
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for feature_file in feature_files:
                    zipf.write(feature_file, feature_file.name)
            
            # Clean up temp directory
            shutil.rmtree(temp_dir)
            
            # Get file info
            file_size = zip_path.stat().st_size
            download_url = f"/api/v1/download/{zip_filename}"
            
            self.logger.info(f"BDD features exported: {len(bdd_features)} files, {file_size} bytes")
            
            return ExportResponse(
                session_id=session_id,
                download_url=download_url,
                format=ExportFormat.BDD,
                file_name=zip_filename,
                file_size=file_size,
                total_cases=len(bdd_features)
            )
            
        except Exception as e:
            self.logger.error(f"BDD export failed: {str(e)}")
            raise
    
    async def export_step_definitions(
        self,
        session_id: str,
        step_definitions: dict
    ) -> ExportResponse:
        """
        Export Java step definitions as ZIP file
        
        Args:
            session_id: Session identifier
            step_definitions: Dict of Java step definition files
            
        Returns:
            ExportResponse with ZIP file containing all .java files
        """
        
        try:
            import zipfile
            from datetime import datetime
            
            # Validate input
            if not step_definitions:
                raise ValueError("No step definitions provided for export")
            
            # Create export directory if it doesn't exist
            exports_dir = Path(settings.EXPORT_DIR)
            exports_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            zip_filename = f"step_definitions_{session_id}_{timestamp}.zip"
            zip_path = exports_dir / zip_filename
            
            # Create ZIP file with step definitions in stepdefinitions/ folder
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for filename, content in step_definitions.items():
                    zipf.writestr(f"stepdefinitions/{filename}", content)
                    self.logger.info(f"Added to ZIP: stepdefinitions/{filename}")
            
            # Get file info
            file_size = zip_path.stat().st_size
            download_url = f"/api/v1/download/{zip_filename}"
            
            self.logger.info(
                f"Step definitions exported: {len(step_definitions)} files, {file_size} bytes"
            )
            
            return ExportResponse(
                session_id=session_id,
                download_url=download_url,
                format=ExportFormat.CSV,  # Reuse existing enum
                file_name=zip_filename,
                file_size=file_size,
                total_cases=len(step_definitions)
            )
            
        except Exception as e:
            self.logger.error(f"Step definitions export failed: {str(e)}")
            raise
    
    async def get_health_status(self) -> dict:
        """Get health status of all components"""
        
        health = {
            'orchestrator': 'healthy',
            'ollama': 'unknown',
            'chromadb': 'unknown'
        }
        
        # Check Ollama
        try:
            import requests
            response = requests.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=5)
            if response.status_code == 200:
                health['ollama'] = 'healthy'
            else:
                health['ollama'] = 'unhealthy'
        except Exception as e:
            health['ollama'] = f'unhealthy: {str(e)}'
        
        # Check ChromaDB
        try:
            collections = self.context_analyzer.chroma_client.list_collections()
            health['chromadb'] = 'healthy'
        except Exception as e:
            health['chromadb'] = f'unhealthy: {str(e)}'
        
        return health


# Create global orchestrator instance
orchestrator = OrchestratorAgent()