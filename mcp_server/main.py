"""IWL MCP Server Main Entry Point"""

import os
import asyncio

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not available, using system environment")

# 현재는 도구 함수들을 직접 import하여 사용 가능하도록 구성
from .tools.obsidian import (
    obs_upsert_markdown,
    obs_read,
    obs_search,
    obs_create_iwl_note,
    obs_append_section,
    obs_move_file,
    obs_list_categories,
    obs_lint_markdown  # 새로 추가된 검증 도구
)
from .tools.github import (
    gh_add_labels,    # 새로 추가된 라벨 도구
    gh_remove_label,
    gh_comment_pr     # 새로 추가된 코멘트 도구
)
from .tools.naming import standardize_filename, parse_iwl_filename
from .tools.security import safe_join, validate_vault_path

# MCP 도구들을 위한 래퍼 함수들
def lint_markdown(rel_path: str):
    """문서 검증 도구 - MCP 래퍼"""
    vault_path = os.getenv('OBS_VAULT_PATH')
    if not vault_path:
        return {"success": False, "error": "OBS_VAULT_PATH가 설정되지 않음"}
    return obs_lint_markdown(vault_path, rel_path)

def add_pr_labels(pr_number: int, labels: list):
    """PR 라벨 추가 도구 - MCP 래퍼"""
    return gh_add_labels(pr_number, labels)

def comment_pr(pr_number: int, body: str):
    """PR 코멘트 도구 - MCP 래퍼"""
    return gh_comment_pr(pr_number, body)

def search_documents(keyword: str, subdir: str = ""):
    """문서 검색 도구 - MCP 래퍼"""
    vault_path = os.getenv('OBS_VAULT_PATH')
    if not vault_path:
        return {"success": False, "error": "OBS_VAULT_PATH가 설정되지 않음"}
    return obs_search(vault_path, keyword, subdir)

def read_document(rel_path: str):
    """문서 읽기 도구 - MCP 래퍼"""
    vault_path = os.getenv('OBS_VAULT_PATH')
    if not vault_path:
        return {"success": False, "error": "OBS_VAULT_PATH가 설정되지 않음"}
    return obs_read(vault_path, rel_path)

# 등록된 MCP 도구들 (추후 MCP SDK와 연동 시 사용)
MCP_TOOLS = {
    # 기존 Obsidian 도구들
    "obs.read": read_document,
    "obs.search": search_documents,
    "obs.lint_markdown": lint_markdown,  # 새로 추가
    
    # 새로 추가된 GitHub 도구들
    "gh.add_labels": add_pr_labels,
    "gh.comment_pr": comment_pr,
    
    # 기타 유틸리티
    "utils.parse_iwl_filename": parse_iwl_filename,
    "utils.standardize_filename": standardize_filename,
}

def main():
    """MCP 서버 메인 엔트리포인트"""
    print("🚀 IWL MCP Server Starting...")
    print(f"📁 Vault Path: {os.getenv('OBS_VAULT_PATH', 'Not Set')}")
    print(f"🐙 GitHub: {os.getenv('GITHUB_OWNER', 'Not Set')}/{os.getenv('GITHUB_REPO', 'Not Set')}")
    
    # 등록된 도구 목록 출력
    print(f"\n🔧 등록된 MCP 도구들 ({len(MCP_TOOLS)}개):")
    for tool_name in sorted(MCP_TOOLS.keys()):
        print(f"  - {tool_name}")
    
    print("\n✨ 새로 추가된 검증 지원 도구:")
    print("  - obs.lint_markdown: 문서 품질 검사")
    print("  - gh.add_labels: PR 라벨 추가")  
    print("  - gh.comment_pr: PR 코멘트 작성")
    
    print("\n⚠️  MCP SDK integration pending...")
    print("💡 실제 MCP 서버는 다음 단계에서 구현됩니다.")
    
    return MCP_TOOLS

if __name__ == "__main__":
    main()