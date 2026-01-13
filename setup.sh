#!/bin/bash

echo "================================"
echo "Eidra Setup Script"
echo "================================"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d ' ' -f 2 | cut -d '.' -f 1,2)
    echo -e "${GREEN}✓${NC} Python 3 found: $(python3 --version)"
else
    echo -e "${RED}✗${NC} Python 3 not found. Please install Python 3.11 or higher."
    exit 1
fi

# Check Node version
echo "Checking Node.js version..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version)
    echo -e "${GREEN}✓${NC} Node.js found: $NODE_VERSION"
else
    echo -e "${RED}✗${NC} Node.js not found. Please install Node.js 18 or higher."
    exit 1
fi

echo ""
echo "================================"
echo "Backend Setup"
echo "================================"
echo ""

# Backend setup
cd backend

echo "Creating Python virtual environment..."
python3 -m venv venv
echo -e "${GREEN}✓${NC} Virtual environment created"

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install -r requirements.txt > /dev/null 2>&1
echo -e "${GREEN}✓${NC} Python dependencies installed"

if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo -e "${YELLOW}!${NC} Please edit backend/.env and add your API keys:"
    echo "   - ANTHROPIC_API_KEY"
    echo "   - TAVILY_API_KEY"
else
    echo -e "${GREEN}✓${NC} .env file already exists"
fi

cd ..

echo ""
echo "================================"
echo "Frontend Setup"
echo "================================"
echo ""

# Frontend setup
cd frontend

echo "Installing Node.js dependencies..."
npm install > /dev/null 2>&1
echo -e "${GREEN}✓${NC} Node.js dependencies installed"

if [ ! -f .env.local ]; then
    echo "Creating .env.local file..."
    cp .env.local.example .env.local
    echo -e "${GREEN}✓${NC} .env.local file created"
else
    echo -e "${GREEN}✓${NC} .env.local file already exists"
fi

cd ..

echo ""
echo "================================"
echo "Setup Complete!"
echo "================================"
echo ""
echo -e "${GREEN}Next steps:${NC}"
echo ""
echo "1. Configure API keys in backend/.env:"
echo "   - ANTHROPIC_API_KEY=your_key_here"
echo "   - TAVILY_API_KEY=your_key_here"
echo ""
echo "2. Start the backend:"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   python -m app.main"
echo ""
echo "3. In a new terminal, start the frontend:"
echo "   cd frontend"
echo "   npm run dev"
echo ""
echo "4. Open http://localhost:3000 in your browser"
echo ""
echo -e "${YELLOW}Note:${NC} Make sure both services are running for the platform to work!"
echo ""
