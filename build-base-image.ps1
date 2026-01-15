# Скрипт для побудови базового образу
# Запускати один раз або коли змінюються важкі залежності

Write-Host "🚀 Building base image with heavy ML dependencies..." -ForegroundColor Cyan
Write-Host "This will take 5-10 minutes but only needs to be done once!" -ForegroundColor Yellow
Write-Host ""

$env:DOCKER_BUILDKIT=1

# Build base image
docker build -f backend/Dockerfile.base -t hrbot-backend-base:latest backend/

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ Base image built successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Розмір образу:" -ForegroundColor Cyan
    docker images hrbot-backend-base:latest
    Write-Host ""
    Write-Host "Тепер можна використовувати Dockerfile.optimized для швидших збірок!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "❌ Build failed!" -ForegroundColor Red
    exit 1
}
