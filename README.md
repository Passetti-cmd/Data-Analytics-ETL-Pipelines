# 🚀 Intelligence Log Extractor

> **Professional Data Extraction & Analytics Platform**  
> A complete full-stack solution for extracting structured data from text files with real-time analytics and visualization.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28-red.svg)
![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Documentation](#documentation)
- [Screenshots](#screenshots)
- [Tech Stack](#tech-stack)

## 🎯 Overview

**Intelligence Log Extractor** is a professional-grade data engineering platform that extracts structured information (dates, monetary values, names) from unstructured text files. Built with modern Python technologies, it demonstrates enterprise-level software development practices suitable for European tech companies.

### What Makes This Project Special?

✅ **Full-Stack Solution**: Complete backend API + interactive dashboard  
✅ **Production-Ready**: Docker containerization, error handling, type safety  
✅ **Real-Time Analytics**: Live visualizations with Plotly  
✅ **Professional Architecture**: Clean code, separation of concerns, best practices  
✅ **Enterprise Features**: Background processing, job tracking, statistics API

## ✨ Features

### 🔍 Data Extraction

- **Multi-format Date Detection**: dd/mm/yyyy, yyyy-mm-dd, dd.mm.yyyy (German), dd Month yyyy
- **International Currency Support**: R$ (BRL), $ (USD), € (EUR), £ (GBP), CHF (Swiss Franc)
- **Multi-locale Monetary Formats**: European (1.500,50 €), US ($ 1,500.50), Swiss (1'500.00 CHF)
- **Unicode Name Recognition**: Supports accented names (João, Günther, François, Inês) with pattern-based extraction
- **Automatic Language Detection**: Detects locale (PT, EN, DE, FR, ES) and applies appropriate extraction rules
- **Regex Engine**: Optimized pattern matching for high accuracy across multiple languages

### 📊 Analytics Dashboard

- **Interactive Visualizations**: Plotly charts and graphs
- **Real-Time Metrics**: Live statistics and KPIs
- **Data Export**: JSON/CSV download capabilities
- **Job History**: Track all extraction jobs with status monitoring

### 🚀 API Features

- **Asynchronous Processing**: Background tasks for large files
- **RESTful Design**: Clean API with automatic Swagger documentation
- **Type Safety**: Full Pydantic validation and type hints
- **Statistics Endpoints**: Overview, recent jobs, currency distribution

### 🐳 DevOps

- **Docker Compose**: Multi-container orchestration
- **PostgreSQL**: Persistent data storage
- **Health Checks**: Automated service monitoring
- **Production Ready**: Scalable architecture

## 🏗️ Architecture

```
┌─────────────────┐
│   Streamlit     │  Dashboard & Visualization
│   Dashboard     │  (Port 8501)
└────────┬────────┘
         │
         │ HTTP Requests
         │
┌────────▼────────┐
│   FastAPI       │  REST API
│   Backend       │  (Port 8000)
└────────┬────────┘
         │
         ├──────────────┐
         │              │
┌────────▼────────┐  ┌──▼──────────────┐
│   PostgreSQL    │  │  Background     │
│   Database      │  │  Tasks         │
└─────────────────┘  └─────────────────┘
```

### Project Structure

```
python_dataEngineering/
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Business logic
│   │   └── schemas/        # Pydantic models
│   ├── Dockerfile
│   └── docker-compose.yml
├── dashboard/              # Streamlit Frontend
│   ├── app.py             # Main dashboard
│   └── requirements.txt
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local development)

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd python_dataEngineering

# Start all services
cd backend
docker-compose up --build

# Access services:
# - API: http://localhost:8000
# - Dashboard: http://localhost:8501
# - API Docs: http://localhost:8000/docs
```

### Option 2: Local Development

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Dashboard (new terminal)
cd dashboard
pip install -r requirements.txt
streamlit run app.py
```

## 📚 Documentation

### API Endpoints

#### Extraction

- `POST /api/v1/upload` - Upload file (async)
- `POST /api/v1/extract` - Extract from text (sync)
- `GET /api/v1/job/{job_id}` - Get job status

#### Statistics

- `GET /api/v1/stats/overview` - Overall statistics
- `GET /api/v1/stats/recent` - Recent jobs
- `GET /api/v1/stats/currency-distribution` - Currency stats

#### Health

- `GET /api/v1/health` - Health check

**Full API Documentation**: http://localhost:8000/docs

### Dashboard Features

1. **Home**: Overview and quick start guide
2. **Text Extraction**: Paste text and extract immediately
3. **File Upload**: Upload files for async processing
4. **History**: View past extractions (coming soon)

## 📸 Screenshots

### Dashboard

- Interactive charts and visualizations
- Real-time metrics and KPIs
- Data export functionality

### API Documentation

- Automatic Swagger UI
- Interactive endpoint testing
- Request/response examples

## 🛠️ Tech Stack

### Backend

- **FastAPI**: Modern, fast web framework
- **Pydantic**: Data validation
- **Uvicorn**: ASGI server
- **PostgreSQL**: Database (optional)

### Frontend

- **Streamlit**: Interactive dashboard framework
- **Plotly**: Advanced visualizations
- **Pandas**: Data manipulation

### DevOps

- **Docker**: Containerization
- **Docker Compose**: Orchestration
- **Python 3.11**: Runtime

## 🎯 Use Cases

- **Financial Data Extraction**: Extract monetary values from transaction logs (supports multiple currencies and formats)
- **International Document Processing**: Extract dates and names from contracts in multiple languages (PT, EN, DE, FR, ES)
- **Log Analysis**: Parse structured data from system logs with international date formats
- **Data Migration**: Extract data from legacy text files with locale-aware formatting
- **Multi-region Data Processing**: Handle European (1.500,50 €), US ($ 1,500.50), and Swiss (1'500.00 CHF) formats

## 🔧 Configuration

### Environment Variables

Create `.env` file in project root (see `.env.example` for template):

```env
# Database Configuration
POSTGRES_DB=extractor_db
POSTGRES_USER=extractor_user
POSTGRES_PASSWORD=your_secure_password_here
DATABASE_URL=postgresql://extractor_user:your_secure_password_here@db:5432/extractor_db

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_BASE_URL=http://api:8000/api/v1

# Dashboard Configuration
DASHBOARD_PORT=8501
```

**Security Best Practices**:

- ✅ Never commit `.env` files to version control (already in `.gitignore`)
- ✅ Use strong passwords in production
- ✅ Use environment variables or secrets management (e.g., Docker secrets, Kubernetes secrets)
- ✅ Change default database credentials before deployment
- ✅ Use HTTPS in production environments

## 📊 Performance

- **Processing Speed**: ~1000 lines/second
- **Concurrent Jobs**: Supports multiple background tasks
- **Response Time**: <100ms for synchronous extraction
- **Scalability**: Horizontal scaling ready

## 🧪 Testing

```bash
# Run API tests
cd backend
python test_api.py

# Run with pytest
pytest
```

## 📈 Roadmap

- [x] Multi-language support (PT, EN, DE, FR, ES)
- [x] International date and currency formats
- [x] Unicode name extraction
- [ ] User authentication & authorization
- [ ] Redis caching layer
- [ ] Advanced ML-based extraction
- [ ] Scheduled batch processing
- [ ] Email notifications
- [ ] API rate limiting

## 🤝 Contributing

This is a portfolio project, but suggestions are welcome!

## 📄 License

This project is created for portfolio demonstration purposes.

## 👨‍💻 Author

Built as a professional portfolio project demonstrating:

- Full-stack Python development
- Modern API design (FastAPI)
- Data visualization (Streamlit + Plotly)
- Docker containerization
- Clean architecture principles
- Production-ready code standards

---

**Perfect for showcasing to European tech companies!** 🇪🇺

For questions or feedback, please open an issue.
