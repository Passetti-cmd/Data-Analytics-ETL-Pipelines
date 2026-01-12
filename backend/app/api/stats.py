"""
Statistics and analytics endpoints for the Intelligence Log Extractor API.
"""

from fastapi import APIRouter, HTTPException, status
from typing import Dict, List
from datetime import datetime, timedelta

from app.core.storage import storage

router = APIRouter(prefix="/api/v1/stats", tags=["statistics"])


@router.get(
    "/overview",
    summary="Get overview statistics",
    description="Get overall statistics about extractions"
)
async def get_overview() -> Dict:
    """
    Get overview statistics.
    
    Returns:
        Dictionary with overview statistics
    """
    jobs = storage._storage
    
    total_jobs = len(jobs)
    completed = sum(1 for j in jobs.values() if j.get("status") == "completed")
    failed = sum(1 for j in jobs.values() if j.get("status") == "failed")
    pending = sum(1 for j in jobs.values() if j.get("status") in ["pending", "processing"])
    
    # Calculate totals from completed jobs
    total_dates = 0
    total_monetary = 0
    total_names = 0
    
    for job in jobs.values():
        if job.get("status") == "completed" and job.get("result"):
            result = job.get("result", {})
            total_matches = result.get("total_matches", {})
            total_dates += total_matches.get("dates", 0)
            total_monetary += total_matches.get("monetary_values", 0)
            total_names += total_matches.get("names", 0)
    
    return {
        "total_jobs": total_jobs,
        "completed_jobs": completed,
        "failed_jobs": failed,
        "pending_jobs": pending,
        "success_rate": round((completed / total_jobs * 100) if total_jobs > 0 else 0, 2),
        "total_extractions": {
            "dates": total_dates,
            "monetary_values": total_monetary,
            "names": total_names
        },
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get(
    "/recent",
    summary="Get recent jobs",
    description="Get list of recent extraction jobs"
)
async def get_recent_jobs(limit: int = 10) -> Dict:
    """
    Get recent jobs.
    
    Args:
        limit: Maximum number of jobs to return
        
    Returns:
        Dictionary with recent jobs
    """
    jobs = list(storage._storage.values())
    
    # Sort by created_at (most recent first)
    jobs_sorted = sorted(
        jobs,
        key=lambda x: x.get("created_at", ""),
        reverse=True
    )[:limit]
    
    # Format jobs for response
    formatted_jobs = []
    for job in jobs_sorted:
        formatted_job = {
            "job_id": job.get("job_id"),
            "status": job.get("status"),
            "created_at": job.get("created_at"),
            "updated_at": job.get("updated_at"),
            "total_matches": {}
        }
        
        if job.get("result"):
            formatted_job["total_matches"] = job.get("result", {}).get("total_matches", {})
        
        formatted_jobs.append(formatted_job)
    
    return {
        "jobs": formatted_jobs,
        "count": len(formatted_jobs),
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get(
    "/currency-distribution",
    summary="Get currency distribution",
    description="Get distribution of currencies in extracted monetary values"
)
async def get_currency_distribution() -> Dict:
    """
    Get currency distribution from all completed jobs.
    
    Returns:
        Dictionary with currency distribution
    """
    jobs = storage._storage
    currency_counts = {}
    
    for job in jobs.values():
        if job.get("status") == "completed" and job.get("result"):
            monetary_values = job.get("result", {}).get("monetary_values", [])
            for mv in monetary_values:
                currency = mv.get("currency", "UNKNOWN")
                currency_counts[currency] = currency_counts.get(currency, 0) + 1
    
    return {
        "distribution": currency_counts,
        "total": sum(currency_counts.values()),
        "timestamp": datetime.utcnow().isoformat()
    }

