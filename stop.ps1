param (
    [switch]$RemoveVolumes
)

Write-Host "`nStopping HR Bot..." -ForegroundColor Yellow

if ($RemoveVolumes) {
    Write-Host "   Stopping all containers and removing volumes...`n" -ForegroundColor Gray
    $downArgs = @("down", "-v")
} else {
    Write-Host "   Stopping all containers...`n" -ForegroundColor Gray
    $downArgs = @("down")
}

docker-compose @downArgs 2>$null
docker-compose -f docker/docker-compose.dev-openai.yml --env-file .env @downArgs 2>$null
docker-compose -f docker/docker-compose.optimized.yml --env-file .env @downArgs 2>$null

Write-Host "Done!`n" -ForegroundColor Green
