#!/bin/bash

# Clooney Setup Script

set -e

echo "🚀 Setting up Clooney - Web App Cloning Agent"

# Check Python version
echo "Checking Python version..."
python3 --version || { echo "Python 3 is required"; exit 1; }

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install backend dependencies
echo "Installing backend dependencies..."
cd backend
pip install --upgrade pip
pip install -r requirements.txt
cd ..

# Install frontend dependencies (if Node.js is available)
if command -v node &> /dev/null; then
    echo "Installing frontend dependencies..."
    cd frontend
    npm install
    cd ..
else
    echo "⚠️  Node.js not found. Skipping frontend setup."
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.template .env
    echo "⚠️  Please edit .env and add your OPENAI_API_KEY"
else
    echo "✓ .env file already exists"
fi

# Create logs directory
mkdir -p logs

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your OPENAI_API_KEY"
echo "2. Start PostgreSQL database (or use Docker: docker-compose up postgres)"
echo "3. Run migrations: cd backend && alembic upgrade head"
echo "4. Run the agent: python agent/orchestrator.py --target asana --pages home projects tasks --mode backend"
echo "5. Start the API: cd backend && uvicorn app.main:app --reload"


