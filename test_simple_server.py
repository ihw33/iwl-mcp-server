#!/usr/bin/env python3
"""Simple MCP Server Test (without MCP SDK)"""

import os
import sys
from pathlib import Path

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test if all our tool modules can be imported"""
    print("🧪 IWL MCP Server 모듈 임포트 테스트...")
    
    try:
        # Test environment loading
        print("\n📋 환경변수 확인:")
        env_vars = {
            'OBS_VAULT_PATH': os.getenv('OBS_VAULT_PATH', 'Not Set'),
            'GITHUB_OWNER': os.getenv('GITHUB_OWNER', 'Not Set'), 
            'GITHUB_REPO': os.getenv('GITHUB_REPO', 'Not Set'),
            'GITHUB_TOKEN': '***' if os.getenv('GITHUB_TOKEN') else 'Not Set',
            'IWL_DEFAULT_AUTHOR': os.getenv('IWL_DEFAULT_AUTHOR', 'IWL')
        }
        
        for key, value in env_vars.items():
            status = "✅" if value != "Not Set" else "❌"
            print(f"  {status} {key}: {value}")
        
        # Test tool imports
        print("\n🔧 도구 모듈 임포트 테스트:")
        
        from mcp_server.tools.obsidian import (
            obs_search, obs_read, obs_upsert_markdown, 
            obs_create_iwl_note, obs_append_section, 
            obs_move_file, obs_lint_markdown
        )
        print("✅ Obsidian 도구들 임포트 성공 (7개)")
        
        from mcp_server.tools.github import (
            gh_create_branch, gh_upsert_file, gh_create_pr,
            gh_get_pr, gh_list_pr, gh_add_labels,
            gh_remove_label, gh_comment_pr
        )
        print("✅ GitHub 도구들 임포트 성공 (8개)")
        
        from mcp_server.tools.naming import standardize_filename, parse_iwl_filename
        print("✅ 네이밍 도구들 임포트 성공 (2개)")
        
        from mcp_server.tools.security import safe_join, validate_vault_path
        print("✅ 보안 도구들 임포트 성공 (2개)")
        
        print(f"\n📊 총 임포트된 도구: 19개")
        
        # Test utility functions  
        print("\n🔤 유틸리티 함수 테스트:")
        
        # Test filename standardization
        filename = standardize_filename("01_기획_전략", "테스트 문서", "2025-08-09")
        print(f"  파일명 생성: {filename}")
        
        # Test filename parsing
        parsed = parse_iwl_filename(filename)
        print(f"  파일명 파싱: {parsed}")
        
        # Test with temp vault if configured
        vault_path = os.getenv('OBS_VAULT_PATH')
        if vault_path and Path(vault_path).exists():
            print(f"\n📁 볼트 테스트 (실제 경로: {vault_path}):")
            try:
                # Test search (should work even if empty)
                result = obs_search(vault_path, "test")
                print(f"  검색 테스트: {result.get('success', False)} (결과: {result.get('total_hits', 0)}개)")
            except Exception as e:
                print(f"  검색 테스트 실패: {e}")
        else:
            print("\n📁 볼트 경로가 설정되지 않아 실제 테스트 스킵")
        
        # Test GitHub functions (without actual API calls)
        github_configured = os.getenv('GITHUB_TOKEN') and os.getenv('GITHUB_OWNER') and os.getenv('GITHUB_REPO')
        
        if github_configured:
            print(f"\n🐙 GitHub 설정 확인됨:")
            print(f"  Owner/Repo: {os.getenv('GITHUB_OWNER')}/{os.getenv('GITHUB_REPO')}")
            print("  실제 API 호출 테스트는 스킵 (토큰 보호)")
        else:
            print(f"\n🐙 GitHub 설정 미완료 - API 테스트 스킵")
        
        print("\n🎉 모든 모듈 임포트 및 기본 테스트 완료!")
        
        # Guide
        print("\n📋 MCP 서버 실행 가이드:")
        print("1. 환경변수 설정:")
        if not vault_path:
            print("   export OBS_VAULT_PATH='/path/to/your/obsidian/vault'")
        if not github_configured:
            print("   export GITHUB_TOKEN='ghp_your_token_here'")
            print("   export GITHUB_OWNER='your-username'")
            print("   export GITHUB_REPO='iwl-studio'")
        
        print("\n2. MCP SDK 설치 (실제 서버 실행 시 필요):")
        print("   pip install mcp")
        
        print("\n3. 서버 실행:")
        print("   python -m mcp_server.main")
        print("   또는")  
        print("   iwl-mcp-server")
        
        return True
        
    except ImportError as e:
        print(f"❌ 모듈 임포트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)