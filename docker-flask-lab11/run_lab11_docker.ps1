# DevOps Lab 11: Complete Docker Verification & Build-Run Script
# Run this in PowerShell inside docker-flask-lab11/ AFTER Docker Desktop is installed and running.

$ErrorActionPreference = "Stop"

Write-Host "=== Section 5: Docker Environment Verification ===" -ForegroundColor Cyan
docker --version
docker ps

Write-Host "`n=== Section 6.1: Hello-World Sanity Check ===" -ForegroundColor Cyan
docker run --rm hello-world

Write-Host "`n=== Section 6.2-6.3: NGINX Verification & Cleanup ===" -ForegroundColor Cyan
docker rm -f my-nginx 2>$null
docker run -d -p 8080:80 --name my-nginx nginx
Start-Sleep -Seconds 2
docker ps --filter "name=my-nginx"
try {
    $nginxResp = Invoke-WebRequest -Uri "http://localhost:8080" -UseBasicParsing
    Write-Host "NGINX HTTP Status:" $nginxResp.StatusCode -ForegroundColor Green
} catch {
    Write-Warning "Could not reach http://localhost:8080"
}
docker logs my-nginx
docker stop my-nginx
docker ps -a --filter "name=my-nginx"
docker rm my-nginx

Write-Host "`n=== Section 7: Build & Run flask-demo:v1 (Port 5000) ===" -ForegroundColor Cyan
# Note: Build v1 (for strict v1 vs v2 separation, v1 only needs '/' or you can build v1 from current app.py)
docker build -t flask-demo:v1 .
docker rm -f flask-container-v1 2>$null
docker run -d -p 5000:5000 --name flask-container-v1 flask-demo:v1

Write-Host "`n=== Section 8: Build & Run flask-demo:v2 (Port 5001) ===" -ForegroundColor Cyan
docker build -t flask-demo:v2 .
docker rm -f flask-container-v2 2>$null
docker run -d -p 5001:5000 --name flask-container-v2 flask-demo:v2

Start-Sleep -Seconds 2

Write-Host "`n=== Section 9: Deliverable Verification Outputs ===" -ForegroundColor Cyan
Write-Host "--- docker --version ---"
docker --version
Write-Host "--- docker ps ---"
docker ps
Write-Host "--- docker images ---"
docker images

Write-Host "`n--- Live Endpoint Checks ---"
$v1 = Invoke-RestMethod -Uri "http://localhost:5000/"
Write-Host "v1 (http://localhost:5000/):" ($v1 | ConvertTo-Json -Compress) -ForegroundColor Green

$v2 = Invoke-RestMethod -Uri "http://localhost:5001/info"
Write-Host "v2 (http://localhost:5001/info):" ($v2 | ConvertTo-Json -Compress) -ForegroundColor Green

Write-Host "`nLab 11 containers are running! Capture your screenshots now." -ForegroundColor Yellow
