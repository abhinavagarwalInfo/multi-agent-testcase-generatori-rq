"""
Main FastAPI application
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import shutil
from datetime import datetime
from typing import Optional
import uuid

from app.core.config import settings
from app.models.schemas import (
    GenerateRequest, GenerateResponse, ExportRequest, ExportResponse,
    BDDExportRequest, HealthResponse, UploadResponse, InputType, ExportFormat, ErrorResponse
)
from app.agents.orchestrator import orchestrator
from loguru import logger

from app.core.queue import get_queue, get_redis_connection
from rq.job import Job
from datetime import datetime, timedelta

# Configure logging
logger.add(
    settings.LOG_FILE,
    rotation="500 MB",
    level=settings.LOG_LEVEL,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}"
)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Multi-agent system for generating QA test cases from various input formats",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for network access
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store active sessions
active_sessions = {}


@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Ollama URL: {settings.OLLAMA_BASE_URL}")
    logger.info(f"ChromaDB Path: {settings.CHROMADB_PATH}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down application")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


@app.get("/favicon.ico")
async def favicon():
    """Return empty favicon to prevent 404 errors"""
    from fastapi.responses import Response
    # Return empty 1x1 transparent PNG
    return Response(
        content=b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
                b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\x00\x01'
                b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82',
        media_type="image/png"
    )


@app.get("/api/v1/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        health_status = await orchestrator.get_health_status()
        
        return HealthResponse(
            status="healthy" if all(
                v == "healthy" for v in health_status.values()
            ) else "degraded",
            timestamp=datetime.now(),
            version=settings.APP_VERSION,
            ollama_status=health_status['ollama'],
            chromadb_status=health_status['chromadb']
        )
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/upload", response_model=UploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    input_type: Optional[str] = Form(None)
):
    """
    Upload a file for test case generation
    
    Supported file types: PDF, DOCX, TXT, Images
    """
    try:
        # Validate file extension
        file_ext = Path(file.filename).suffix.lower()
        
        if file_ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_ext} not supported. "
                       f"Allowed types: {settings.ALLOWED_EXTENSIONS}"
            )
        
        # Determine input type from extension
        if not input_type:
            if file_ext == '.pdf':
                input_type = InputType.PDF.value
            elif file_ext == '.docx':
                input_type = InputType.DOCX.value
            elif file_ext in ['.png', '.jpg', '.jpeg']:
                input_type = InputType.IMAGE.value
            else:
                input_type = InputType.TEXT.value
        
        # Generate session ID
        session_id = str(uuid.uuid4())
        
        # Save file
        file_path = Path(settings.UPLOAD_DIR) / f"{session_id}_{file.filename}"
        
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"File uploaded: {file.filename} (session: {session_id})")
        
        # Store in active sessions
        active_sessions[session_id] = {
            'file_path': str(file_path),
            'input_type': input_type,
            'filename': file.filename,
            'timestamp': datetime.now()
        }
        
        return UploadResponse(
            session_id=session_id,
            file_path=str(file_path),
            input_type=InputType(input_type),
            status="success",
            message=f"File {file.filename} uploaded successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/upload-multiple", response_model=UploadResponse)
async def upload_multiple_files(
    files: list[UploadFile] = File(...)
):
    """
    Upload multiple files for test case generation
    
    All files will be processed together to generate comprehensive test cases
    """
    try:
        if not files or len(files) == 0:
            raise HTTPException(status_code=400, detail="No files provided")
        
        # Generate single session ID for all files
        session_id = str(uuid.uuid4())
        uploaded_files = []
        
        for file in files:
            # Validate file extension
            file_ext = Path(file.filename).suffix.lower()
            
            if file_ext not in settings.ALLOWED_EXTENSIONS:
                raise HTTPException(
                    status_code=400,
                    detail=f"File type {file_ext} not supported. "
                           f"Allowed types: {settings.ALLOWED_EXTENSIONS}"
                )
            
            # Save file
            file_path = Path(settings.UPLOAD_DIR) / f"{session_id}_{file.filename}"
            
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            uploaded_files.append({
                'path': str(file_path),
                'filename': file.filename,
                'type': file_ext
            })
            
            logger.info(f"File uploaded: {file.filename} (session: {session_id})")
        
        # Store in active sessions with multiple files
        active_sessions[session_id] = {
            'files': uploaded_files,
            'input_type': 'multiple',
            'file_count': len(files),
            'timestamp': datetime.now()
        }
        
        return UploadResponse(
            session_id=session_id,
            file_path=f"{len(files)} files uploaded",
            input_type=InputType.PDF,  # Use PDF as default type
            status="success",
            message=f"{len(files)} files uploaded successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Multiple files upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/generate", response_model=GenerateResponse)
async def generate_test_cases(request: GenerateRequest):
    """
    Generate test cases from provided input
    Now supports queued processing for concurrent users
    """
    try:
        logger.info(
            f"Generate request: type={request.input_type}, "
            f"session={request.session_id}"
        )
        
        # Prepare parameters
        content = request.content
        file_path = None
        metadata = request.options.copy() if request.options else {}
        
        # Handle file-based inputs
        if request.input_type in [InputType.PDF, InputType.DOCX, InputType.IMAGE]:
            if request.session_id not in active_sessions:
                raise HTTPException(
                    status_code=400,
                    detail="File must be uploaded first"
                )
            
            session_data = active_sessions[request.session_id]
            
            # Handle multiple files
            if 'files' in session_data:
                logger.info(f"Processing {len(session_data['files'])} files")
                metadata['files'] = session_data['files']
                metadata['file_count'] = len(session_data['files'])
                file_path = None
            else:
                file_path = session_data['file_path']
        
        # Handle Figma
        if request.input_type == InputType.FIGMA:
            if not request.figma_file_key:
                raise HTTPException(status_code=400, detail="Figma file key required")
            metadata['figma_file_key'] = request.figma_file_key
        
        # Enqueue the job
        queue = get_queue()
        job = queue.enqueue(
            'app.workers.testcase_worker.run_worker_sync',
            args=(
                request.input_type.value,
                content,
                file_path,
                request.session_id,
                metadata
            ),
            job_timeout='30m',  # 30 minute timeout
            result_ttl=3600,  # Keep result for 1 hour
            job_id=f"job_{request.session_id}"
        )
        
        # Store job info in session
        if request.session_id in active_sessions:
            active_sessions[request.session_id]['job_id'] = job.id
            active_sessions[request.session_id]['job_status'] = 'queued'
        else:
            active_sessions[request.session_id] = {
                'job_id': job.id,
                'job_status': 'queued',
                'timestamp': datetime.now()
            }
        
        # Return immediately with job info
        return GenerateResponse(
            session_id=request.session_id,
            status="queued",
            message=f"Job queued for processing. Job ID: {job.id}",
            test_cases=[],
            total_count=0,
            metadata={'job_id': job.id, 'queue_position': len(queue)}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Generate error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/api/v1/job/{job_id}")
async def get_job_status(job_id: str):
    """Check status of a queued job"""
    try:
        queue = get_queue()
        job = Job.fetch(job_id, connection=get_redis_connection())
        
        response = {
            'job_id': job_id,
            'status': job.get_status(),
            'created_at': job.created_at.isoformat() if job.created_at else None,
            'started_at': job.started_at.isoformat() if job.started_at else None,
            'ended_at': job.ended_at.isoformat() if job.ended_at else None,
        }
        
        # If job is finished, include result
        if job.is_finished:
            result = job.result
            
            # Store in active sessions
            if result and result.get('session_id'):
                session_id = result['session_id']
                if session_id in active_sessions:
                    active_sessions[session_id]['test_cases'] = result.get('test_cases', [])
                    active_sessions[session_id]['bdd_features'] = result.get('metadata', {}).get('bdd_features', {})
                    active_sessions[session_id]['step_definitions'] = result.get('metadata', {}).get('step_definitions', {})
                    active_sessions[session_id]['job_status'] = 'completed'
            
            response['result'] = result
        
        # If job failed, include error
        if job.is_failed:
            response['error'] = str(job.exc_info)
        
        return response
        
    except Exception as e:
        logger.error(f"Job status error: {str(e)}")
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")    


@app.get("/api/v1/testcases/{session_id}", response_model=GenerateResponse)
async def get_test_cases(session_id: str):
    """Get test cases for a session"""
    try:
        if session_id not in active_sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session_data = active_sessions[session_id]
        test_cases = session_data.get('test_cases', [])
        
        return GenerateResponse(
            session_id=session_id,
            status="success",
            message=f"Retrieved {len(test_cases)} test cases",
            test_cases=test_cases,
            total_count=len(test_cases)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get test cases error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/export", response_model=ExportResponse)
async def export_test_cases(request: ExportRequest):
    """Export test cases to Excel or CSV"""
    try:
        if request.session_id not in active_sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session_data = active_sessions[request.session_id]
        test_cases = session_data.get('test_cases', [])
        
        if not test_cases:
            raise HTTPException(
                status_code=400,
                detail="No test cases available to export"
            )
        
        # Export
        response = await orchestrator.export_test_cases(
            session_id=request.session_id,
            test_cases=test_cases,
            export_format=request.format,
            include_metadata=request.include_metadata
        )
        
        logger.info(
            f"Exported {len(test_cases)} test cases to {request.format.value}"
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Export error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/export/bdd", response_model=ExportResponse)
async def export_bdd_features(request: BDDExportRequest):
    """Export test cases as BDD/Gherkin feature files (ZIP)"""
    try:
        logger.info(f"BDD export request received for session: {request.session_id}")
        
        if request.session_id not in active_sessions:
            logger.error(f"Session not found: {request.session_id}")
            raise HTTPException(status_code=404, detail="Session not found")
        
        session_data = active_sessions[request.session_id]
        bdd_features = session_data.get('bdd_features', {})
        
        logger.info(f"BDD features found: {len(bdd_features)} files")
        logger.debug(f"BDD feature files: {list(bdd_features.keys())}")
        
        if not bdd_features:
            logger.warning(f"No BDD features for session {request.session_id}")
            logger.debug(f"Session data keys: {session_data.keys()}")
            raise HTTPException(
                status_code=400,
                detail="No BDD features available. This might be because test case generation failed or BDD conversion was skipped."
            )
        
        # Export BDD features
        response = await orchestrator.export_bdd_features(
            session_id=request.session_id,
            bdd_features=bdd_features
        )
        
        logger.info(
            f"Exported {len(bdd_features)} BDD feature files for session {request.session_id}"
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"BDD export error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/export/step-definitions", response_model=ExportResponse)
async def export_step_definitions(request: BDDExportRequest):
    """Export Java step definitions from BDD features (ZIP)"""
    try:
        logger.info(f"Step definitions export request for session: {request.session_id}")
        
        if request.session_id not in active_sessions:
            logger.error(f"Session not found: {request.session_id}")
            raise HTTPException(status_code=404, detail="Session not found")
        
        session_data = active_sessions[request.session_id]
        step_definitions = session_data.get('step_definitions', {})
        
        logger.info(f"Step definitions found: {len(step_definitions)} files")
        logger.debug(f"Step definition files: {list(step_definitions.keys())}")
        
        if not step_definitions:
            logger.warning(f"No step definitions for session {request.session_id}")
            logger.debug(f"Session data keys: {session_data.keys()}")
            raise HTTPException(
                status_code=400,
                detail="No step definitions available. Make sure BDD features were generated first."
            )
        
        # Export step definitions
        response = await orchestrator.export_step_definitions(
            session_id=request.session_id,
            step_definitions=step_definitions
        )
        
        logger.info(
            f"Exported {len(step_definitions)} Java step definition files for session {request.session_id}"
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Step definitions export error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/debug/session/{session_id}")
async def debug_session(session_id: str):
    """Debug endpoint to check session data"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session_data = active_sessions[session_id]
    
    return {
        "session_id": session_id,
        "has_test_cases": 'test_cases' in session_data,
        "test_cases_count": len(session_data.get('test_cases', [])),
        "has_bdd_features": 'bdd_features' in session_data,
        "bdd_feature_count": len(session_data.get('bdd_features', {})),
        "bdd_feature_files": list(session_data.get('bdd_features', {}).keys()),
        "has_step_definitions": 'step_definitions' in session_data,
        "step_definition_count": len(session_data.get('step_definitions', {})),
        "step_definition_files": list(session_data.get('step_definitions', {}).keys()),
        "session_keys": list(session_data.keys()),
        "timestamp": str(session_data.get('timestamp'))
    }


@app.get("/api/v1/download/{filename}")
async def download_file(filename: str):
    """Download exported file"""
    try:
        file_path = Path(settings.EXPORT_DIR) / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        # Determine media type
        if filename.endswith('.xlsx'):
            media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        elif filename.endswith('.csv'):
            media_type = "text/csv"
        elif filename.endswith('.zip'):
            media_type = "application/zip"
        else:
            media_type = "application/octet-stream"
        
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type=media_type
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Download error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/v1/session/{session_id}")
async def delete_session(session_id: str):
    """Delete a session and its data"""
    try:
        if session_id not in active_sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Clean up files if they exist
        session_data = active_sessions[session_id]
        if 'file_path' in session_data:
            file_path = Path(session_data['file_path'])
            if file_path.exists():
                file_path.unlink()
        
        # Remove from active sessions
        del active_sessions[session_id]
        
        logger.info(f"Session deleted: {session_id}")
        
        return {"status": "success", "message": "Session deleted"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete session error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/sessions")
async def list_sessions():
    """List all active sessions"""
    sessions = []
    for session_id, data in active_sessions.items():
        sessions.append({
            'session_id': session_id,
            'timestamp': data.get('timestamp'),
            'has_test_cases': 'test_cases' in data,
            'test_case_count': len(data.get('test_cases', []))
        })
    
    return {'sessions': sessions, 'total': len(sessions)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )