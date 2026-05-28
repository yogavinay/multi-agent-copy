#!/bin/bash

# Setup script for CI/CD Healing Agent

echo "🤖 Setting up CI/CD Healing Agent..."

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Check Node version
node_version=$(node --version 2>&1)
echo "Node version: $node_version"

# Setup backend
echo ""
echo "📦 Setting up backend..."
cd backend
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file. Please edit it and add your GITHUB_TOKEN."
else
    echo ".env file already exists."
fi

pip install -r requirements.txt
cd ..

# Setup frontend
echo ""
echo "📦 Setting up frontend..."
cd frontend
npm install
cd ..

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit backend/.env and add your GITHUB_TOKEN"
echo "2. Run backend: cd backend && uvicorn main:app --reload"
echo "3. Run frontend: cd frontend && npm run dev"
echo "4. Or use Docker: docker-compose up -d"

