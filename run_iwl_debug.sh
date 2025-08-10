#!/bin/bash
# IWL MCP Server Debug Wrapper Script

# Change to script directory
cd "$(dirname "$0")"

# Create logs directory
mkdir -p logs

# Activate virtual environment
if [ -d ".venv" ]; then
    source .venv/bin/activate
else
    echo "Error: Virtual environment not found at .venv" >> logs/error.log
    exit 1
fi

# Log startup
echo "$(date): Starting IWL MCP Server..." >> logs/startup.log
echo "Environment:" >> logs/startup.log
env | grep -E "(GITHUB|OBS|IWL)" >> logs/startup.log
echo "Arguments: $@" >> logs/startup.log

# Run the simple MCP server with logging
exec python -m mcp_server.simple_main "$@" 2>> logs/stderr.log 1>> logs/stdout.log