#!/bin/bash
# Azure App Service startup script
# This is what Azure runs when the app starts

# Change to app directory
cd /home/site/wwwroot

# Install dependencies (if any)
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
fi

# Run the startup script with auto-restart
bash startup.sh