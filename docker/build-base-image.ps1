Write-Host "🚀 Building base image with heavy ML dependencies..." -ForegroundColor Cyan
Write-Host "This will take 5-10 minutes but only needs to be done once!" -ForegroundColor Yellow
Write-Host ""

$env:DOCKER_BUILDKIT=1

docker build -f backend/Dockerfile.base -t hrbot-backend-base:latest backend/

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ Base image built successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Image size: " -ForegroundColor Cyan
    docker images hrbot-backend-base:latest
    Write-Host ""
    Write-Host "Now you can use Dockerfile.optimized for faster builds!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "❌ Build failed!" -ForegroundColor Red
    exit 1
}
