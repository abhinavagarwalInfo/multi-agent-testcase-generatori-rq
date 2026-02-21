"""
Background Worker for Processing Test Case Generation
"""
from app.agents.orchestrator import orchestrator
from app.models.schemas import GenerateResponse, AgentContext, InputType
import asyncio

async def generate_test_cases_async(
    input_type: str,
    content: str = None,
    file_path: str = None,
    session_id: str = None,
    metadata: dict = None
):
    """
    Async worker function for test case generation
    This runs in background via RQ
    """
    try:
        # Convert input_type string to enum
        input_type_enum = InputType(input_type)
        
        # Create context
        context = AgentContext(
            session_id=session_id,
            input_type=input_type_enum,
            metadata=metadata or {}
        )
        
        # Set content
        if input_type_enum in [InputType.TEXT, InputType.URL]:
            context.raw_content = content
        elif file_path:
            context.raw_content = file_path
        
        # Execute workflow
        context = await orchestrator.execute(context)
        
        # Create response
        response = {
            'session_id': session_id,
            'status': 'success',
            'message': f'Generated {len(context.test_cases)} test cases',
            'test_cases': context.test_cases,
            'total_count': len(context.test_cases),
            'processing_time': context.metadata.get('processing_time'),
            'metadata': context.metadata
        }
        
        return response
        
    except Exception as e:
        return {
            'session_id': session_id,
            'status': 'error',
            'message': str(e),
            'test_cases': [],
            'total_count': 0
        }

def run_worker_sync(input_type, content=None, file_path=None, session_id=None, metadata=None):
    """
    Synchronous wrapper for RQ worker
    """
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    result = loop.run_until_complete(
        generate_test_cases_async(input_type, content, file_path, session_id, metadata)
    )
    loop.close()
    return result