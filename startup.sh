#!/bin/bash
# Twitch Chat Scraper - Startup Script with Auto-Restart
# This script keeps the scraper running and restarts it if it crashes

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/scraper.py"
LOG_FILE="$SCRIPT_DIR/scraper.log"
RESTART_DELAY=10
MAX_RESTARTS_PER_HOUR=10

# Tracking restarts
RESTART_COUNT=0
RESTART_TIMES=()

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Twitch Chat Scraper - Startup${NC}"
echo -e "${GREEN}========================================${NC}"
echo "Script location: $SCRIPT_DIR"
echo "Log file: $LOG_FILE"
echo ""

# Function to check restart rate
check_restart_rate() {
    local now=$(date +%s)
    local hour_ago=$((now - 3600))
    
    # Remove old timestamps (older than 1 hour)
    RESTART_TIMES=("${RESTART_TIMES[@]}" "$now")
    RESTART_TIMES=($(printf '%s\n' "${RESTART_TIMES[@]}" | awk -v threshold="$hour_ago" '$1 > threshold'))
    
    if [ ${#RESTART_TIMES[@]} -gt $MAX_RESTARTS_PER_HOUR ]; then
        echo -e "${RED}ERROR: Too many restarts ($MAX_RESTARTS_PER_HOUR+) in the last hour${NC}"
        echo -e "${RED}Giving up to prevent restart loop${NC}"
        exit 1
    fi
}

# Function to run the scraper
run_scraper() {
    echo -e "${GREEN}$(date '+%Y-%m-%d %H:%M:%S') - Starting scraper...${NC}"
    cd "$SCRIPT_DIR"
    
    if [ ! -f ".env" ]; then
        echo -e "${RED}ERROR: .env file not found in $SCRIPT_DIR${NC}"
        echo "Please create .env with your Twitch credentials"
        exit 1
    fi
    
    python3 "$PYTHON_SCRIPT" 2>&1 | tee -a "$LOG_FILE"
}

# Main loop
while true; do
    check_restart_rate
    
    RESTART_COUNT=$((RESTART_COUNT + 1))
    
    echo -e "${YELLOW}$(date '+%Y-%m-%d %H:%M:%S') - Attempt #$RESTART_COUNT${NC}"
    
    # Run scraper (will exit on error or keyboard interrupt)
    if ! run_scraper; then
        EXIT_CODE=$?
        echo -e "${RED}$(date '+%Y-%m-%d %H:%M:%S') - Scraper exited with code $EXIT_CODE${NC}"
    fi
    
    # Wait before restarting
    echo -e "${YELLOW}$(date '+%Y-%m-%d %H:%M:%S') - Restarting in $RESTART_DELAY seconds...${NC}"
    sleep $RESTART_DELAY
done