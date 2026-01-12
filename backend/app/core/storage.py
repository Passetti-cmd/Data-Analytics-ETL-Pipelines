"""
Storage layer for extracted data using in-memory storage.
Can be easily extended to use Redis, PostgreSQL, etc.
"""

from typing import Dict, Optional
from datetime import datetime
import uuid


class StorageManager:
    """
    Simple in-memory storage for extraction jobs.
    In production, this would be replaced with Redis, PostgreSQL, etc.
    """
    
    def __init__(self) -> None:
        """Initialize the storage manager."""
        self._storage: Dict[str, Dict] = {}
    
    def create_job(self, job_id: Optional[str] = None) -> str:
        """
        Create a new extraction job.
        
        Args:
            job_id: Optional custom job ID. If not provided, generates UUID.
            
        Returns:
            The job ID
        """
        if job_id is None:
            job_id = str(uuid.uuid4())
        
        self._storage[job_id] = {
            'job_id': job_id,
            'status': 'pending',
            'created_at': datetime.utcnow().isoformat(),
            'result': None,
            'error': None
        }
        
        return job_id
    
    def update_job_status(self, job_id: str, status: str, result: Optional[Dict] = None, error: Optional[str] = None) -> None:
        """
        Update job status and result.
        
        Args:
            job_id: The job ID
            status: New status ('pending', 'processing', 'completed', 'failed')
            result: Optional extraction result
            error: Optional error message
        """
        if job_id in self._storage:
            self._storage[job_id]['status'] = status
            self._storage[job_id]['updated_at'] = datetime.utcnow().isoformat()
            
            if result is not None:
                self._storage[job_id]['result'] = result
            
            if error is not None:
                self._storage[job_id]['error'] = error
    
    def get_job(self, job_id: str) -> Optional[Dict]:
        """
        Retrieve a job by ID.
        
        Args:
            job_id: The job ID
            
        Returns:
            Job data dictionary or None if not found
        """
        return self._storage.get(job_id)
    
    def job_exists(self, job_id: str) -> bool:
        """
        Check if a job exists.
        
        Args:
            job_id: The job ID
            
        Returns:
            True if job exists, False otherwise
        """
        return job_id in self._storage


# Global storage instance
storage = StorageManager()

