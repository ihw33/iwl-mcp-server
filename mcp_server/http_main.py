#!/usr/bin/env python3
"""IWL MCP Server - HTTP Mode for ChatGPT Integration"""

import os
import logging
import uvicorn
from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.lowlevel.server import NotificationOptions
from mcp import types
import json

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not available, using system environment")

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="IWL MCP Server",
    description="IWL GitHub ↔ Obsidian Integration Server",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ChatGPT needs access
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer(auto_error=False)
MCP_AUTH_TOKEN = os.getenv("MCP_AUTH_TOKEN")

def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)):
    """Verify Bearer token if MCP_AUTH_TOKEN is set"""
    if MCP_AUTH_TOKEN:
        if not credentials or credentials.credentials != MCP_AUTH_TOKEN:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
    return True

# Create MCP server instance
mcp_server = Server("iwl-mcp-server")

# Import all tools
from mcp_server.tools.obsidian import (
    obs_search, obs_read, obs_upsert_markdown, 
    obs_create_iwl_note, obs_append_section, 
    obs_move_file, obs_lint_markdown
)
from mcp_server.tools.github import (
    gh_create_branch, gh_upsert_file, gh_create_pr,
    gh_get_pr, gh_list_pr, gh_add_labels, 
    gh_remove_label, gh_comment_pr
)

# Register Obsidian tools
@mcp_server.call_tool()
async def obs_search_tool(keyword: str, subdir: str = "") -> list[types.TextContent]:
    result = obs_search(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        keyword, subdir
    )
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def obs_read_tool(rel_path: str) -> list[types.TextContent]:
    result = obs_read(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        rel_path
    )
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def obs_upsert_markdown_tool(rel_path: str, content: str) -> list[types.TextContent]:
    result = obs_upsert_markdown(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        rel_path, content
    )
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def obs_create_iwl_note_tool(
    category: str, title: str, body: str,
    tags: list[str] = None, ymd: str = None
) -> list[types.TextContent]:
    result = obs_create_iwl_note(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        category, title, body, tags or [], ymd
    )
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def obs_append_section_tool(rel_path: str, content: str) -> list[types.TextContent]:
    result = obs_append_section(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        rel_path, content
    )
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def obs_move_file_tool(src_rel_path: str, dst_rel_path: str) -> list[types.TextContent]:
    result = obs_move_file(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        src_rel_path, dst_rel_path
    )
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def obs_lint_markdown_tool(rel_path: str) -> list[types.TextContent]:
    result = obs_lint_markdown(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        rel_path
    )
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

# Register GitHub tools
@mcp_server.call_tool()
async def gh_create_branch_tool(branch_name: str, from_branch: str = "main") -> list[types.TextContent]:
    result = gh_create_branch(branch_name, from_branch)
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def gh_upsert_file_tool(
    branch: str, path: str, content: str, 
    commit_message: str, author: str = None
) -> list[types.TextContent]:
    result = gh_upsert_file(branch, path, content, commit_message, author)
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def gh_create_pr_tool(
    branch: str, title: str, body: str,
    base: str = "main", draft: bool = False
) -> list[types.TextContent]:
    result = gh_create_pr(branch, title, body, base, draft)
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def gh_get_pr_tool(number: int) -> list[types.TextContent]:
    result = gh_get_pr(number)
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def gh_list_pr_tool(
    state: str = "open", head: str = None, base: str = None
) -> list[types.TextContent]:
    result = gh_list_pr(state, head, base)
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def gh_add_labels_tool(number: int, labels: list[str]) -> list[types.TextContent]:
    result = gh_add_labels(number, labels)
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def gh_remove_label_tool(number: int, label: str) -> list[types.TextContent]:
    result = gh_remove_label(number, label)
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

@mcp_server.call_tool()
async def gh_comment_pr_tool(number: int, body: str) -> list[types.TextContent]:
    result = gh_comment_pr(number, body)
    return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with server info"""
    return {
        "message": "IWL MCP Server - HTTP Mode",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "tools": "/tools",
            "execute": "/execute/{tool_name}"
        },
        "documentation": "/docs",
        "status": "running"
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "OK",
        "server": "iwl-mcp-server",
        "version": "1.0.0",
        "tools": 14,
        "auth": "enabled" if MCP_AUTH_TOKEN else "disabled",
        "vault_configured": bool(os.getenv("OBS_VAULT_PATH")),
        "github_configured": bool(os.getenv("GITHUB_TOKEN"))
    }

# MCP tools list endpoint
@app.get("/tools")
async def list_tools(authenticated: bool = Depends(verify_token)):
    """List all available MCP tools"""
    tools = []
    
    # Get registered tools from MCP server
    capabilities = mcp_server.get_capabilities(
        notification_options=NotificationOptions(),
        experimental_capabilities={},
    )
    
    # Extract tool names
    obsidian_tools = [
        "obs_search_tool", "obs_read_tool", "obs_upsert_markdown_tool",
        "obs_create_iwl_note_tool", "obs_append_section_tool", 
        "obs_move_file_tool", "obs_lint_markdown_tool"
    ]
    
    github_tools = [
        "gh_create_branch_tool", "gh_upsert_file_tool", "gh_create_pr_tool",
        "gh_get_pr_tool", "gh_list_pr_tool", "gh_add_labels_tool",
        "gh_remove_label_tool", "gh_comment_pr_tool"
    ]
    
    return {
        "total_tools": len(obsidian_tools) + len(github_tools),
        "obsidian_tools": obsidian_tools,
        "github_tools": github_tools,
        "capabilities": capabilities.model_dump() if hasattr(capabilities, 'model_dump') else str(capabilities)
    }

# MCP tool execution endpoint (for ChatGPT)
@app.post("/execute/{tool_name}")
async def execute_tool(
    tool_name: str, 
    params: dict,
    authenticated: bool = Depends(verify_token)
):
    """Execute a specific MCP tool"""
    logger.info(f"Executing tool: {tool_name} with params: {params}")
    
    # Map tool names to functions
    tool_map = {
        # Obsidian tools
        "obs_search_tool": lambda: obs_search_tool(**params),
        "obs_read_tool": lambda: obs_read_tool(**params),
        "obs_upsert_markdown_tool": lambda: obs_upsert_markdown_tool(**params),
        "obs_create_iwl_note_tool": lambda: obs_create_iwl_note_tool(**params),
        "obs_append_section_tool": lambda: obs_append_section_tool(**params),
        "obs_move_file_tool": lambda: obs_move_file_tool(**params),
        "obs_lint_markdown_tool": lambda: obs_lint_markdown_tool(**params),
        
        # GitHub tools  
        "gh_create_branch_tool": lambda: gh_create_branch_tool(**params),
        "gh_upsert_file_tool": lambda: gh_upsert_file_tool(**params),
        "gh_create_pr_tool": lambda: gh_create_pr_tool(**params),
        "gh_get_pr_tool": lambda: gh_get_pr_tool(**params),
        "gh_list_pr_tool": lambda: gh_list_pr_tool(**params),
        "gh_add_labels_tool": lambda: gh_add_labels_tool(**params),
        "gh_remove_label_tool": lambda: gh_remove_label_tool(**params),
        "gh_comment_pr_tool": lambda: gh_comment_pr_tool(**params),
    }
    
    if tool_name not in tool_map:
        raise HTTPException(status_code=404, detail=f"Tool '{tool_name}' not found")
    
    try:
        result = await tool_map[tool_name]()
        return {
            "tool": tool_name,
            "success": True,
            "result": result
        }
    except Exception as e:
        logger.error(f"Tool execution error: {e}")
        raise HTTPException(status_code=500, detail=f"Tool execution failed: {str(e)}")

if __name__ == "__main__":
    logger.info("🚀 Starting IWL MCP Server in HTTP mode...")
    logger.info(f"📁 Vault: {os.getenv('OBS_VAULT_PATH', 'Not configured')}")
    logger.info(f"🐙 GitHub: {os.getenv('GITHUB_OWNER', 'Not configured')}/{os.getenv('GITHUB_REPO', 'Not configured')}")
    logger.info(f"🔐 Auth: {'Enabled' if MCP_AUTH_TOKEN else 'Disabled'}")
    logger.info("✅ All 14 MCP tools registered for HTTP mode")
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=27123,
        log_level="info"
    )