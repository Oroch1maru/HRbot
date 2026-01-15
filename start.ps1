# HR Bot - Launch Script

param(
    [Parameter(Position=0)]
    [ValidateSet("ollama", "openai", "build-base", "help")]
    [string]$Mode = "help"
)

function Show-Help {
    Write-Host "`n===============================================" -ForegroundColor Cyan
    Write-Host "  HR Bot - Docker Compose Launcher" -ForegroundColor Cyan
    Write-Host "===============================================`n" -ForegroundColor Cyan
    
    Write-Host "Usage:" -ForegroundColor Yellow
    Write-Host "  .\start.ps1 <mode>`n" -ForegroundColor White
    
    Write-Host "Available modes:`n" -ForegroundColor Yellow
    
    Write-Host "  ollama" -ForegroundColor Green -NoNewline
    Write-Host "      - Run with local Llama (PRODUCTION)"
    Write-Host "              Optimized build + Ollama"
    Write-Host "              Requires: GPU + ~4GB VRAM`n"
    
    Write-Host "  openai" -ForegroundColor Green -NoNewline
    Write-Host "      - Run with OpenAI GPT (for weak laptops)"
    Write-Host "              Optimized build WITHOUT Ollama"
    Write-Host "              For development/testing`n"
    
    Write-Host "  build-base" -ForegroundColor Green -NoNewline
    Write-Host "  - Build base image (heavy dependencies)"
    Write-Host "              Run ONCE or after requirements-base.txt update"
    Write-Host "              Creates hrbot-backend-base with ML libraries`n"
    
    Write-Host "  help" -ForegroundColor Green -NoNewline
    Write-Host "        - Show this help`n"
    
    Write-Host "Examples:" -ForegroundColor Yellow
    Write-Host "  # First run - build base image" -ForegroundColor Gray
    Write-Host "  .\start.ps1 build-base`n" -ForegroundColor Gray
    
    Write-Host "  # Run with local model" -ForegroundColor Gray
    Write-Host "  .\start.ps1 ollama`n" -ForegroundColor Gray
    
    Write-Host "  # Run with OpenAI (for weak laptops)" -ForegroundColor Gray
    Write-Host "  .\start.ps1 openai`n" -ForegroundColor Gray
}

function Build-BaseImage {
    Write-Host "`nBuilding base image with heavy dependencies..." -ForegroundColor Cyan
    Write-Host "This will take ~5-10 minutes (run ONCE)`n" -ForegroundColor Yellow
    
    & ".\docker\build-base-image.ps1"
    
    Write-Host "`nBase image ready!" -ForegroundColor Green
    Write-Host "Now you can run: .\start.ps1 ollama or .\start.ps1 openai`n" -ForegroundColor Gray
}

function Start-Ollama {
    Write-Host "`nStarting with local Ollama (optimized)..." -ForegroundColor Cyan
    Write-Host "  Fast build (cached dependencies)" -ForegroundColor Green
    Write-Host "  Local Llama model" -ForegroundColor Green
    Write-Host "  Requires GPU + ~4GB VRAM`n" -ForegroundColor Yellow
    
    # Check base image
    $baseImage = docker images -q hrbot-backend-base:latest
    if (-not $baseImage) {
        Write-Host "Base image not found. Starting build...`n" -ForegroundColor Yellow
        Build-BaseImage
    }
    
    # Stop any running containers first
    Write-Host "Stopping old containers..." -ForegroundColor Gray
    docker-compose down 2>$null
    docker-compose -f docker/docker-compose.dev-openai.yml --env-file .env down 2>$null
    docker-compose -f docker/docker-compose.optimized.yml --env-file .env down 2>$null
    
    docker-compose -f docker/docker-compose.optimized.yml --env-file .env up -d --build
}

function Start-OpenAI {
    Write-Host "`nStarting with OpenAI (optimized, without Ollama)..." -ForegroundColor Cyan
    Write-Host "  Fast build (cached dependencies)" -ForegroundColor Green
    Write-Host "  Without Ollama (saves resources)" -ForegroundColor Green
    Write-Host "  For weak laptops`n" -ForegroundColor Green
    
    # Check base image
    $baseImage = docker images -q hrbot-backend-base:latest
    if (-not $baseImage) {
        Write-Host "Base image not found. Starting build...`n" -ForegroundColor Yellow
        Build-BaseImage
    }
    
    # Stop any running containers first
    Write-Host "Stopping old containers..." -ForegroundColor Gray
    docker-compose down 2>$null
    docker-compose -f docker/docker-compose.dev-openai.yml --env-file .env down 2>$null
    docker-compose -f docker/docker-compose.optimized.yml --env-file .env down 2>$null
    
    docker-compose -f docker/docker-compose.dev-openai.yml --env-file .env up -d --build
}

# Main
switch ($Mode) {
    "ollama"      { Start-Ollama }
    "openai"      { Start-OpenAI }
    "build-base"  { Build-BaseImage }
    "help"        { Show-Help }
    default       { Show-Help }
}

