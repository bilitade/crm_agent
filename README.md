# TAS Customer Profile Assistant - Cooperative Bank of Oromia

A production-ready FastAPI microservice with LangChain for intelligent customer profiling and Target Account Selling (TAS) strategies. This service provides natural language querying capabilities, AI-powered customer insights, and comprehensive relationship management analytics for the Cooperative Bank of Oromia TAS team.

## 🚀 Features

- **FastAPI Backend**: High-performance async API with automatic documentation
- **API Key Authentication**: Secure access control with hashed API keys
- **LangChain SQL Agent**: Convert natural language questions to SQL queries
- **SQLAlchemy ORM**: Type-safe database access with Pydantic models
- **AI-Powered Customer Analysis**: Customer profiling, relationship insights, and TAS recommendations
- **Conversational AI**: Natural language chat for TAS strategies and customer discussions
- **RESTful API**: Well-documented endpoints with OpenAPI/Swagger
- **Docker Ready**: Easy deployment with Docker Compose
- **Multi-LLM Support**: OpenAI, Anthropic Claude, or Ollama
- **Smart Caching**: Response caching for improved performance
- **Structured Logging**: JSON-formatted logs with structlog
- **TAS-Focused**: Optimized for Target Account Selling and customer acquisition
- **Versioned API**: Clean API versioning with `/api/v1/` prefix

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

## 🎯 TAS Features

### Complete Field Integration
- **142 Total Fields**: All database columns from custom contact module integrated
- **97+ TAS Custom Fields**: Comprehensive customer intelligence including personal, business, and banking data
- **45+ Standard Odoo Fields**: Complete res_partner table coverage
- **112 API Fields**: Optimized schema for TAS operations

### Enhanced Customer Profiling
- **Personal Information**: Age, education, marital status, dependents, nationality, ID details
- **Employment Details**: Job title, employer, income range, employment stability, occupational data
- **Business Intelligence**: Registration, turnover, employees, industry, competitive advantages, business operations
- **Banking Relationships**: Current bank usage, digital adoption, payment preferences, loan history
- **Decision Making**: Authority levels, influence, qualification status, decision maker details
- **Competitive Intelligence**: Competitors, challenges, opportunities, pain points, business stability
- **Geographic Data**: GPS coordinates, regional information, address details
- **Communication Preferences**: Language settings, contact methods, notification preferences

### TAS-Specific AI Queries
- "Show me customers with decision-making authority"
- "Find businesses with high digital banking adoption"
- "Which customers have competitive advantages?"
- "Show me prospects needing immediate banking support"
- "Find customers with existing CoopBank relationships"
- "Analyze business stability across our customer base"

## 🏗️ Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ HTTP/REST + API Key
       ▼
┌─────────────────────────────────┐
│     FastAPI Application         │
│  ┌───────────────────────────┐  │
│  │  API Key Middleware       │  │
│  │  - Authentication         │  │
│  │  - Request Validation     │  │
│  └───────────┬───────────────┘  │
│              │                   │
│  ┌───────────▼───────────────┐  │
│  │  API Endpoints (v1)      │  │
│  │  - /api/v1/auth/*        │  │
│  │  - /api/v1/customers/*   │  │
│  │  - /api/v1/opportunities/*│  │
│  │  - /api/v1/assistant/*   │  │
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
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── auth.py                # API key authentication middleware
│   ├── models/
│   │   ├── __init__.py
│   │   ├── odoo_models.py         # SQLAlchemy ORM models for Odoo tables
│   │   └── schemas.py             # Pydantic response/request models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py        # API key management service
│   │   ├── crm_service.py         # Business logic for CRM operations
│   │   ├── crm_agent.py           # CRM agent for intelligent queries
│   │   └── ai_service.py          # AI summarization and insights
│   └── api/
│       ├── __init__.py
│       └── v1/
│           ├── __init__.py
│           └── endpoints/
│               ├── __init__.py
│               ├── customers.py    # Customer-related endpoints
│               ├── opportunities.py # Opportunity/CRM endpoints
│               └── assistant.py    # AI assistant and chat endpoints
├── .env                           # Environment variables (create from .env.example)
├── .gitignore                     # Git ignore file
├── requirements.txt               # Python dependencies
├── Dockerfile                     # Docker container definition
├── scripts/
│   └── generate_api_key.py        # API key generator utility
├── generate-key                   # Wrapper script for easy API key generation
├── test_api_key.py                # API key authentication test script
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

### 4. Generate and Configure API Key

Generate a secure API key using the provided script:

```bash
# Navigate to your project directory
cd /path/to/tas_contact_agent

# Quick way: Use the wrapper script (from project root)
./generate-key --env

# Or use Python directly
python3 scripts/generate_api_key.py --env

# Other options:
# Generate a 32-character API key (default)
python3 scripts/generate_api_key.py

# Generate a 64-character key
python3 scripts/generate_api_key.py -l 64

# Generate multiple keys
python3 scripts/generate_api_key.py -c 3

# Quiet mode (just the key for scripting)
python3 scripts/generate_api_key.py --quiet

# Get help
python3 scripts/generate_api_key.py --help
```

Then set your API key in the environment:

```bash
export API_KEY="your-generated-api-key-here"
```

Or add it to your `.env` file:
```bash
API_KEY=your-generated-api-key-here
```

This will create the necessary `tas_api_keys` table for authentication.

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

# API Key Authentication
API_KEY_ENABLED=True
API_KEY_HEADER_NAME=X-API-Key
API_KEY=your-single-api-key-here  # Single API key for authentication
API_KEY_REQUIRED_FOR_ALL_ENDPOINTS=True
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

### 🔐 Using API Key in Swagger UI

1. Open http://localhost:8000/docs
2. Click the **"Authorize"** button (🔓) at the top of the page
3. In the "Value" field, enter your API key: `your-generated-api-key-here`
4. Click **"Authorize"**
5. Now you can test all endpoints without manually adding the header

The API key will be automatically included in all requests from the Swagger UI.

### 🧪 Testing API Key Authentication

Use the provided test script to verify your API key authentication:

```bash
# Run the test script (make sure server is running)
python3 test_api_key.py
```

This will test:
- Requests without API key (should fail)
- Requests with wrong API key (should fail)
- Requests with correct API key (should succeed)

## 🔌 API Endpoints

### Authentication Required

**All API endpoints require API key authentication:**

```
X-API-Key: your-api-key-here
```

Set the `API_KEY` environment variable to your desired API key.

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API root and welcome message (no auth required) |
| GET | `/health` | Health check endpoint (no auth required) |
| GET | `/api/v1/stats` | Overall CRM statistics |

### Contact Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/contacts` | List contacts with essential information |
| GET | `/api/v1/contacts/{id}/profile` | Get complete contact profile (142 fields) |

### Opportunity Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/opportunities` | List all opportunities |
| GET | `/api/v1/opportunities/{id}` | Get opportunity details |
| GET | `/api/v1/opportunities/summary` | Get opportunity statistics |

### AI Assistant

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/assistant/` | Intelligent conversational CRM assistant |
| GET | `/api/v1/assistant/schema` | Database schema information |

## 💡 Usage Examples

### Using cURL

#### 0. Set Environment Variable
First, set your API key in the environment:
```bash
export API_KEY="your-chosen-api-key-here"
```

#### 1. Get CRM Statistics
```bash
curl -H "X-API-Key: your-api-key-here" \
  http://localhost:8000/api/v1/stats
```

#### 2. Get Contact Profile (Complete Info)
```bash
curl -H "X-API-Key: your-api-key-here" \
  http://localhost:8000/api/v1/contacts/123/profile
```

#### 4. AI Assistant Chat
```bash
curl -X POST http://localhost:8000/api/v1/assistant/ \
  -H "X-API-Key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Show me the top 5 customers by revenue",
    "context": []
  }'
```

#### 5. Get Database Schema
```bash
curl -H "X-API-Key: your-api-key-here" \
  http://localhost:8000/api/v1/assistant/schema
```

### Using Python

```python
import requests
import os

BASE_URL = "http://localhost:8000/api/v1"
API_KEY = os.getenv("API_KEY", "your-api-key-here")  # Set in environment
HEADERS = {"X-API-Key": API_KEY}

# Get TAS statistics
response = requests.get(f"{BASE_URL}/stats", headers=HEADERS)
print(response.json())

# Chat with TAS assistant
chat_response = requests.post(
    f"{BASE_URL}/assistant/",
    headers=HEADERS,
    json={
        "message": "Show me high-potential business customers in manufacturing",
        "context": []
    }
)
print(chat_response.json()["answer"])

# Get contact profile (complete information)
profile = requests.get(
    f"{BASE_URL}/contacts/123/profile",
    headers=HEADERS
)
print("Contact Profile:", profile.json())
```

### Conversational AI & TAS Questions

The assistant supports natural conversation and can answer TAS-focused questions:

#### Conversational Examples
- **"Hi"** → "Hello! I'm your TAS assistant for Cooperative Bank of Oromia..."
- **"How are you?"** → Friendly response with TAS context
- **"What can you do?"** → Detailed explanation of TAS capabilities
- **"Help"** → Comprehensive help with TAS strategies

#### TAS Customer Questions
- "Show me business customers in Addis Ababa"
- "Which manufacturing companies have low account utilization?"
- "Find high-potential customers in agriculture sector"
- "What are our top target accounts this quarter?"
- "Show me customer acquisition trends by region"
- "Which customers haven't engaged with us recently?"
- "List customers with high savings potential"
- "Find customers with decision-making authority"
- "Show me customers using digital banking actively"
- "Which businesses have competitive advantages?"
- "Find customers needing immediate banking support"
- "Show me customers with existing CoopBank relationships"
- "List customers by business stability rating"
- "Show me customer segmentation by industry"
- "Find customers with cross-selling opportunities"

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

### API Key Authentication

| Variable | Description | Default |
|----------|-------------|---------|
| `API_KEY_ENABLED` | Enable API key authentication | `True` |
| `API_KEY` | Single API key for authentication | - |
| `API_KEY_HEADER_NAME` | Header name for API key | `X-API-Key` |
| `API_KEY_REQUIRED_FOR_ALL_ENDPOINTS` | Require API key for all endpoints | `True` |

## 🔒 Security

### Production Deployment Checklist

- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `DEBUG=False` in production
- [ ] Enable rate limiting with `RATE_LIMIT_ENABLED=True`
- [ ] ✅ **API Key Authentication**: Configure API keys for all users
- [ ] Use HTTPS/TLS for all connections
- [ ] Restrict `ALLOWED_ORIGINS` to trusted domains
- [ ] Review and restrict database user permissions
- [ ] Enable firewall rules for database access
- [ ] Keep dependencies updated regularly
- [ ] Implement logging and monitoring
- [ ] Regularly rotate and audit API keys

### Security Features

- **API Key Authentication**: Secure hashed API keys with usage tracking
- **SQL Injection Prevention**: SQLAlchemy ORM with parameterized queries
- **Query Validation**: LangChain agent validates SQL before execution
- **Environment-based Configuration**: Sensitive data in `.env` file
- **CORS Protection**: Configurable allowed origins
- **Rate Limiting**: Optional request throttling per API key
- **Input Validation**: Pydantic models for request validation
- **Request Auditing**: API key usage statistics and logging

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

- [ ] ✅ **API Key Authentication**: Implemented with usage tracking
- [ ] Implement WebSocket for real-time updates
- [ ] Add more AI-powered analytics
- [ ] Support for multiple Odoo instances
- [ ] Enhanced caching with Redis
- [ ] Metrics and monitoring dashboard
- [ ] Export capabilities (PDF, Excel)
- [ ] Email notifications for insights
- [ ] Role-based access control (RBAC)
- [ ] API key scopes and permissions

---

**Built with FastAPI, LangChain, and SQLAlchemy**
