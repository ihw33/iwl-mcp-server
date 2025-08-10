"""IWL MCP Server - Complete Implementation"""

import os
import asyncio
import logging
import unicodedata
from datetime import datetime
from typing import Any, Dict, List, Optional

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not available, using system environment")

# MCP SDK imports
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.lowlevel.server import NotificationOptions
import mcp.server.stdio
import mcp.types as types

# Import our tools
from .tools.obsidian import (
    obs_upsert_markdown,
    obs_read,
    obs_search,
    obs_create_iwl_note,
    obs_append_section,
    obs_move_file,
    obs_lint_markdown,
    normalize_text
)
from .tools.github import (
    gh_add_labels,
    gh_remove_label,
    gh_comment_pr,
    gh_create_branch,
    gh_upsert_file,
    gh_create_pr,
    gh_get_pr,
    gh_list_pr,
    normalize_content
)
from .tools.naming import standardize_filename, parse_iwl_filename
from .tools.security import safe_join, validate_vault_path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize MCP server
server = Server("iwl-mcp-server")

def ensure_nfc_normalized(text: str) -> str:
    """모든 문자열을 NFC 정규화 및 UTF-8 LF 개행 강제"""
    if not isinstance(text, str):
        return text
    
    # NFC 유니코드 정규화
    normalized = unicodedata.normalize('NFC', text)
    # LF 개행 강제
    normalized = normalized.replace('\r\n', '\n').replace('\r', '\n')
    
    return normalized

def log_tool_call(tool_name: str, **kwargs) -> None:
    """도구 호출 로그 (핵심 인자만)"""
    # 민감한 정보 마스킹
    masked_args = {}
    for key, value in kwargs.items():
        if key.lower() in ['token', 'password', 'secret']:
            masked_args[key] = '***'
        elif isinstance(value, str) and len(value) > 50:
            masked_args[key] = value[:50] + '...'
        else:
            masked_args[key] = value
    
    logger.info(f"Tool called: {tool_name} with args: {masked_args}")

# ===== OBSIDIAN TOOLS =====

@server.call_tool()
async def obs_search(arguments: dict) -> list[types.TextContent]:
    """문서 검색 도구"""
    keyword = ensure_nfc_normalized(arguments.get("keyword", ""))
    subdir = ensure_nfc_normalized(arguments.get("subdir", ""))
    
    log_tool_call("obs.search", keyword=keyword, subdir=subdir)
    
    vault_path = os.getenv('OBS_VAULT_PATH')
    if not vault_path:
        return [types.TextContent(type="text", text="Error: OBS_VAULT_PATH not configured")]
    
    try:
        result = obs_search(vault_path, keyword, subdir)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"obs.search error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def obs_read(arguments: dict) -> list[types.TextContent]:
    """문서 읽기 도구"""
    rel_path = ensure_nfc_normalized(arguments.get("rel_path", ""))
    
    log_tool_call("obs.read", rel_path=rel_path)
    
    vault_path = os.getenv('OBS_VAULT_PATH')
    if not vault_path:
        return [types.TextContent(type="text", text="Error: OBS_VAULT_PATH not configured")]
    
    try:
        result = obs_read(vault_path, rel_path)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"obs.read error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def obs_upsert_markdown(arguments: dict) -> list[types.TextContent]:
    """문서 생성/업데이트 도구"""
    rel_path = ensure_nfc_normalized(arguments.get("rel_path", ""))
    content = ensure_nfc_normalized(arguments.get("content", ""))
    
    log_tool_call("obs.upsert_markdown", rel_path=rel_path, content_length=len(content))
    
    vault_path = os.getenv('OBS_VAULT_PATH')
    if not vault_path:
        return [types.TextContent(type="text", text="Error: OBS_VAULT_PATH not configured")]
    
    try:
        result = obs_upsert_markdown(vault_path, rel_path, content)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"obs.upsert_markdown error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def obs_create_iwl_note(arguments: dict) -> list[types.TextContent]:
    """IWL 표준 노트 생성 도구"""
    category = ensure_nfc_normalized(arguments.get("category", ""))
    title = ensure_nfc_normalized(arguments.get("title", ""))
    body = ensure_nfc_normalized(arguments.get("body", ""))
    tags = arguments.get("tags", [])
    ymd = arguments.get("ymd")  # Optional date override
    
    log_tool_call("obs.create_iwl_note", category=category, title=title, tags=tags)
    
    vault_path = os.getenv('OBS_VAULT_PATH')
    if not vault_path:
        return [types.TextContent(type="text", text="Error: OBS_VAULT_PATH not configured")]
    
    try:
        # ymd가 제공되면 standardize_filename에 전달
        if ymd:
            filename = standardize_filename(category, title, ymd)
            # 카테고리 디렉토리에 저장
            rel_path = f"{category}/{filename}"
            # 프론트매터와 함께 전체 내용 구성
            frontmatter_lines = [
                "---",
                f"author: {os.getenv('IWL_DEFAULT_AUTHOR', 'IWL')}",
                f"version: {os.getenv('IWL_DEFAULT_VERSION', 'v1.0.0')}",
                f"created: {datetime.now().isoformat()}",
                f"category: {category}",
            ]
            if tags:
                normalized_tags = [ensure_nfc_normalized(tag) for tag in tags]
                frontmatter_lines.append(f"tags: {normalized_tags}")
            frontmatter_lines.extend(["---", ""])
            
            full_content = "\n".join(frontmatter_lines) + body.strip() + "\n"
            result = obs_upsert_markdown(vault_path, rel_path, full_content)
            
            if result["success"]:
                result.update({
                    "iwl_filename": filename,
                    "category": category,
                    "title": title,
                    "frontmatter_added": True,
                    "iwl_standard": True
                })
        else:
            result = obs_create_iwl_note(vault_path, category, title, body, tags)
            
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"obs.create_iwl_note error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def obs_append_section(arguments: dict) -> list[types.TextContent]:
    """문서에 섹션 추가 도구"""
    rel_path = ensure_nfc_normalized(arguments.get("rel_path", ""))
    heading = ensure_nfc_normalized(arguments.get("heading", ""))
    content = ensure_nfc_normalized(arguments.get("content", ""))
    
    log_tool_call("obs.append_section", rel_path=rel_path, heading=heading)
    
    vault_path = os.getenv('OBS_VAULT_PATH')
    if not vault_path:
        return [types.TextContent(type="text", text="Error: OBS_VAULT_PATH not configured")]
    
    try:
        # heading이 제공되면 마크다운 섹션으로 포맷팅
        if heading:
            section_content = f"\n## {heading}\n\n{content}"
        else:
            section_content = content
            
        result = obs_append_section(vault_path, rel_path, section_content)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"obs.append_section error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def obs_move(arguments: dict) -> list[types.TextContent]:
    """파일 이동 도구"""
    src_rel_path = ensure_nfc_normalized(arguments.get("src_rel_path", ""))
    dst_rel_path = ensure_nfc_normalized(arguments.get("dst_rel_path", ""))
    
    log_tool_call("obs.move", src_rel_path=src_rel_path, dst_rel_path=dst_rel_path)
    
    vault_path = os.getenv('OBS_VAULT_PATH')
    if not vault_path:
        return [types.TextContent(type="text", text="Error: OBS_VAULT_PATH not configured")]
    
    try:
        result = obs_move_file(vault_path, src_rel_path, dst_rel_path)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"obs.move error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def obs_lint_markdown(arguments: dict) -> list[types.TextContent]:
    """문서 품질 검사 도구"""
    rel_path = ensure_nfc_normalized(arguments.get("rel_path", ""))
    
    log_tool_call("obs.lint_markdown", rel_path=rel_path)
    
    vault_path = os.getenv('OBS_VAULT_PATH')
    if not vault_path:
        return [types.TextContent(type="text", text="Error: OBS_VAULT_PATH not configured")]
    
    try:
        result = obs_lint_markdown(vault_path, rel_path)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"obs.lint_markdown error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

# ===== GITHUB TOOLS =====

@server.call_tool()
async def gh_create_branch(arguments: dict) -> list[types.TextContent]:
    """브랜치 생성 도구"""
    branch_name = ensure_nfc_normalized(arguments.get("branch_name", ""))
    from_branch = ensure_nfc_normalized(arguments.get("from_branch", "main"))
    use_docs = arguments.get("use_docs", False)  # 문서 전용 레포 사용
    
    log_tool_call("gh.create_branch", branch_name=branch_name, from_branch=from_branch)
    
    try:
        result = gh_create_branch(branch_name, from_branch)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"gh.create_branch error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def gh_upsert_file(arguments: dict) -> list[types.TextContent]:
    """파일 생성/업데이트 도구"""
    branch = ensure_nfc_normalized(arguments.get("branch", ""))
    path = ensure_nfc_normalized(arguments.get("path", ""))
    content = ensure_nfc_normalized(arguments.get("content", ""))
    commit_message = ensure_nfc_normalized(arguments.get("commit_message", ""))
    use_docs = arguments.get("use_docs", False)
    
    log_tool_call("gh.upsert_file", branch=branch, path=path, commit_message=commit_message)
    
    try:
        author = os.getenv('IWL_DEFAULT_AUTHOR', 'IWL-Bot')
        result = gh_upsert_file(branch, path, content, commit_message, author)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"gh.upsert_file error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def gh_create_pr(arguments: dict) -> list[types.TextContent]:
    """PR 생성 도구"""
    branch = ensure_nfc_normalized(arguments.get("branch", ""))
    title = ensure_nfc_normalized(arguments.get("title", ""))
    body = ensure_nfc_normalized(arguments.get("body", ""))
    base = ensure_nfc_normalized(arguments.get("base", "main"))
    draft = arguments.get("draft", False)
    use_docs = arguments.get("use_docs", False)
    
    log_tool_call("gh.create_pr", branch=branch, title=title, base=base, draft=draft)
    
    try:
        result = gh_create_pr(branch, title, body, base, draft)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"gh.create_pr error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def gh_get_pr(arguments: dict) -> list[types.TextContent]:
    """PR 조회 도구"""
    number = arguments.get("number", 0)
    use_docs = arguments.get("use_docs", False)
    
    log_tool_call("gh.get_pr", number=number)
    
    try:
        result = gh_get_pr(number)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"gh.get_pr error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def gh_list_pr(arguments: dict) -> list[types.TextContent]:
    """PR 목록 조회 도구"""
    state = arguments.get("state", "open")
    head = arguments.get("head")
    base = arguments.get("base")
    use_docs = arguments.get("use_docs", False)
    
    log_tool_call("gh.list_pr", state=state, head=head, base=base)
    
    try:
        result = gh_list_pr(state, head, base)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"gh.list_pr error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def gh_add_labels(arguments: dict) -> list[types.TextContent]:
    """PR 라벨 추가 도구"""
    number = arguments.get("number", 0)
    labels = arguments.get("labels", [])
    use_docs = arguments.get("use_docs", False)
    
    log_tool_call("gh.add_labels", number=number, labels=labels)
    
    try:
        result = gh_add_labels(number, labels)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"gh.add_labels error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def gh_remove_label(arguments: dict) -> list[types.TextContent]:
    """PR 라벨 제거 도구"""
    number = arguments.get("number", 0)
    label = ensure_nfc_normalized(arguments.get("label", ""))
    use_docs = arguments.get("use_docs", False)
    
    log_tool_call("gh.remove_label", number=number, label=label)
    
    try:
        result = gh_remove_label(number, label)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"gh.remove_label error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

@server.call_tool()
async def gh_comment_pr(arguments: dict) -> list[types.TextContent]:
    """PR 코멘트 도구"""
    number = arguments.get("number", 0)
    body = ensure_nfc_normalized(arguments.get("body", ""))
    use_docs = arguments.get("use_docs", False)
    
    log_tool_call("gh.comment_pr", number=number, body_length=len(body))
    
    try:
        result = gh_comment_pr(number, body)
        return [types.TextContent(type="text", text=str(result))]
    except Exception as e:
        logger.error(f"gh.comment_pr error: {e}")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

# Health check endpoint
@server.list_resources()
async def handle_list_resources() -> list[types.Resource]:
    """Health check resource"""
    return [
        types.Resource(
            uri="iwl://health",
            name="Health Check",
            description="Server health status",
            mimeType="application/json",
        )
    ]

@server.read_resource()
async def handle_read_resource(uri: str) -> str:
    """Health check implementation"""
    if uri == "iwl://health":
        return """
        {
            "status": "OK",
            "server": "iwl-mcp-server",
            "version": "1.0.0",
            "timestamp": "%s",
            "tools_registered": %d,
            "vault_configured": %s,
            "github_configured": %s
        }
        """ % (
            datetime.now().isoformat(),
            14,  # Total tools registered
            "true" if os.getenv('OBS_VAULT_PATH') else "false",
            "true" if os.getenv('GITHUB_TOKEN') else "false"
        )
    else:
        raise ValueError(f"Unknown resource: {uri}")

async def main():
    """MCP 서버 실행"""
    logger.info("🚀 Starting IWL MCP Server...")
    logger.info(f"📁 Vault: {os.getenv('OBS_VAULT_PATH', 'Not configured')}")
    logger.info(f"🐙 GitHub: {os.getenv('GITHUB_OWNER', 'Not configured')}/{os.getenv('GITHUB_REPO', 'Not configured')}")
    logger.info("✅ All 14 MCP tools registered")
    
    # Use stdio transport for Claude Desktop integration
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