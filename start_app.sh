#!/bin/bash

# Open WebUI Startup Script
# This script starts all required services for Open WebUI with Gemini integration

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  Open WebUI Startup Script${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Check if ports are in use
check_port() {
    if lsof -ti:$1 > /dev/null 2>&1; then
        echo -e "${YELLOW}Port $1 is in use, killing existing process...${NC}"
        lsof -ti:$1 | xargs kill -9 2>/dev/null
        sleep 2
    fi
}

# Start Backend
start_backend() {
    echo -e "${YELLOW}Starting Backend (port 8080)...${NC}"
    cd /Users/tuannvmta98/Documents/VSCode/open-webui/backend
    export CORS_ALLOW_ORIGIN="*"
    nohup bash ./dev.sh > /tmp/backend.log 2>&1 &
    sleep 5
    
    if curl -s http://localhost:8080/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Backend started successfully${NC}"
    else
        echo -e "${RED}✗ Backend failed to start${NC}"
    fi
}

# Start Gemini Proxy
start_gemini_proxy() {
    echo -e "${YELLOW}Starting Gemini Proxy (port 4000)...${NC}"
    cd /Users/tuannvmta98/Documents/VSCode/open-webui/backend
    export GEMINI_API_KEY="AIzaSyAZOeehY7GhziVGxqOK9NppyxhCXA3tJu4"
    nohup python gemini_proxy.py > /tmp/gemini_proxy.log 2>&1 &
    sleep 3
    
    if curl -s http://localhost:4000/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Gemini Proxy started successfully${NC}"
    else
        echo -e "${RED}✗ Gemini Proxy failed to start${NC}"
    fi
}

# Start Frontend
start_frontend() {
    echo -e "${YELLOW}Starting Frontend (port 5174)...${NC}"
    cd /Users/tuannvmta98/Documents/VSCode/open-webui
    nohup npx vite dev --host 0.0.0.0 --port 5174 > /tmp/frontend.log 2>&1 &
    sleep 8
    
    if curl -s http://localhost:5174 > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Frontend started successfully${NC}"
    else
        echo -e "${RED}✗ Frontend failed to start${NC}"
    fi
}

# Stop all services
stop() {
    echo -e "${YELLOW}Stopping all services...${NC}"
    pkill -9 -f "uvicorn.*main.py" 2>/dev/null
    pkill -9 -f "gemini_proxy" 2>/dev/null
    pkill -9 -f "vite" 2>/dev/null
    echo -e "${GREEN}✓ All services stopped${NC}"
}

# Restart all services
restart() {
    stop
    sleep 2
    start
}

# Start all services
start() {
    check_port 8080
    check_port 4000
    check_port 5174
    
    start_backend
    start_gemini_proxy
    start_frontend
    
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}  All services started!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo "Services:"
    echo -e "  ${GREEN}Frontend${NC}:  http://localhost:5174"
    echo -e "  ${GREEN}Backend${NC}:   http://localhost:8080"
    echo -e "  ${GREEN}Gemini${NC}:   http://localhost:4000"
    echo ""
    echo "Gemini Connection Settings:"
    echo "  URL:     http://localhost:4000/v1"
    echo "  API Key: sk-1234"
    echo "  Model:   gemini-2.5-flash"
    echo ""
}

# Show status
status() {
    echo "Service Status:"
    echo ""
    
    if curl -s http://localhost:8080/health > /dev/null 2>&1; then
        echo -e "  ${GREEN}✓${NC} Backend (8080)"
    else
        echo -e "  ${RED}✗${NC} Backend (8080)"
    fi
    
    if curl -s http://localhost:4000/health > /dev/null 2>&1; then
        echo -e "  ${GREEN}✓${NC} Gemini Proxy (4000)"
    else
        echo -e "  ${RED}✗${NC} Gemini Proxy (4000)"
    fi
    
    if curl -s http://localhost:5174 > /dev/null 2>&1; then
        echo -e "  ${GREEN}✓${NC} Frontend (5174)"
    else
        echo -e "  ${RED}✗${NC} Frontend (5174)"
    fi
}

# Show logs
logs() {
    echo "=== Backend Logs ==="
    tail -20 /tmp/backend.log
    echo ""
    echo "=== Gemini Proxy Logs ==="
    tail -20 /tmp/gemini_proxy.log
    echo ""
    echo "=== Frontend Logs ==="
    tail -20 /tmp/frontend.log
}

# Main
case "$1" in
    start)
        start
        ;;
    stop)
        stop
        ;;
    restart)
        restart
        ;;
    status)
        status
        ;;
    logs)
        logs
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|logs}"
        echo ""
        echo "Commands:"
        echo "  start   - Start all services"
        echo "  stop    - Stop all services"
        echo "  restart - Restart all services"
        echo "  status  - Show service status"
        echo "  logs    - Show service logs"
        exit 1
        ;;
esac
