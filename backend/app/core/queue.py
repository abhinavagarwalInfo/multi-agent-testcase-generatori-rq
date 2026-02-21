"""
Redis Queue Configuration for Concurrent Processing
"""
from redis import Redis
from rq import Queue
import os

# Redis connection
redis_conn = Redis(
    host=os.getenv('REDIS_HOST', 'localhost'),
    port=int(os.getenv('REDIS_PORT', 6379)),
    db=0
)

# Create queue
task_queue = Queue('testcase-generation', connection=redis_conn)

def get_queue():
    """Get the task queue"""
    return task_queue

def get_redis_connection():
    """Get Redis connection"""
    return redis_conn