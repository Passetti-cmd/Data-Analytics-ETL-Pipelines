"""
Test script for Intelligence Log Extractor API
Run this script to test all endpoints
"""

import requests
import time
import json
from pathlib import Path

BASE_URL = "http://localhost:8000/api/v1"


def print_response(title: str, response: requests.Response) -> None:
    """Pretty print API response."""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response:\n{json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    except:
        print(f"Response: {response.text}")


def test_health_check() -> None:
    """Test health check endpoint."""
    print("\n[TEST] Testing Health Check...")
    response = requests.get(f"{BASE_URL}/health")
    print_response("Health Check", response)
    assert response.status_code == 200, "Health check failed!"


def test_synchronous_extraction() -> None:
    """Test synchronous text extraction."""
    print("\n[TEST] Testing Synchronous Extraction...")
    
    test_text = """
    Transaction Log - January 2024
    
    Date: 15/01/2024
    Customer: John Smith
    Amount: R$ 1.500,00
    Description: Payment received
    
    Date: 20-01-2024
    Customer: Maria Silva
    Amount: $ 2,500.00
    Description: Invoice payment
    
    Contact: Dr. Robert Johnson
    Total: € 3.000,00
    """
    
    response = requests.post(
        f"{BASE_URL}/extract",
        data={"text": test_text}
    )
    print_response("Synchronous Extraction Result", response)
    assert response.status_code == 200, "Synchronous extraction failed!"
    
    result = response.json()
    print(f"\n[OK] Found {result['total_matches']['dates']} dates")
    print(f"[OK] Found {result['total_matches']['monetary_values']} monetary values")
    print(f"[OK] Found {result['total_matches']['names']} names")


def test_file_upload() -> None:
    """Test asynchronous file upload."""
    print("\n[TEST] Testing File Upload (Asynchronous)...")
    
    # Check if sample file exists
    sample_file = Path("sample_data.txt")
    if not sample_file.exists():
        print("[WARN] sample_data.txt not found. Creating test file...")
        sample_file.write_text("""
        Date: 15/01/2024
        Customer: John Smith
        Amount: R$ 1.500,00
        
        Date: 2024-01-25
        Customer: Dr. Robert Johnson
        Amount: € 3.000,00
        """)
    
    with open(sample_file, 'rb') as f:
        files = {'file': ('sample_data.txt', f, 'text/plain')}
        response = requests.post(
            f"{BASE_URL}/upload",
            files=files
        )
    
    print_response("File Upload Response", response)
    assert response.status_code == 202, "File upload failed!"
    
    job_data = response.json()
    job_id = job_data['job_id']
    print(f"\n[INFO] Job ID: {job_id}")
    print(f"[INFO] Status: {job_data['status']}")
    
    return job_id


def test_job_status(job_id: str, max_wait: int = 10) -> None:
    """Test job status endpoint and wait for completion."""
    print(f"\n[WAIT] Checking Job Status (waiting up to {max_wait}s)...")
    
    for i in range(max_wait):
        response = requests.get(f"{BASE_URL}/job/{job_id}")
        assert response.status_code == 200, "Job status check failed!"
        
        job_status = response.json()
        status = job_status['status']
        
        print(f"  Attempt {i+1}: Status = {status}")
        
        if status == 'completed':
            print_response("Job Completed - Extraction Result", response)
            result = job_status.get('result', {})
            if result:
                print(f"\n[OK] Found {result['total_matches']['dates']} dates")
                print(f"[OK] Found {result['total_matches']['monetary_values']} monetary values")
                print(f"[OK] Found {result['total_matches']['names']} names")
            break
        elif status == 'failed':
            print_response("Job Failed", response)
            print(f"[ERROR] Error: {job_status.get('error', 'Unknown error')}")
            break
        
        time.sleep(1)
    else:
        print(f"\n[TIMEOUT] Job still processing after {max_wait} seconds")


def main() -> None:
    """Run all tests."""
    print("=" * 60)
    print("Starting Intelligence Log Extractor API Tests")
    print("=" * 60)
    
    try:
        # Test 1: Health Check
        test_health_check()
        
        # Test 2: Synchronous Extraction
        test_synchronous_extraction()
        
        # Test 3: File Upload (Asynchronous)
        job_id = test_file_upload()
        
        # Test 4: Check Job Status
        if job_id:
            test_job_status(job_id)
        
        print("\n" + "=" * 60)
        print("[SUCCESS] All tests completed successfully!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Could not connect to API.")
        print("   Make sure the server is running on http://localhost:8000")
    except AssertionError as e:
        print(f"\n[ERROR] Test failed: {e}")
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")


if __name__ == "__main__":
    main()

