"""
Data models for test cases, requests, and responses
"""
from pydantic import BaseModel, Field, validator
from typing import List, Dict, Optional, Any, Literal
from enum import Enum
from datetime import datetime
import uuid


class TestCasePriority(str, Enum):
    """Test case priority levels"""
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class TestCaseType(str, Enum):
    """Test case types"""
    POSITIVE = "POSITIVE"
    NEGATIVE = "NEGATIVE"
    CORNER = "CORNER"
    EDGE = "EDGE"
    BOUNDARY = "BOUNDARY"
    INTEGRATION = "INTEGRATION"
    SECURITY = "SECURITY"


class InputType(str, Enum):
    """Supported input types"""
    TEXT = "text"
    PDF = "pdf"
    DOCX = "docx"
    IMAGE = "image"
    URL = "url"
    FIGMA = "figma"


class TestCase(BaseModel):
    """Standard test case model"""
    test_case_id: str = Field(..., description="Unique test case identifier")
    description: str = Field(..., description="Brief description of the test case")
    steps: List[str] = Field(..., description="Step-by-step test execution instructions")
    test_data: Dict[str, Any] = Field(default_factory=dict, description="Test data required")
    expected_output: str = Field(..., description="Expected result/behavior")
    priority: TestCasePriority = Field(..., description="Test case priority")
    type: TestCaseType = Field(..., description="Type of test case")
    preconditions: List[str] = Field(default_factory=list, description="Prerequisites")
    postconditions: List[str] = Field(default_factory=list, description="Post-execution state")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    feature: Optional[str] = Field(None, description="Feature being tested")
    module: Optional[str] = Field(None, description="Module/component being tested")
    
    class Config:
        json_schema_extra = {
            "example": {
                "test_case_id": "TC_LOGIN_001",
                "description": "Verify user can login with valid credentials",
                "steps": [
                    "Navigate to login page",
                    "Enter valid email in email field",
                    "Enter valid password in password field",
                    "Click on 'Login' button"
                ],
                "test_data": {
                    "email": "test@example.com",
                    "password": "ValidPass123!"
                },
                "expected_output": "User is successfully logged in and redirected to dashboard",
                "priority": "HIGH",
                "type": "POSITIVE",
                "preconditions": ["User account exists", "User is not already logged in"],
                "postconditions": ["User session is active", "User is on dashboard page"],
                "tags": ["authentication", "login", "smoke"],
                "feature": "User Authentication",
                "module": "Login"
            }
        }


class GenerateRequest(BaseModel):
    """Request model for test case generation"""
    input_type: InputType = Field(..., description="Type of input")
    content: Optional[str] = Field(None, description="Text content or URL")
    figma_file_key: Optional[str] = Field(None, description="Figma file key")
    session_id: Optional[str] = Field(default_factory=lambda: str(uuid.uuid4()))
    options: Dict[str, Any] = Field(default_factory=dict, description="Additional options")
    
    @validator('content')
    def validate_content(cls, v, values):
        input_type = values.get('input_type')
        if input_type in [InputType.TEXT, InputType.URL] and not v:
            raise ValueError(f"Content is required for input type {input_type}")
        return v
    
    @validator('figma_file_key')
    def validate_figma(cls, v, values):
        input_type = values.get('input_type')
        if input_type == InputType.FIGMA and not v:
            raise ValueError("Figma file key is required for Figma input type")
        return v


class UploadResponse(BaseModel):
    """Response model for file upload"""
    session_id: str
    file_path: str
    input_type: InputType
    status: str
    message: str


class GenerateResponse(BaseModel):
    """Response model for test case generation"""
    session_id: str
    status: str
    message: str
    test_cases: List[TestCase] = Field(default_factory=list)
    total_count: int = 0
    processing_time: Optional[float] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ExportFormat(str, Enum):
    """Export format types"""
    EXCEL = "excel"
    CSV = "csv"
    BDD = "bdd"


class ExportRequest(BaseModel):
    """Request model for export"""
    session_id: str
    format: Optional[ExportFormat] = ExportFormat.EXCEL
    include_metadata: bool = True


class BDDExportRequest(BaseModel):
    """Request model for BDD export - simplified"""
    session_id: str


class ExportResponse(BaseModel):
    """Response model for export"""
    session_id: str
    download_url: str
    format: ExportFormat
    file_name: str
    file_size: int
    total_cases: Optional[int] = None
    message: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: datetime
    version: str
    ollama_status: str
    chromadb_status: str


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    detail: Optional[str] = None
    session_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class DocumentChunk(BaseModel):
    """Model for document chunks"""
    chunk_id: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    embedding: Optional[List[float]] = None


class AgentContext(BaseModel):
    """Context passed between agents"""
    session_id: str
    input_type: InputType
    raw_content: Optional[str] = None
    processed_content: Optional[str] = None
    chunks: List[DocumentChunk] = Field(default_factory=list)
    features: List[str] = Field(default_factory=list)
    test_cases: List[TestCase] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    current_agent: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
