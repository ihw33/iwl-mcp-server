#!/bin/bash
# IWL MCP Server HTTP Mode Wrapper for ChatGPT Integration

# Change to script directory
cd "$(dirname "$0")"

# Load environment variables
if [ -f ".env" ]; then
    set -a  # automatically export variables
    source .env
    set +a
fi

# Activate virtual environment
if [ -d ".venv" ]; then
    source .venv/bin/activate
else
    echo "❌ Error: Virtual environment not found at .venv" >&2
    exit 1
fi

echo "🚀 Starting IWL MCP Server in HTTP mode..."
echo "📡 URL: http://127.0.0.1:27123"
echo "🔐 Auth Token: ${MCP_AUTH_TOKEN:0:10}..." 
echo "📁 Vault: $OBS_VAULT_PATH"
echo "🐙 GitHub: $GITHUB_OWNER/$GITHUB_REPO"
echo ""
echo "Available endpoints:"
echo "  GET  /health        - Health check"
echo "  GET  /tools         - List all tools"  
echo "  POST /execute/{tool} - Execute specific tool"
echo ""

# Run the HTTP server
exec python -m mcp_server.http_main "$@"