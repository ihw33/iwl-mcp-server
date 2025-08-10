#!/bin/bash
# Minimal IWL MCP Server Debug Wrapper

# Change to script directory
cd "$(dirname "$0")"

# Create logs directory
mkdir -p logs

# Activate virtual environment
if [ -d ".venv" ]; then
    source .venv/bin/activate
else
    echo "Error: Virtual environment not found at .venv" >&2
    exit 1
fi

# Log startup with timestamp
echo "$(date): Starting Minimal IWL MCP Server..." >> logs/minimal_startup.log
echo "Environment:" >> logs/minimal_startup.log
env | grep -E "(GITHUB|OBS|IWL)" >> logs/minimal_startup.log
echo "Arguments: $@" >> logs/minimal_startup.log
echo "Python path: $(which python)" >> logs/minimal_startup.log
echo "MCP module check:" >> logs/minimal_startup.log
python -c "import mcp; print('MCP OK')" >> logs/minimal_startup.log 2>&1

# Run the minimal MCP server with enhanced logging
exec python -m mcp_server.minimal_main "$@" 2>> logs/minimal_stderr.log 1>> logs/minimal_stdout.log