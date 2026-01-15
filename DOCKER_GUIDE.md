## ⚡ Optimized Launch (for fast rebuilds)

### STEP 1: Build the base image (ONLY ONCE!)
```powershell
# Activate BuildKit
$env:DOCKER_BUILDKIT=1

# Build base image with heavy ML dependencies
.\build-base-image.ps1

# OR manually:
docker build -f backend/Dockerfile.base -t hrbot-backend-base:latest backend/
```

**⏱️ This will take 8-10 minutes, but ONLY ONCE!**

### STEP 2: Use optimized compose
```powershell
# First launch
docker-compose -f docker-compose.optimized.yml up --build

# Subsequent launches
docker-compose -f docker-compose.optimized.yml up

# In detached mode
docker-compose -f docker-compose.optimized.yml up -d
```

### Stop:
```powershell
docker-compose -f docker-compose.optimized.yml down
```

## 🔧 Useful commands:
```powershell
# View logs
docker-compose logs -f

# Backend logs only
docker-compose logs -f backend

# Restart a single service
docker-compose restart backend

# Rebuild without cache
docker-compose build --no-cache

# Remove everything (containers, volumes, images)
docker-compose down -v --rmi all

# Check what's running
docker ps
```