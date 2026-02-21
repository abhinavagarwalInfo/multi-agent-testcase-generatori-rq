"""
Context Analyzer Agent - Implements RAG for context-aware analysis
"""
import chromadb
from chromadb.config import Settings as ChromaSettings
import re
from typing import List, Dict, Any
import hashlib
import requests
import json

from app.agents.base import BaseAgent
from app.models.schemas import AgentContext, DocumentChunk
from app.core.config import settings


class ContextAnalyzerAgent(BaseAgent):
    """Agent responsible for analyzing context using RAG"""
    
    def __init__(self):
        super().__init__("ContextAnalyzer")
        
        # Initialize ChromaDB
        self.chroma_client = chromadb.PersistentClient(
            path=settings.CHROMADB_PATH,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.chroma_client.get_or_create_collection(
            name=settings.CHROMADB_COLLECTION,
            metadata={"description": "QA Test Case Generation Documents"}
        )
        
        self.ollama_base_url = settings.OLLAMA_BASE_URL
        self.embedding_model = settings.EMBEDDING_MODEL
    
    async def execute(self, context: AgentContext) -> AgentContext:
        """Analyze context and extract features using RAG"""
        
        # Validate input
        self.validate_context(context, ['processed_content'])
        
        # Step 1: Chunk the document
        chunks = await self._chunk_document(context.processed_content, context.session_id)
        context.chunks = chunks
        
        # Step 2: Generate embeddings and store in ChromaDB
        await self._store_chunks(chunks, context.session_id)
        
        # Step 3: Extract features and requirements
        features = await self._extract_features(context.processed_content)
        context.features = features
        
        # Step 4: Store metadata
        context.metadata['chunk_count'] = len(chunks)
        context.metadata['feature_count'] = len(features)
        
        self.logger.info(
            f"Analyzed context: {len(chunks)} chunks, {len(features)} features"
        )
        
        return context
    
    async def _chunk_document(
        self, 
        content: str, 
        session_id: str
    ) -> List[DocumentChunk]:
        """
        Split document into chunks with overlap
        """
        chunks = []
        
        # Clean content
        content = self._clean_text(content)
        
        # Split into sentences first
        sentences = self._split_into_sentences(content)
        
        # Create chunks
        chunk_size = settings.CHUNK_SIZE
        overlap = settings.CHUNK_OVERLAP
        
        current_chunk = []
        current_size = 0
        chunk_index = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            if current_size + sentence_length > chunk_size and current_chunk:
                # Create chunk
                chunk_text = " ".join(current_chunk)
                chunk_id = f"{session_id}_chunk_{chunk_index}"
                
                chunks.append(DocumentChunk(
                    chunk_id=chunk_id,
                    content=chunk_text,
                    metadata={
                        "session_id": session_id,
                        "chunk_index": chunk_index,
                        "size": len(chunk_text)
                    }
                ))
                
                # Handle overlap
                overlap_sentences = []
                overlap_size = 0
                for s in reversed(current_chunk):
                    if overlap_size + len(s) <= overlap:
                        overlap_sentences.insert(0, s)
                        overlap_size += len(s)
                    else:
                        break
                
                current_chunk = overlap_sentences
                current_size = overlap_size
                chunk_index += 1
            
            current_chunk.append(sentence)
            current_size += sentence_length
        
        # Add final chunk
        if current_chunk:
            chunk_text = " ".join(current_chunk)
            chunk_id = f"{session_id}_chunk_{chunk_index}"
            
            chunks.append(DocumentChunk(
                chunk_id=chunk_id,
                content=chunk_text,
                metadata={
                    "session_id": session_id,
                    "chunk_index": chunk_index,
                    "size": len(chunk_text)
                }
            ))
        
        return chunks
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters that might interfere
        text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        return text.strip()
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple sentence splitting (can be enhanced with NLTK)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    async def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding using Ollama"""
        try:
            url = f"{self.ollama_base_url}/api/embeddings"
            payload = {
                "model": self.embedding_model,
                "prompt": text
            }
            
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            return result.get('embedding', [])
            
        except Exception as e:
            self.logger.error(f"Error generating embedding: {str(e)}")
            raise
    
    async def _store_chunks(self, chunks: List[DocumentChunk], session_id: str) -> None:
        """Store chunks in ChromaDB with embeddings"""
        try:
            ids = []
            documents = []
            metadatas = []
            embeddings = []
            
            for chunk in chunks:
                # Generate embedding
                embedding = await self._generate_embedding(chunk.content)
                
                ids.append(chunk.chunk_id)
                documents.append(chunk.content)
                metadatas.append(chunk.metadata)
                embeddings.append(embedding)
                
                # Store embedding in chunk object
                chunk.embedding = embedding
            
            # Add to ChromaDB
            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas,
                embeddings=embeddings
            )
            
            self.logger.info(f"Stored {len(chunks)} chunks in ChromaDB")
            
        except Exception as e:
            self.logger.error(f"Error storing chunks: {str(e)}")
            raise
    
    async def _extract_features(self, content: str) -> List[str]:
        """Extract features and functionalities from content using LLM"""
        try:
            # Limit content length for faster processing
            content_sample = content[:3000] if len(content) > 3000 else content
            
            prompt = f"""Analyze the following requirements document and extract all distinct features, functionalities, and user flows.

Requirements Document:
{content_sample}

Please list all features and functionalities mentioned. Format your response as a simple list, one feature per line.
Focus on:
1. User-facing features
2. System functionalities
3. API endpoints
4. User workflows
5. Business rules

Keep it concise. Maximum 10 features.

Features:"""

            url = f"{self.ollama_base_url}/api/generate"
            payload = {
                "model": settings.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.2,  # Lower for faster, more focused extraction
                    "top_p": 0.8,
                    "num_predict": 500  # Reduced significantly for speed
                }
            }
            
            response = requests.post(url, json=payload, timeout=60)  # Reduced timeout
            response.raise_for_status()
            
            result = response.json()
            response_text = result.get('response', '')
            
            # Parse features from response
            features = self._parse_features(response_text)
            
            # Return all extracted features (no artificial limit)
            # Previously was limited to 8 for speed, but users want accurate counts
            return features
            
        except Exception as e:
            self.logger.error(f"Error extracting features: {str(e)}")
            # Return basic features if LLM fails
            return ["General Functionality"]
    
    def _parse_features(self, response: str) -> List[str]:
        """Parse features from LLM response"""
        features = []
        
        # Split by lines
        lines = response.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            # Remove bullet points, numbers, etc.
            line = re.sub(r'^[-*•\d.]+\s*', '', line)
            
            if line and len(line) > 3:  # Filter out very short lines
                features.append(line)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_features = []
        for feature in features:
            feature_lower = feature.lower()
            if feature_lower not in seen:
                seen.add(feature_lower)
                unique_features.append(feature)
        
        return unique_features  # Return all features, no artificial limit
    
    async def retrieve_context(
        self, 
        query: str, 
        session_id: str, 
        top_k: int = None
    ) -> List[str]:
        """
        Retrieve relevant context chunks for a query
        
        Args:
            query: Search query
            session_id: Session identifier
            top_k: Number of results to retrieve
            
        Returns:
            List of relevant text chunks
        """
        if top_k is None:
            top_k = settings.TOP_K_RETRIEVAL
        
        try:
            # Generate query embedding
            query_embedding = await self._generate_embedding(query)
            
            # Query ChromaDB
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where={"session_id": session_id}
            )
            
            # Extract documents
            if results and 'documents' in results:
                return results['documents'][0]  # First query result
            
            return []
            
        except Exception as e:
            self.logger.error(f"Error retrieving context: {str(e)}")
            return []
