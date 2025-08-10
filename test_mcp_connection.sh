#!/bin/bash
# Test MCP Server Connection

echo "🧪 Testing IWL MCP Server Connection..."
echo ""

# Check if virtual environment exists
if [ ! -d "/Users/m4_macbook/iwl-mcp-server/.venv" ]; then
    echo "❌ Virtual environment not found!"
    exit 1
fi

# Check wrapper script
if [ ! -f "/Users/m4_macbook/iwl-mcp-server/run_iwl_simple.sh" ]; then
    echo "❌ Wrapper script not found!"
    exit 1
fi

echo "✅ Virtual environment found"
echo "✅ Wrapper script found"
echo ""

# Test Python and MCP
cd /Users/m4_macbook/iwl-mcp-server
source .venv/bin/activate
echo "Python version: $(python --version)"
echo "MCP module: $(python -c 'import mcp; print("OK")' 2>&1)"
echo ""

# Test import
echo "Testing server import..."
python -c "import mcp_server.simple_main; print('✅ Server imports successfully')" 2>&1 | head -5
echo ""

echo "📋 Environment variables needed:"
echo "  GITHUB_TOKEN: ${GITHUB_TOKEN:+Set}"
echo "  GITHUB_OWNER: ${GITHUB_OWNER:-Not set}"
echo "  GITHUB_REPO: ${GITHUB_REPO:-Not set}"
echo "  OBS_VAULT_PATH: ${OBS_VAULT_PATH:-Not set}"
echo ""

echo "🚀 To manually test the server, run:"
echo "  cd /Users/m4_macbook/iwl-mcp-server"
echo "  ./run_iwl_simple.sh"