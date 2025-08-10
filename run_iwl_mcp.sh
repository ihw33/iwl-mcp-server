#!/bin/bash
# IWL MCP Server Wrapper Script for Claude Desktop
# This script activates the virtual environment and runs the MCP server

# Change to script directory
cd "$(dirname "$0")"

# Activate virtual environment
if [ -d ".venv" ]; then
    source .venv/bin/activate
else
    echo "Error: Virtual environment not found at .venv"
    exit 1
fi

# Run the MCP server
exec python -m mcp_server.main "$@"