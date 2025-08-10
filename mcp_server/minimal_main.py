#!/usr/bin/env python3
"""Minimal MCP Server - For debugging Claude Desktop connection"""

import asyncio
import logging
import sys
import os
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.lowlevel.server import NotificationOptions
import mcp.server.stdio
from mcp import types

# Enhanced logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create server instance
server = Server("iwl-mcp-server")
logger.info("✅ Server instance created")

# Register just ONE simple tool for testing
@server.call_tool()
async def test_tool() -> list[types.TextContent]:
    """Simple test tool"""
    logger.info("🔧 test_tool called")
    return [types.TextContent(
        type="text", 
        text="Hello from IWL MCP Server! 🎉"
    )]

logger.info("✅ Test tool registered")

# Register a simple resource
@server.list_resources()
async def handle_list_resources() -> list[types.Resource]:
    """List available resources"""
    logger.info("📋 list_resources called")
    return [
        types.Resource(
            uri="iwl://test",
            name="IWL Test Resource",
            description="A simple test resource",
            mimeType="text/plain",
        )
    ]

logger.info("✅ Resources registered")

@server.read_resource()
async def handle_read_resource(uri: str) -> str:
    """Read a resource"""
    logger.info(f"📖 read_resource called with URI: {uri}")
    if uri == "iwl://test":
        return "This is a test resource from IWL MCP Server!"
    else:
        logger.error(f"❌ Unknown resource: {uri}")
        raise ValueError(f"Unknown resource: {uri}")

logger.info("✅ Resource reader registered")

async def main():
    """Run the minimal MCP server"""
    logger.info("🚀 Starting Minimal IWL MCP Server...")
    logger.info("🔧 Environment check:")
    logger.info(f"  Python version: {sys.version}")
    logger.info(f"  Working directory: {os.getcwd()}")
    logger.info(f"  Server capabilities: {server.get_capabilities}")
    
    try:
        logger.info("📡 Setting up STDIO transport...")
        
        # Use stdio transport
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            logger.info("✅ STDIO streams established")
            
            logger.info("🔧 Creating initialization options...")
            init_options = InitializationOptions(
                server_name="iwl-mcp-server",
                server_version="1.0.0-minimal",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            )
            logger.info("✅ Initialization options created")
            
            logger.info("🚀 Starting server run loop...")
            await server.run(read_stream, write_stream, init_options)
            
    except Exception as e:
        logger.error(f"❌ Server error: {e}")
        logger.exception("Full exception details:")
        raise

if __name__ == "__main__":
    logger.info("🎬 Script started")
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("⚠️ Server stopped by user")
    except Exception as e:
        logger.error(f"💥 Fatal error: {e}")
        logger.exception("Fatal exception details:")
        sys.exit(1)