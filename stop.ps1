# HR Bot - Stop Script

Write-Host "`nStopping HR Bot..." -ForegroundColor Yellow
Write-Host "   Stopping all containers...`n" -ForegroundColor Gray

docker-compose down 2>$null
docker-compose -f docker/docker-compose.dev-openai.yml --env-file .env down 2>$null
docker-compose -f docker/docker-compose.optimized.yml --env-file .env down 2>$null

Write-Host "Done!`n" -ForegroundColor Green
