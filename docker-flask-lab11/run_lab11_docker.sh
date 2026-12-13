#!/usr/bin/env bash
set -e

echo "=== Section 5: Docker Environment Verification ==="
docker --version
docker ps

echo -e "\n=== Section 6.1: Hello-World Sanity Check ==="
docker run --rm hello-world

echo -e "\n=== Section 6.2-6.3: NGINX Verification & Cleanup ==="
docker rm -f my-nginx 2>/dev/null || true
docker run -d -p 8080:80 --name my-nginx nginx
sleep 2
docker ps --filter "name=my-nginx"
curl -I http://localhost:8080 || true
docker logs my-nginx
docker stop my-nginx
docker ps -a --filter "name=my-nginx"
docker rm my-nginx

echo -e "\n=== Section 7: Build & Run flask-demo:v1 (Port 5000) ==="
docker build -t flask-demo:v1 .
docker rm -f flask-container-v1 2>/dev/null || true
docker run -d -p 5000:5000 --name flask-container-v1 flask-demo:v1

echo -e "\n=== Section 8: Build & Run flask-demo:v2 (Port 5001) ==="
docker build -t flask-demo:v2 .
docker rm -f flask-container-v2 2>/dev/null || true
docker run -d -p 5001:5000 --name flask-container-v2 flask-demo:v2

sleep 2

echo -e "\n=== Section 9: Deliverable Verification Outputs ==="
echo "--- docker --version ---"
docker --version
echo "--- docker ps ---"
docker ps
echo "--- docker images ---"
docker images

echo -e "\n--- Live Endpoint Checks ---"
echo "v1 (http://localhost:5000/):"
curl -s http://localhost:5000/ && echo ""
echo "v2 (http://localhost:5001/info):"
curl -s http://localhost:5001/info && echo ""

echo -e "\nAll Lab 11 containers are running! Open port 5001/info in your browser and capture your screenshots."
