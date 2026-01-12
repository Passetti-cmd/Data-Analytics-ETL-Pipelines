# Testing Guide - Intelligence Log Extractor

## Quick Test Methods

### 1. Using Swagger UI (Easiest)

1. Open your browser and go to: `http://localhost:8000/docs`
2. You'll see the interactive API documentation
3. Click on any endpoint to expand it
4. Click "Try it out" button
5. Fill in the parameters and click "Execute"

### 2. Using cURL (Command Line)

#### Test Health Check
```bash
curl http://localhost:8000/api/v1/health
```

#### Test File Upload (Asynchronous)
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample_data.txt"
```

This will return a `job_id`. Then check the status:
```bash
curl http://localhost:8000/api/v1/job/{job_id}
```

#### Test Synchronous Extraction
```bash
curl -X POST "http://localhost:8000/api/v1/extract" \
  -H "accept: application/json" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "text=Date: 15/01/2024 Customer: John Smith Amount: R$ 1.500,00"
```

### 3. Using Python Script

Create a test script to automate testing.

