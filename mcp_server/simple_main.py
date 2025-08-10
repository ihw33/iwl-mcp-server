#!/usr/bin/env python3
"""Simple MCP Server - Minimal Implementation for Claude Desktop"""

import asyncio
import logging
import os
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.lowlevel.server import NotificationOptions
import mcp.server.stdio
from mcp import types

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create server instance
server = Server("iwl-mcp-server")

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
from mcp_server.tools.notion import (
    notion_create_database, notion_create_kanban_board,
    notion_create_page_item, notion_update_page_status,
    notion_query_database, notion_bulk_create_tasks
)

# Register Obsidian tools
@server.call_tool()
async def obs_search_tool(keyword: str, subdir: str = "") -> list[types.TextContent]:
    result = obs_search(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        keyword, subdir
    )
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def obs_read_tool(rel_path: str) -> list[types.TextContent]:
    result = obs_read(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        rel_path
    )
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def obs_upsert_markdown_tool(rel_path: str, content: str) -> list[types.TextContent]:
    result = obs_upsert_markdown(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        rel_path, content
    )
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def obs_create_iwl_note_tool(
    category: str, title: str, body: str,
    tags: list[str] = None, ymd: str = None
) -> list[types.TextContent]:
    result = obs_create_iwl_note(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        category, title, body, tags or [], ymd
    )
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def obs_append_section_tool(rel_path: str, content: str) -> list[types.TextContent]:
    result = obs_append_section(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        rel_path, content
    )
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def obs_move_file_tool(src_rel_path: str, dst_rel_path: str) -> list[types.TextContent]:
    result = obs_move_file(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        src_rel_path, dst_rel_path
    )
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def obs_lint_markdown_tool(rel_path: str) -> list[types.TextContent]:
    result = obs_lint_markdown(
        os.getenv("OBS_VAULT_PATH", "/tmp"),
        rel_path
    )
    return [types.TextContent(type="text", text=str(result))]

# Register GitHub tools
@server.call_tool()
async def gh_create_branch_tool(branch_name: str, from_branch: str = "main") -> list[types.TextContent]:
    result = gh_create_branch(branch_name, from_branch)
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def gh_upsert_file_tool(
    branch: str, path: str, content: str, 
    commit_message: str, author: str = None
) -> list[types.TextContent]:
    result = gh_upsert_file(branch, path, content, commit_message, author)
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def gh_create_pr_tool(
    branch: str, title: str, body: str,
    base: str = "main", draft: bool = False
) -> list[types.TextContent]:
    result = gh_create_pr(branch, title, body, base, draft)
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def gh_get_pr_tool(number: int) -> list[types.TextContent]:
    result = gh_get_pr(number)
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def gh_list_pr_tool(
    state: str = "open", head: str = None, base: str = None
) -> list[types.TextContent]:
    result = gh_list_pr(state, head, base)
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def gh_add_labels_tool(number: int, labels: list[str]) -> list[types.TextContent]:
    result = gh_add_labels(number, labels)
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def gh_remove_label_tool(number: int, label: str) -> list[types.TextContent]:
    result = gh_remove_label(number, label)
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def gh_comment_pr_tool(number: int, body: str) -> list[types.TextContent]:
    result = gh_comment_pr(number, body)
    return [types.TextContent(type="text", text=str(result))]

# Register Notion tools
@server.call_tool()
async def notion_create_kanban_board_tool(
    parent_page_id: str, board_name: str = "IWL v.04 실행 체크리스트"
) -> list[types.TextContent]:
    result = notion_create_kanban_board(parent_page_id, board_name)
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def notion_create_page_item_tool(
    database_id: str, task_name: str, status: str = "📝 Backlog",
    category: str = "", priority: str = "Medium", assignee: str = "", notes: str = ""
) -> list[types.TextContent]:
    result = notion_create_page_item(database_id, task_name, status, category, priority, assignee, notes)
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def notion_update_page_status_tool(
    page_id: str, new_status: str
) -> list[types.TextContent]:
    result = notion_update_page_status(page_id, new_status)
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def notion_query_database_tool(
    database_id: str, filter_conditions: str = "{}", sorts: str = "[]"
) -> list[types.TextContent]:
    import json
    filter_dict = json.loads(filter_conditions) if filter_conditions != "{}" else None
    sorts_list = json.loads(sorts) if sorts != "[]" else None
    result = notion_query_database(database_id, filter_dict, sorts_list)
    return [types.TextContent(type="text", text=str(result))]

@server.call_tool()
async def notion_bulk_create_tasks_tool(
    database_id: str, tasks_json: str
) -> list[types.TextContent]:
    import json
    tasks = json.loads(tasks_json)
    result = notion_bulk_create_tasks(database_id, tasks)
    return [types.TextContent(type="text", text=str(result))]

async def main():
    """Run the MCP server"""
    logger.info("🚀 Starting Simple IWL MCP Server...")
    
    # Use stdio transport
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="iwl-mcp-server",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())