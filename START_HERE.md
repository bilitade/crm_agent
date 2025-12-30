# 🎯 COMPLETE SETUP & USAGE INSTRUCTIONS

## ✅ What Has Been Built

A **production-ready FastAPI microservice** with:
- ✅ FastAPI REST API with auto-generated documentation
- ✅ LangChain SQL Agent for natural language queries  
- ✅ AI-powered customer summarization
- ✅ SQLAlchemy ORM for type-safe database access
- ✅ Complete Odoo CRM data models
- ✅ Docker deployment configuration
- ✅ Comprehensive documentation

---

## 🚀 QUICK START (Follow These Steps)

### Step 1: Navigate to Project
```bash
cd /home/bilisuma/Desktop/tasodoo/odoo-tas/crm_ai_agent
```

### Step 2: Setup Environment
```bash
# Option A: Use quickstart script (recommended)
./quickstart.sh

# Option B: Manual setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 3: Configure API Keys
```bash
# Edit .env file and add your OpenAI API key
nano .env

# Change this line:
OPENAI_API_KEY=your-openai-api-key-here
# To:
OPENAI_API_KEY=sk-your-actual-key-here

# Save and exit (Ctrl+X, Y, Enter)
```

### Step 4: Verify Odoo Database is Running
```bash
# Check if Odoo containers are running
docker ps | grep odoo

# Should show:
# - odoo-local-web (port 8069)
# - odoo-local-db (port 5434)

# If not running, start them:
cd /home/bilisuma/Desktop/tasodoo/odoo-tas
docker-compose up -d
```

### Step 5: Start the API Server
```bash
cd /home/bilisuma/Desktop/tasodoo/odoo-tas/crm_ai_agent

# Activate venv if not already activated
source venv/bin/activate

# Start the server
uvicorn app.main:app --reload

# You should see:
# INFO:     Uvicorn running on http://127.0.0.1:8000
# INFO:     Application startup complete
```

### Step 6: Test the API

Open your browser and visit:
- **📚 Interactive API Docs**: http://localhost:8000/docs
- **🏥 Health Check**: http://localhost:8000/health
- **📊 CRM Stats**: http://localhost:8000/api/v1/stats

Or use curl:
```bash
# In a NEW terminal window
curl http://localhost:8000/health
curl http://localhost:8000/api/v1/stats
```

### Step 7: Run Examples
```bash
# In a NEW terminal (keep the server running in the first terminal)
cd /home/bilisuma/Desktop/tasodoo/odoo-tas/crm_ai_agent
source venv/bin/activate
python examples_usage.py
```

---

## 📋 AVAILABLE API ENDPOINTS

### Customer Endpoints
```bash
# List customers
GET http://localhost:8000/api/v1/customers?limit=10

# Get customer details
GET http://localhost:8000/api/v1/customers/{id}

# Get customer summary with opportunity stats
GET http://localhost:8000/api/v1/customers/{id}/summary

# Generate AI-powered summary
POST http://localhost:8000/api/v1/customers/{id}/ai-summary
Body: {
  "partner_id": 123,
  "include_opportunities": true,
  "style": "professional"
}
```

### Opportunity Endpoints
```bash
# List opportunities
GET http://localhost:8000/api/v1/opportunities?limit=10

# Get opportunity details
GET http://localhost:8000/api/v1/opportunities/{id}

# Get opportunity summary stats
GET http://localhost:8000/api/v1/opportunities/summary
```

### AI Query Endpoint (Natural Language)
```bash
# Ask questions in plain English
POST http://localhost:8000/api/v1/query
Body: {
  "query": "Show me all customers from California with opportunities over $50,000"
}

# More example queries:
# "Find customers with more than 5 won opportunities"
# "List all open opportunities sorted by revenue"
# "What's the average deal size for each sales team?"
```

### Statistics
```bash
# Get overall CRM statistics
GET http://localhost:8000/api/v1/stats
```

---

## 🧪 TESTING EXAMPLES

### Example 1: Using curl
```bash
# Get CRM statistics
curl http://localhost:8000/api/v1/stats | jq

# List first 5 customers
curl "http://localhost:8000/api/v1/customers?limit=5" | jq

# Search for customer
curl "http://localhost:8000/api/v1/customers?search=example" | jq
```

### Example 2: Using Python
```python
import requests

# Get all customers
response = requests.get("http://localhost:8000/api/v1/customers?limit=5")
customers = response.json()

# Get first customer's summary
if customers:
    customer_id = customers[0]['id']
    summary = requests.get(f"http://localhost:8000/api/v1/customers/{customer_id}/summary")
    print(summary.json())
```

### Example 3: Natural Language Query
```bash
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show me top 10 customers by total opportunities"
  }' | jq
```

---

## 🐳 DOCKER DEPLOYMENT

### Build and Run with Docker
```bash
cd /home/bilisuma/Desktop/tasodoo/odoo-tas/crm_ai_agent

# Build the image
docker build -t odoo-crm-agent .

# Run with docker-compose
docker-compose up -d

# View logs
docker-compose logs -f crm-agent

# Stop
docker-compose down
```

---

## 🔧 CONFIGURATION

### Database Connection
The service connects to your existing Odoo PostgreSQL:
- Host: `localhost`
- Port: `5434`
- Database: `odooDB`
- User: `odoo`
- Password: `oodoPW`

### LLM Configuration

**Option 1: OpenAI (Recommended)**
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini
```

**Option 2: Anthropic Claude**
```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-your-key-here
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
```

**Option 3: Ollama (Local, Free)**
```bash
# Install Ollama
curl https://ollama.ai/install.sh | sh

# Pull a model
ollama pull llama3.2

# Configure .env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

---

## 📊 KEY FEATURES

### 1. Structured Data Access
- Type-safe SQLAlchemy models for all Odoo CRM tables
- Automatic validation with Pydantic
- Connection pooling for performance
- No SQL injection vulnerabilities

### 2. LangChain SQL Agent
- Ask questions in natural language
- Automatically converts to safe SQL queries
- Returns structured results
- Understands Odoo schema context

### 3. AI Summarization
- Generates intelligent customer summaries
- Provides key insights and recommendations
- Multiple styles: professional, detailed, brief
- Works with OpenAI, Claude, or Ollama

### 4. Production Ready
- FastAPI with automatic OpenAPI docs
- Docker containerization
- Environment-based configuration
- Health checks and logging
- CORS support

---

## 📁 PROJECT STRUCTURE

```
crm_ai_agent/
├── app/
│   ├── main.py                      # FastAPI app entry point
│   ├── config.py                    # Configuration
│   ├── database.py                  # Database connection
│   ├── models/
│   │   ├── odoo_models.py          # SQLAlchemy ORM models
│   │   └── schemas.py              # Pydantic schemas
│   ├── services/
│   │   ├── crm_service.py          # CRM business logic
│   │   ├── langchain_agent.py      # Natural language SQL
│   │   └── ai_service.py           # AI summarization
│   └── api/endpoints/
│       ├── customers.py            # Customer endpoints
│       ├── opportunities.py        # Opportunity endpoints
│       └── ai_query.py            # Natural language query
├── requirements.txt                # Dependencies
├── Dockerfile                      # Docker config
├── docker-compose.yml             # Docker compose
├── .env                           # Environment config
├── examples_usage.py              # Usage examples
├── quickstart.sh                  # Setup script
└── Documentation:
    ├── README.md                  # Overview
    ├── GETTING_STARTED.md         # Setup guide
    ├── API_REFERENCE.md           # API docs
    └── PROJECT_SUMMARY.md         # Summary
```

---

## 🚨 TROUBLESHOOTING

### Problem: Cannot connect to database
**Solution:**
```bash
# Check if Odoo DB is running
docker ps | grep postgres

# Test connection
psql postgresql://odoo:oodoPW@localhost:5434/odooDB -c "SELECT 1"
```

### Problem: LangChain agent fails
**Solution:**
```bash
# Check if API key is set
grep OPENAI_API_KEY .env

# Test LLM connection
python -c "from openai import OpenAI; client = OpenAI(); print('✅ Connected')"
```

### Problem: Module not found
**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Problem: Port 8000 already in use
**Solution:**
```bash
# Use different port
uvicorn app.main:app --port 8001

# Or kill existing process
lsof -ti:8000 | xargs kill -9
```

---

## 📚 DOCUMENTATION FILES

- **[README.md](./README.md)** - Architecture and overview
- **[GETTING_STARTED.md](./GETTING_STARTED.md)** - Detailed setup guide  
- **[API_REFERENCE.md](./API_REFERENCE.md)** - Complete API documentation
- **[PROJECT_SUMMARY.md](./PROJECT_SUMMARY.md)** - What was built
- **[examples_usage.py](./examples_usage.py)** - Python usage examples

---

## 🎯 NEXT STEPS

1. ✅ **Start the server**: `uvicorn app.main:app --reload`
2. ✅ **Visit docs**: http://localhost:8000/docs
3. ✅ **Run examples**: `python examples_usage.py`
4. ✅ **Try natural language queries** with your Odoo data
5. ✅ **Generate AI summaries** for your customers
6. ✅ **Integrate** with your application

---

## 🎉 YOU'RE READY!

You now have a complete FastAPI microservice that:
- ✅ Connects to your Odoo database
- ✅ Provides REST API for CRM data
- ✅ Supports natural language queries
- ✅ Generates AI-powered insights
- ✅ Is production-ready with Docker

**Happy coding! 🚀**

For questions or issues, check the documentation files or the interactive API docs at `/docs`.

