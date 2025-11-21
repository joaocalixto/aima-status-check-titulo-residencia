#!/bin/bash
# Setup script for AIMA Portal scraper cron job
# This script adds a daily cron job to run the scraper at 09:00 AM

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "=========================================="
echo "AIMA Portal Scraper - Cron Setup"
echo "=========================================="
echo ""

# Get the absolute path of the project directory
PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PYTHON_PATH=$(which python3)

echo -e "${YELLOW}Project Directory:${NC} $PROJECT_DIR"
echo -e "${YELLOW}Python Path:${NC} $PYTHON_PATH"
echo ""

# Check if Python3 is installed
if [ ! -f "$PYTHON_PATH" ]; then
    echo -e "${RED}Error: python3 not found. Please install Python 3.${NC}"
    exit 1
fi

# Check if scraper.py exists
if [ ! -f "$PROJECT_DIR/scraper.py" ]; then
    echo -e "${RED}Error: scraper.py not found in $PROJECT_DIR${NC}"
    exit 1
fi

# Check if .env file exists
if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo -e "${YELLOW}Warning: .env file not found.${NC}"
    echo -e "${YELLOW}Please copy .env.example to .env and fill in your credentials.${NC}"
    echo ""
    read -p "Do you want to continue anyway? (y/n): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled."
        exit 1
    fi
fi

# Create the cron job command
CRON_COMMAND="0 9 * * * cd $PROJECT_DIR && $PYTHON_PATH $PROJECT_DIR/scraper.py >> $PROJECT_DIR/cron.log 2>&1"

echo "The following cron job will be added:"
echo -e "${GREEN}$CRON_COMMAND${NC}"
echo ""
echo "This will run the scraper daily at 09:00 AM"
echo ""

# Ask for confirmation
read -p "Do you want to add this cron job? (y/n): " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Setup cancelled."
    exit 0
fi

# Backup current crontab
crontab -l > /tmp/crontab_backup_$(date +%Y%m%d_%H%M%S).txt 2>/dev/null
echo -e "${GREEN}Current crontab backed up to /tmp/${NC}"

# Check if the cron job already exists
EXISTING_CRON=$(crontab -l 2>/dev/null | grep -F "scraper.py")

if [ ! -z "$EXISTING_CRON" ]; then
    echo -e "${YELLOW}Warning: A similar cron job already exists:${NC}"
    echo "$EXISTING_CRON"
    echo ""
    read -p "Do you want to replace it? (y/n): " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Remove existing scraper cron jobs
        (crontab -l 2>/dev/null | grep -vF "scraper.py"; echo "$CRON_COMMAND") | crontab -
        echo -e "${GREEN}✓ Cron job replaced successfully!${NC}"
    else
        echo "Keeping existing cron job. Setup cancelled."
        exit 0
    fi
else
    # Add the new cron job
    (crontab -l 2>/dev/null; echo "$CRON_COMMAND") | crontab -
    echo -e "${GREEN}✓ Cron job added successfully!${NC}"
fi

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Your scraper will now run daily at 09:00 AM."
echo ""
echo "Useful commands:"
echo "  • View cron jobs:     crontab -l"
echo "  • Edit cron jobs:     crontab -e"
echo "  • Remove cron jobs:   crontab -r"
echo "  • View logs:          tail -f $PROJECT_DIR/cron.log"
echo "  • View scraper logs:  tail -f $PROJECT_DIR/scraper.log"
echo "  • Test manually:      cd $PROJECT_DIR && $PYTHON_PATH scraper.py"
echo ""
echo -e "${YELLOW}Note: Make sure your Mac is on and awake at 09:00 AM for the job to run.${NC}"
echo ""

