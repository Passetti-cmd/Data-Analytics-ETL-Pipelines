# Intelligence Log Extractor

A professional data extraction API built with FastAPI that processes text files to extract structured information including dates, monetary values, and names using regex patterns. Designed for portfolio demonstration and production-ready code standards.

## 🚀 Features

- **International Support**: Multi-language extraction (PT, EN, DE, FR, ES) with automatic locale detection
- **Asynchronous Processing**: Background task processing for large files
- **Multiple Data Types**: Extracts dates, monetary values (R$, $, €, £, CHF), and names
- **Unicode Name Recognition**: Supports accented names (João, Günther, François, Inês)
- **Locale-Aware Formatting**: Handles European (1.500,50 €), US ($ 1,500.50), and Swiss (1'500.00 CHF) formats
- **Type Safety**: Full type hints and Pydantic validation
- **RESTful API**: Clean API design with automatic Swagger documentation
- **Docker Support**: Containerized deployment with Docker Compose
- **Professional Architecture**: Organized codebase following best practices

## 📋 Requirements

- Python 3.11+
- Docker and Docker Compose (optional, for containerized deployment)

## 🛠️ Installation

### Option 1: Using Docker (Recommended)

1. Clone the repository:
```bash
git clone <repository-url>
cd python_dataEngineering/backend
```

2. Build and run with Docker Compose:
```bash
docker-compose up --build
```

The API will be available at `http://localhost:8000`

### Option 2: Local Development

1. Clone the repository:
```bash
git clone <repository-url>
cd python_dataEngineering/backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📚 API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🔌 API Endpoints

### Upload File (Asynchronous)

```bash
POST /api/v1/upload
Content-Type: multipart/form-data

# Returns immediately with job_id
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "message": "Job created successfully. Processing in background."
}
```

### Get Job Status

```bash
GET /api/v1/job/{job_id}

# Response
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "created_at": "2024-01-15T10:00:00",
  "updated_at": "2024-01-15T10:00:05",
  "result": {
    "dates": ["01/01/2024", "15-03-2024"],
    "monetary_values": [
      {
        "value": "1234.56",
        "currency": "USD",
        "raw_match": "$ 1234.56"
      }
    ],
    "names": ["John Smith"],
    "extraction_timestamp": "2024-01-15T10:00:05",
    "total_matches": {
      "dates": 2,
      "monetary_values": 1,
      "names": 1
    }
  }
}
```

### Extract Text (Synchronous)

```bash
POST /api/v1/extract
Content-Type: multipart/form-data

# Returns extraction result immediately
```

### Health Check

```bash
GET /api/v1/health
```

## 📁 Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py        # API routes and endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── extractor.py     # Regex extraction engine
│   │   └── storage.py       # Job storage management
│   └── schemas/
│       ├── __init__.py
│       └── extraction.py    # Pydantic validation schemas
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 🧪 Testing

Run tests with pytest:

```bash
pytest
```

## 🎯 Usage Example

### Using cURL

```bash
# Upload a file
curl -X POST "http://localhost:8000/api/v1/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample.txt"

# Check job status
curl -X GET "http://localhost:8000/api/v1/job/{job_id}" \
  -H "accept: application/json"
```

### Using Python

```python
import requests

# Upload file
with open('sample.txt', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/upload',
        files={'file': f}
    )
    job = response.json()
    job_id = job['job_id']

# Check status
status = requests.get(f'http://localhost:8000/api/v1/job/{job_id}')
result = status.json()
print(result)
```

## 🔧 Configuration

The application uses in-memory storage by default. For production, consider:

- Replacing `StorageManager` with Redis or PostgreSQL
- Adding authentication/authorization
- Implementing rate limiting
- Adding logging and monitoring
- Configuring CORS properly

## 📝 Code Standards

- **Type Hints**: Full type annotation coverage
- **PEP 8**: Code style compliance
- **Clean Architecture**: Separation of concerns
- **Error Handling**: Comprehensive exception handling
- **Documentation**: Docstrings and API documentation

## 🚢 Production Deployment

For production deployment:

1. Update `docker-compose.yml` to use Redis/PostgreSQL
2. Set proper CORS origins
3. Add environment variables for configuration
4. Implement authentication
5. Set up monitoring and logging
6. Use a production WSGI server (gunicorn with uvicorn workers)

## 📄 License

This project is created for portfolio demonstration purposes.

## 👨‍💻 Author

Built as a professional portfolio project demonstrating:
- FastAPI expertise
- Python best practices
- Clean architecture
- API design
- Docker containerization

---

**Note**: This is a portfolio project designed to showcase professional backend development skills for European tech companies.

