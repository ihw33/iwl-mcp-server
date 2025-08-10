#!/bin/bash
# IWL MCP Server Simple Wrapper Script for Claude Desktop

# Change to script directory
cd "$(dirname "$0")"

# Activate virtual environment
if [ -d ".venv" ]; then
    source .venv/bin/activate
else
    echo "Error: Virtual environment not found at .venv" >&2
    exit 1
fi

# Run the simple MCP server
exec python -m mcp_server.simple_main "$@"