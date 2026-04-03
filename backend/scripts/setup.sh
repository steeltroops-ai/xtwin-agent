#!/bin/bash
# Setup script for XTwin Agent backend

set -e

echo "XTwin Agent Backend Setup"
echo "========================="
echo ""

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo "[ERROR] Python is not installed. Please install Python 3.11+ first."
    exit 1
fi

echo "[OK] Python found: $(python --version)"
echo ""

# Create virtual environment
echo "[STEP] Creating virtual environment..."
if [ ! -d "venv" ]; then
    python -m venv venv
    echo "[OK] Virtual environment created"
else
    echo "[INFO] Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "[STEP] Activating virtual environment..."
source venv/bin/activate || . venv/Scripts/activate
echo "[OK] Virtual environment activated"
echo ""

# Install dependencies
echo "[STEP] Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt -r requirements-dev.txt
echo "[OK] Dependencies installed"
echo ""

# Generate secret keys if .env doesn't exist
if [ ! -f ".env" ]; then
    echo "[STEP] Generating secret keys..."
    cp .env.example .env
    
    SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
    ENCRYPTION_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(32))")
    
    # Update .env file (works on both Linux and macOS)
    if [[ "$OSTYPE" == "darwin"* ]]; then
        sed -i '' "s/your-secret-key-here-min-32-chars-CHANGE-THIS/$SECRET_KEY/" .env
        sed -i '' "s/your-encryption-key-32-chars-CHANGE-THIS/$ENCRYPTION_KEY/" .env
    else
        sed -i "s/your-secret-key-here-min-32-chars-CHANGE-THIS/$SECRET_KEY/" .env
        sed -i "s/your-encryption-key-32-chars-CHANGE-THIS/$ENCRYPTION_KEY/" .env
    fi
    
    echo "[OK] Secret keys generated and saved to .env"
    echo "[WARNING] Please update OPENAI_API_KEY in .env file"
else
    echo "[INFO] .env file already exists"
fi
echo ""

# Check if Docker is running
echo "[STEP] Checking Docker..."
if ! docker info &> /dev/null; then
    echo "[ERROR] Docker is not running. Please start Docker first."
    exit 1
fi
echo "[OK] Docker is running"
echo ""

# Start Docker services
echo "[STEP] Starting Docker services..."
cd ..
docker-compose up -d
echo "[OK] Docker services started"
echo ""

# Wait for PostgreSQL to be ready
echo "[STEP] Waiting for PostgreSQL to be ready..."
sleep 5
echo "[OK] PostgreSQL should be ready"
echo ""

# Run migrations
echo "[STEP] Running database migrations..."
cd backend
alembic upgrade head
echo "[OK] Migrations complete"
echo ""

# Run tests
echo "[STEP] Running tests..."
pytest -v
echo ""

echo "[SUCCESS] Setup complete!"
echo ""
echo "Next steps:"
echo "1. Update OPENAI_API_KEY in backend/.env"
echo "2. Start the development server: uvicorn app.main:app --reload"
echo "3. Visit http://localhost:8000/docs for API documentation"
echo ""
