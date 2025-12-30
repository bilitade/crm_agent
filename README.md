# Odoo CRM AI Agent - FastAPI Microservice

A production-ready FastAPI microservice with LangChain for intelligent customer and CRM data analysis from Odoo.

## 🚀 Features

- **FastAPI Backend**: High-performance async API
- **LangChain SQL Agent**: Natural language to SQL queries
- **SQLAlchemy ORM**: Type-safe database access
- **AI-Powered Analysis**: Customer insights and opportunity summaries
- **RESTful API**: Well-documented endpoints
- **Docker Ready**: Easy deployment with docker-compose
- **Structured Data**: Pydantic models for type safety

## 🏗️ Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ HTTP/REST
       ▼
┌─────────────────────────────────┐
│     FastAPI Application         │
│  ┌───────────────────────────┐  │
│  │  API Endpoints            │  │
│  │  - /customers             │  │
│  │  - /opportunities         │  │
│  │  - /summarize             │  │
│  │  - /query (Natural Lang)  │  │
│  └───────────┬───────────────┘  │
│              │                   │
│  ┌───────────▼───────────────┐  │
│  │  LangChain SQL Agent      │  │
│  │  - Natural Language       │  │
│  │  - SQL Query Generation   │  │
│  │  - Query Validation       │  │
│  └───────────┬───────────────┘  │
│              │                   │
│  ┌───────────▼───────────────┐  │
│  │  SQLAlchemy ORM           │  │
│  │  - Type-safe queries      │  │
│  │  - Connection pooling     │  │
│  └───────────┬───────────────┘  │
└──────────────┼───────────────────┘
               │
               ▼
        ┌──────────────┐
        │  PostgreSQL  │
        │  (Odoo DB)   │
        └──────────────┘
```

## 📁 Project Structure

```
crm_ai_agent/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration management
│   ├── database.py             # Database connection and session
│   ├── models/
│   │   ├── __init__.py
│   │   ├── odoo_models.py      # SQLAlchemy ORM models
│   │   └── schemas.py          # Pydantic response models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── crm_service.py      # Business logic for CRM
│   │   ├── langchain_agent.py  # LangChain SQL agent
│   │   └── ai_service.py       # AI summarization
│   ├── api/
│   │   ├── __init__.py
│   │   ├── endpoints/
│   │   │   ├── customers.py    # Customer endpoints
│   │   │   ├── opportunities.py # CRM endpoints
│   │   │   └── ai_query.py     # Natural language query
│   │   └── dependencies.py     # Dependency injection
│   └── utils/
│       ├── __init__.py
│       └── helpers.py          # Utility functions
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   └── test_services.py
├── .env.example
├── .env
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🛠️ Installation

### 1. Clone and Setup

```bash
cd /home/bilisuma/Desktop/tasodoo/odoo-tas/crm_ai_agent
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your credentials
```

### 3. Run the Service

```bash
# Development
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production
docker-compose up -d
```

## 📚 API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔧 Example Usage

### 1. Get Customer Summary
```bash
curl -X GET "http://localhost:8000/api/v1/customers/123/summary"
```

### 2. Get Customer Opportunities
```bash
curl -X GET "http://localhost:8000/api/v1/customers/123/opportunities"
```

### 3. Natural Language Query (LangChain)
```bash
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show me all customers from California with opportunities over $50,000"
  }'
```

### 4. AI-Powered Summary
```bash
curl -X POST "http://localhost:8000/api/v1/customers/123/ai-summary" \
  -H "Content-Type: application/json" \
  -d '{
    "include_opportunities": true,
    "style": "detailed"
  }'
```

## 🔒 Security

- Environment-based configuration
- SQL injection prevention via SQLAlchemy
- Query validation in LangChain agent
- Rate limiting (configurable)
- API key authentication (optional)

## 🐳 Docker Deployment

```bash
docker-compose up -d
```

## 📊 Key Features Explained

### LangChain SQL Agent
- Converts natural language to SQL
- Validates queries for safety
- Provides explanations of results

### Structured Data Access
- Type-safe Pydantic models
- Automatic data validation
- Clear API contracts

### Performance
- Connection pooling
- Async database operations
- Caching layer (optional)

## 🧪 Testing

```bash
pytest tests/ -v
```

## 📝 License

MIT
