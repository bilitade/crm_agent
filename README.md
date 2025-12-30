# Odoo CRM AI Agent

A production-ready FastAPI microservice with LangChain for intelligent customer and CRM data analysis from Odoo. This service provides natural language querying capabilities, AI-powered insights, and comprehensive CRM analytics.

## 🚀 Features

- **FastAPI Backend**: High-performance async API with automatic documentation
- **LangChain SQL Agent**: Convert natural language questions to SQL queries
- **SQLAlchemy ORM**: Type-safe database access with Pydantic models
- **AI-Powered Analysis**: Customer insights, opportunity summaries, and intelligent recommendations
- **RESTful API**: Well-documented endpoints with OpenAPI/Swagger
- **Docker Ready**: Easy deployment with Docker Compose
- **Multi-LLM Support**: OpenAI, Anthropic Claude, or Ollama
- **Smart Caching**: Response caching for improved performance
- **Structured Logging**: JSON-formatted logs with structlog

## 📋 Table of Contents

- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Service](#running-the-service)
- [API Documentation](#api-documentation)
- [API Endpoints](#api-endpoints)
- [Usage Examples](#usage-examples)
- [Docker Deployment](#docker-deployment)
- [Environment Variables](#environment-variables)
- [Development](#development)
- [License](#license)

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
│  │  - /chat (AI Assistant)   │  │
│  │  - /query (NL to SQL)     │  │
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
tas_contact_agent/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry point
│   ├── config.py                  # Configuration management
│   ├── database.py                # Database connection and session
│   ├── models/
│   │   ├── __init__.py
│   │   ├── odoo_models.py         # SQLAlchemy ORM models for Odoo tables
│   │   └── schemas.py             # Pydantic response/request models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── crm_service.py         # Business logic for CRM operations
│   │   ├── langchain_agent.py     # LangChain SQL agent implementation
│   │   └── ai_service.py          # AI summarization and insights
│   └── api/
│       ├── __init__.py
│       └── endpoints/
│           ├── __init__.py
│           ├── customers.py       # Customer-related endpoints
│           ├── opportunities.py   # Opportunity/CRM endpoints
│           └── ai_query.py        # AI chat and natural language query
├── .env                           # Environment variables (create from .env.example)
├── .gitignore                     # Git ignore file
├── requirements.txt               # Python dependencies
├── Dockerfile                     # Docker container definition
├── docker-compose.yml             # Docker Compose configuration
└── README.md                      # This file
```

## 📋 Prerequisites

- **Python 3.11+**
- **PostgreSQL** (Odoo database)
- **Docker & Docker Compose** (optional, for containerized deployment)
- **LLM API Key** (OpenAI, Anthropic, or local Ollama)

## 🛠️ Installation

### 1. Clone the Repository

```bash
cd /path/to/tas_contact_agent
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## ⚙️ Configuration

### 1. Create Environment File

Create a `.env` file in the project root:

```bash
# Database Configuration
DATABASE_URL=postgresql://odoo:oodoPW@localhost:5434/odooDB

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=True

# Application Settings
APP_NAME=Odoo CRM AI Agent
APP_VERSION=1.0.0
DEBUG=True
LOG_LEVEL=INFO

# LLM Provider (openai, anthropic, or ollama)
LLM_PROVIDER=openai

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-4o-mini

# Anthropic Configuration (if using Claude)
ANTHROPIC_API_KEY=your-anthropic-api-key-here
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022

# Ollama Configuration (if using local LLM)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# Security
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080

# Performance
CACHE_ENABLED=True
CACHE_TTL_SECONDS=3600
RATE_LIMIT_ENABLED=False
RATE_LIMIT_PER_MINUTE=60

# LangChain Settings
LANGCHAIN_VERBOSE=False
LANGCHAIN_MAX_ITERATIONS=3
```

### 2. Verify Database Connection

```bash
# Test PostgreSQL connection
psql -h localhost -p 5434 -U odoo -d odooDB
```

## 🚀 Running the Service

### Development Mode

```bash
# Activate virtual environment
source venv/bin/activate

# Run with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

The service will be available at:
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📚 API Documentation

Once the service is running, access the interactive API documentation:

- **Swagger UI** (Interactive): http://localhost:8000/docs
- **ReDoc** (Clean Documentation): http://localhost:8000/redoc

## 🔌 API Endpoints

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API root and welcome message |
| GET | `/health` | Health check endpoint |
| GET | `/api/v1/stats` | Overall CRM statistics |

### Customer Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/customers` | List all customers (with pagination) |
| GET | `/api/v1/customers/{id}` | Get customer details by ID |
| GET | `/api/v1/customers/{id}/summary` | Get customer summary with stats |
| POST | `/api/v1/customers/{id}/ai-summary` | Generate AI-powered customer insights |

### Opportunity Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/opportunities` | List all opportunities |
| GET | `/api/v1/opportunities/{id}` | Get opportunity details |
| GET | `/api/v1/opportunities/summary` | Get opportunity statistics |

### AI Chat Assistant

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/chat/` | Send natural language queries |
| POST | `/api/v1/chat/pipeline-analysis` | Get comprehensive pipeline analysis |
| POST | `/api/v1/chat/customer-insights` | Get deep customer insights |
| GET | `/api/v1/chat/examples` | Get example questions |
| DELETE | `/api/v1/chat/cache` | Clear server-side cache |

### Natural Language Query

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/query` | Execute natural language SQL queries |
| GET | `/api/v1/query/schema` | Get database schema information |

## 💡 Usage Examples

### Using cURL

#### 1. Get CRM Statistics
```bash
curl http://localhost:8000/api/v1/stats
```

#### 2. List Customers
```bash
curl "http://localhost:8000/api/v1/customers?limit=10&active_only=true"
```

#### 3. Get Customer Summary
```bash
curl http://localhost:8000/api/v1/customers/123/summary
```

#### 4. AI Chat Query
```bash
curl -X POST http://localhost:8000/api/v1/chat/ \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Show me the top 5 customers by revenue",
    "context": []
  }'
```

#### 5. Natural Language to SQL
```bash
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Find customers in California with opportunities over $50,000"
  }'
```

### Using Python

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Get CRM statistics
response = requests.get(f"{BASE_URL}/stats")
print(response.json())

# Chat with AI assistant
chat_response = requests.post(
    f"{BASE_URL}/chat/",
    json={
        "message": "How many active customers do I have?",
        "context": []
    }
)
print(chat_response.json()["answer"])

# Get customer insights
insights = requests.post(
    f"{BASE_URL}/customers/123/ai-summary",
    json={
        "partner_id": 123,
        "include_opportunities": True,
        "style": "professional"
    }
)
print(insights.json())
```

### Example AI Questions

The AI assistant can answer questions like:

- "How many active customers do I have?"
- "Show me the top 10 customers by revenue"
- "What's my total pipeline value?"
- "List opportunities expected to close this month"
- "Which customers haven't had activity in 60 days?"
- "What's my win rate by sales team?"
- "Show me high-probability deals in negotiation stage"
- "Calculate my weighted pipeline value"

## 🐳 Docker Deployment

### Build and Run with Docker Compose

```bash
# Build and start the service
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the service
docker-compose down
```

### Manual Docker Build

```bash
# Build image
docker build -t odoo-crm-ai-agent .

# Run container
docker run -d \
  --name crm-agent \
  -p 8000:8000 \
  --env-file .env \
  odoo-crm-ai-agent
```

## 🔧 Environment Variables

### Database

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://odoo:oodoPW@localhost:5434/odooDB` |

### API

| Variable | Description | Default |
|----------|-------------|---------|
| `API_HOST` | API host address | `0.0.0.0` |
| `API_PORT` | API port number | `8000` |
| `API_RELOAD` | Enable auto-reload (dev) | `True` |
| `API_WORKERS` | Number of workers (prod) | `4` |

### LLM Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_PROVIDER` | LLM provider (openai/anthropic/ollama) | `openai` |
| `OPENAI_API_KEY` | OpenAI API key | - |
| `OPENAI_MODEL` | OpenAI model name | `gpt-4o-mini` |
| `ANTHROPIC_API_KEY` | Anthropic API key | - |
| `ANTHROPIC_MODEL` | Claude model name | `claude-3-5-sonnet-20241022` |
| `OLLAMA_BASE_URL` | Ollama API URL | `http://localhost:11434` |
| `OLLAMA_MODEL` | Ollama model name | `llama3.2` |

### Performance

| Variable | Description | Default |
|----------|-------------|---------|
| `CACHE_ENABLED` | Enable response caching | `True` |
| `CACHE_TTL_SECONDS` | Cache TTL in seconds | `3600` |
| `RATE_LIMIT_ENABLED` | Enable rate limiting | `False` |
| `RATE_LIMIT_PER_MINUTE` | Requests per minute | `60` |

## 🔒 Security

### Production Deployment Checklist

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `DEBUG=False` in production
- [ ] Enable rate limiting with `RATE_LIMIT_ENABLED=True`
- [ ] Implement authentication (JWT or API keys)
- [ ] Use HTTPS/TLS for all connections
- [ ] Restrict `ALLOWED_ORIGINS` to trusted domains
- [ ] Review and restrict database user permissions
- [ ] Enable firewall rules for database access
- [ ] Keep dependencies updated regularly
- [ ] Implement logging and monitoring

### Security Features

- **SQL Injection Prevention**: SQLAlchemy ORM with parameterized queries
- **Query Validation**: LangChain agent validates SQL before execution
- **Environment-based Configuration**: Sensitive data in `.env` file
- **CORS Protection**: Configurable allowed origins
- **Rate Limiting**: Optional request throttling
- **Input Validation**: Pydantic models for request validation

## 👨‍💻 Development

### Project Dependencies

```bash
# Core Framework
fastapi==0.115.5
uvicorn[standard]==0.32.1
sqlalchemy==2.0.36
psycopg2-binary==2.9.10
pydantic==2.10.3
pydantic-settings==2.6.1

# LangChain & AI
langchain==0.3.13
langchain-community==0.3.13
langchain-openai==0.2.14
langchain-anthropic==0.3.3

# LLM Providers
openai>=1.58.1,<2.0.0
anthropic>=0.41.0,<1.0.0

# Utilities
python-dotenv==1.0.1
structlog==24.4.0
httpx==0.28.1
```

### Code Quality

```bash
# Format code
black app/

# Lint code
flake8 app/

# Type checking
mypy app/
```

### Adding New Endpoints

1. Create endpoint file in `app/api/endpoints/`
2. Define route with FastAPI decorators
3. Add business logic in `app/services/`
4. Update models in `app/models/` if needed
5. Include router in `app/main.py`

## 🎯 Key Features Explained

### LangChain SQL Agent

The service uses LangChain to convert natural language questions into SQL queries:

- **Natural Language Processing**: Understands context and intent
- **SQL Generation**: Creates safe, optimized SQL queries
- **Query Validation**: Validates queries before execution
- **Result Formatting**: Returns human-readable answers

### AI-Powered Insights

Generate intelligent summaries and recommendations:

- **Customer Analysis**: Comprehensive customer profiles
- **Opportunity Insights**: Deal probability and recommendations
- **Pipeline Analysis**: Sales pipeline health metrics
- **Trend Detection**: Identify patterns in CRM data

### Caching & Performance

- **Response Caching**: Cache frequent queries for faster responses
- **Connection Pooling**: Efficient database connection management
- **Async Operations**: Non-blocking API operations
- **Optimized Queries**: SQLAlchemy ORM with optimized joins

## 🐛 Troubleshooting

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Test connection
psql -h localhost -p 5434 -U odoo -d odooDB

# Check DATABASE_URL in .env file
cat .env | grep DATABASE_URL
```

### LLM API Errors

```bash
# Verify API key is set
echo $OPENAI_API_KEY

# Check .env file
cat .env | grep OPENAI_API_KEY

# Test API key
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use a different port
uvicorn app.main:app --port 8001
```

## 📄 License

MIT License - feel free to use this project for your own purposes.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

For issues and questions:
- Check the `/docs` endpoint for API documentation
- Review logs for error messages
- Verify environment configuration

## 🚀 Future Enhancements

- [ ] Add authentication and authorization
- [ ] Implement WebSocket for real-time updates
- [ ] Add more AI-powered analytics
- [ ] Support for multiple Odoo instances
- [ ] Enhanced caching with Redis
- [ ] Metrics and monitoring dashboard
- [ ] Export capabilities (PDF, Excel)
- [ ] Email notifications for insights

---

**Built with FastAPI, LangChain, and SQLAlchemy**
