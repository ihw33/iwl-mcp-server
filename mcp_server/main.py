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
    gh_comment_pr,    # 새로 추가된 코멘트 도구
    gh_create_branch, # 브랜치 생성
    gh_upsert_file,   # 파일 생성/업데이트
    gh_create_pr,     # PR 생성
    gh_get_pr,        # PR 조회
    gh_list_pr        # PR 목록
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

# GitHub 관리 도구 래퍼들
def create_branch(branch_name: str, from_branch: str = "main"):
    """브랜치 생성 도구 - MCP 래퍼"""
    return gh_create_branch(branch_name, from_branch)

def upsert_file(branch: str, path: str, content: str, commit_message: str, author: str = None):
    """파일 업서트 도구 - MCP 래퍼"""
    return gh_upsert_file(branch, path, content, commit_message, author)

def create_pr(branch: str, title: str, body: str, base: str = "main", draft: bool = False):
    """PR 생성 도구 - MCP 래퍼"""
    return gh_create_pr(branch, title, body, base, draft)

def get_pr(pr_number: int):
    """PR 조회 도구 - MCP 래퍼"""
    return gh_get_pr(pr_number)

def list_pr(state: str = "open", head: str = None, base: str = None):
    """PR 목록 도구 - MCP 래퍼"""
    return gh_list_pr(state, head, base)

# 등록된 MCP 도구들 (추후 MCP SDK와 연동 시 사용)
MCP_TOOLS = {
    # Obsidian 도구들
    "obs.read": read_document,
    "obs.search": search_documents,
    "obs.lint_markdown": lint_markdown,
    
    # GitHub 관리 도구들 (새로 추가)
    "gh.create_branch": create_branch,
    "gh.upsert_file": upsert_file,
    "gh.create_pr": create_pr,
    "gh.get_pr": get_pr,
    "gh.list_pr": list_pr,
    
    # GitHub 보조 도구들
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
    
    print("\n✨ GitHub 완전 관리 도구:")
    print("  - gh.create_branch: 브랜치 생성")
    print("  - gh.upsert_file: 파일 생성/업데이트")
    print("  - gh.create_pr: PR 생성")
    print("  - gh.get_pr: PR 정보 조회")
    print("  - gh.list_pr: PR 목록")
    
    print("\n🔧 검증 지원 도구:")
    print("  - obs.lint_markdown: 문서 품질 검사")
    print("  - gh.add_labels: PR 라벨 추가")  
    print("  - gh.comment_pr: PR 코멘트 작성")
    
    print("\n⚠️  MCP SDK integration pending...")
    print("💡 실제 MCP 서버는 다음 단계에서 구현됩니다.")
    
    return MCP_TOOLS

if __name__ == "__main__":
    main()