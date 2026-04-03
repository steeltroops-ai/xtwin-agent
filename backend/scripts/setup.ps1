# Setup script for XTwin Agent backend (PowerShell)

Write-Host "XTwin Agent Backend Setup" -ForegroundColor Cyan
Write-Host "=========================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
try {
    $pythonVersion = python --version
    Write-Host "[OK] Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Python is not installed. Please install Python 3.11+ first." -ForegroundColor Red
    exit 1
}
Write-Host ""

# Create virtual environment
Write-Host "[STEP] Creating virtual environment..." -ForegroundColor Yellow
if (-not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "[OK] Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "[INFO] Virtual environment already exists" -ForegroundColor Blue
}
Write-Host ""

# Activate virtual environment
Write-Host "[STEP] Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1
Write-Host "[OK] Virtual environment activated" -ForegroundColor Green
Write-Host ""

# Install dependencies
Write-Host "[STEP] Installing dependencies..." -ForegroundColor Yellow
pip install --upgrade pip
pip install -r requirements.txt -r requirements-dev.txt
Write-Host "[OK] Dependencies installed" -ForegroundColor Green
Write-Host ""

# Generate secret keys if .env doesn't exist
if (-not (Test-Path ".env")) {
    Write-Host "[STEP] Generating secret keys..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    
    $secretKey = python -c "import secrets; print(secrets.token_urlsafe(32))"
    $encryptionKey = python -c "import secrets; print(secrets.token_urlsafe(32))"
    
    # Update .env file
    (Get-Content .env) -replace 'your-secret-key-here-min-32-chars-CHANGE-THIS', $secretKey | Set-Content .env
    (Get-Content .env) -replace 'your-encryption-key-32-chars-CHANGE-THIS', $encryptionKey | Set-Content .env
    
    Write-Host "[OK] Secret keys generated and saved to .env" -ForegroundColor Green
    Write-Host "[WARNING] Please update OPENAI_API_KEY in .env file" -ForegroundColor Yellow
} else {
    Write-Host "[INFO] .env file already exists" -ForegroundColor Blue
}
Write-Host ""

# Check if Docker is running
Write-Host "[STEP] Checking Docker..." -ForegroundColor Yellow
try {
    docker info | Out-Null
    Write-Host "[OK] Docker is running" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Docker is not running. Please start Docker first." -ForegroundColor Red
    exit 1
}
Write-Host ""

# Start Docker services
Write-Host "[STEP] Starting Docker services..." -ForegroundColor Yellow
Set-Location ..
docker-compose up -d
Write-Host "[OK] Docker services started" -ForegroundColor Green
Write-Host ""

# Wait for PostgreSQL to be ready
Write-Host "[STEP] Waiting for PostgreSQL to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 5
Write-Host "[OK] PostgreSQL should be ready" -ForegroundColor Green
Write-Host ""

# Run migrations
Write-Host "[STEP] Running database migrations..." -ForegroundColor Yellow
Set-Location backend
alembic upgrade head
Write-Host "[OK] Migrations complete" -ForegroundColor Green
Write-Host ""

# Run tests
Write-Host "[STEP] Running tests..." -ForegroundColor Yellow
pytest -v
Write-Host ""

Write-Host "[SUCCESS] Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Update OPENAI_API_KEY in backend/.env"
Write-Host "2. Start the development server: uvicorn app.main:app --reload"
Write-Host "3. Visit http://localhost:8000/docs for API documentation"
Write-Host ""
