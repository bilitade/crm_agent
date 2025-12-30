#!/bin/bash

# Quick Start Script for Odoo CRM AI Agent

set -e

echo "============================================"
echo "  Odoo CRM AI Agent - Quick Start"
echo "============================================"
echo ""

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: Please run this script from the crm_ai_agent directory"
    exit 1
fi

# Check Python version
echo "📋 Checking Python version..."
python3 --version || { echo "❌ Python 3 is not installed"; exit 1; }

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "🔨 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found"
    echo "📝 Creating .env from template..."
    cp .env.example .env || true
fi

# Check database connection
echo "🔍 Testing database connection..."
python3 -c "
import psycopg2
try:
    conn = psycopg2.connect('postgresql://odoo:oodoPW@localhost:5434/odooDB')
    conn.close()
    print('✅ Database connection successful!')
except Exception as e:
    print(f'❌ Database connection failed: {e}')
    print('Make sure your Odoo Docker containers are running:')
    print('  docker ps')
    exit(1)
"

echo ""
echo "============================================"
echo "  Setup Complete! 🎉"
echo "============================================"
echo ""
echo "📝 Next steps:"
echo ""
echo "1. Configure your LLM API key in .env file:"
echo "   nano .env"
echo "   # Set OPENAI_API_KEY=your-key-here"
echo ""
echo "2. Start the API server:"
echo "   uvicorn app.main:app --reload"
echo ""
echo "3. Open the API documentation:"
echo "   http://localhost:8000/docs"
echo ""
echo "4. Try the examples:"
echo "   python examples_usage.py"
echo ""
echo "============================================"

