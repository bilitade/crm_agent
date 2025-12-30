# 🚀 Getting Started Guide

## Quick Start (5 minutes)

### 1. Prerequisites
- Python 3.11+
- Docker (with Odoo running)
- OpenAI or Anthropic API key (for AI features)

### 2. Installation

```bash
cd /home/bilisuma/Desktop/tasodoo/odoo-tas/crm_ai_agent

# Run the quick start script
./quickstart.sh

# Or manually:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configuration

Edit `.env` file and set your LLM API key:

```bash
# For OpenAI
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4o-mini

# Or for Anthropic Claude
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your-anthropic-key-here
```

### 4. Start the Server

```bash
# Development mode (with auto-reload)
uvicorn app.main:app --reload

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 5. Test the API

Open your browser:
- **Interactive Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

Or run the examples:
```bash
python examples_usage.py
```

---

## 📚 Usage Examples

### Example 1: Get CRM Statistics

```bash
curl http://localhost:8000/api/v1/stats
```

### Example 2: List Customers

```bash
curl "http://localhost:8000/api/v1/customers?limit=5&search=example"
```

### Example 3: Get Customer Summary

```bash
curl http://localhost:8000/api/v1/customers/123/summary
```

### Example 4: AI-Powered Summary

```bash
curl -X POST http://localhost:8000/api/v1/customers/123/ai-summary \
  -H "Content-Type: application/json" \
  -d '{
    "partner_id": 123,
    "include_opportunities": true,
    "style": "professional"
  }'
```

### Example 5: Natural Language Query

```bash
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Show me all customers from California with more than 3 opportunities"
  }'
```

### Example 6: Python Client

```python
import requests

# Get customer summary
response = requests.get("http://localhost:8000/api/v1/customers/123/summary")
summary = response.json()

print(f"Customer: {summary['partner_name']}")
print(f"Won Opportunities: {summary['won_opportunities']}")
print(f"Total Revenue: ${summary['total_won_revenue']}")
```

---

## 🐳 Docker Deployment

### Build and Run with Docker

```bash
# Build the image
docker build -t odoo-crm-agent .

# Run with docker-compose
docker-compose up -d

# Check logs
docker-compose logs -f crm-agent

# Stop
docker-compose down
```

### Environment Variables for Docker

Edit `docker-compose.yml` or create `.env`:

```env
OPENAI_API_KEY=your-key-here
LLM_PROVIDER=openai
DATABASE_URL=postgresql://odoo:oodoPW@host.docker.internal:5434/odooDB
```

---

## 🔧 Configuration Options

### Database Configuration

```env
DATABASE_URL=postgresql://user:password@host:port/database
```

### LLM Providers

**OpenAI (Recommended):**
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini  # or gpt-4, gpt-3.5-turbo
```

**Anthropic Claude:**
```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
```

**Ollama (Local LLM):**
```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

### Performance Tuning

```env
# API Workers
API_WORKERS=4

# Database Connection Pool
# Edit in app/database.py:
pool_size=10
max_overflow=20

# Caching
CACHE_ENABLED=True
CACHE_TTL_SECONDS=3600
```

---

## 📊 Key Features Explained

### 1. Structured Data Access (SQLAlchemy ORM)

✅ **Type-safe** database queries
✅ **Automatic** data validation with Pydantic
✅ **Connection pooling** for performance
✅ **No SQL injection** vulnerabilities

### 2. LangChain SQL Agent

✅ **Natural language** to SQL conversion
✅ **Query validation** for safety
✅ **Contextual understanding** of Odoo schema
✅ **Explanation** of results

### 3. AI Summarization

✅ **Intelligent insights** from CRM data
✅ **Actionable recommendations**
✅ **Customizable styles** (professional, detailed, brief)
✅ **Multi-LLM support** (OpenAI, Claude, Ollama)

---

## 🧪 Testing

### Manual Testing

```bash
# Test database connection
python -c "from app.database import engine; engine.connect(); print('✅ Connected')"

# Test LangChain agent (requires API key)
python -c "from app.services.langchain_agent import get_langchain_agent; agent = get_langchain_agent(); print('✅ Agent initialized')"

# Run example queries
python examples_usage.py
```

### API Testing with curl

```bash
# Health check
curl http://localhost:8000/health

# Get stats
curl http://localhost:8000/api/v1/stats

# List customers
curl http://localhost:8000/api/v1/customers?limit=5
```

---

## 🚨 Troubleshooting

### Database Connection Failed

**Error:** `Connection refused` or `could not connect to server`

**Solution:**
1. Check if Odoo Docker containers are running:
   ```bash
   docker ps
   ```
2. Verify database credentials in `.env`
3. Test connection:
   ```bash
   psql postgresql://odoo:oodoPW@localhost:5434/odooDB
   ```

### LangChain Agent Initialization Failed

**Error:** `OpenAI API key not configured`

**Solution:**
1. Set API key in `.env`:
   ```env
   OPENAI_API_KEY=sk-your-key-here
   ```
2. Verify it's loaded:
   ```bash
   python -c "from app.config import get_settings; print(get_settings().OPENAI_API_KEY)"
   ```

### Import Errors

**Error:** `ModuleNotFoundError`

**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt

# Or install specific package
pip install fastapi langchain sqlalchemy
```

### Port Already in Use

**Error:** `Address already in use`

**Solution:**
```bash
# Use different port
uvicorn app.main:app --port 8001

# Or kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

---

## 🔐 Security Best Practices

### For Production Deployment:

1. **Use environment variables** for sensitive data
2. **Enable authentication** (JWT tokens)
3. **Add rate limiting**
4. **Use HTTPS** (reverse proxy with nginx)
5. **Restrict CORS origins**
6. **Set strong SECRET_KEY**
7. **Use read-only database user** for queries
8. **Enable logging** and monitoring
9. **Keep dependencies updated**
10. **Run with non-root user** in Docker

---

## 📖 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [API Reference](./API_REFERENCE.md)

---

## 🆘 Support

Need help? Check:
1. Interactive API docs: http://localhost:8000/docs
2. API Reference: [API_REFERENCE.md](./API_REFERENCE.md)
3. Example code: [examples_usage.py](./examples_usage.py)
4. Logs: Check console output or `logs/` directory

---

## 📝 Next Steps

After getting started:

1. ✅ Explore the interactive API docs at `/docs`
2. ✅ Run the example queries
3. ✅ Try the natural language query feature
4. ✅ Generate AI summaries for your customers
5. ✅ Integrate with your application
6. ✅ Deploy to production

Happy coding! 🎉

