#!/usr/bin/env python3
"""검색 기능 디버깅"""

import tempfile
from pathlib import Path
from mcp_server.tools.obsidian import obs_upsert_markdown, obs_search

def debug_search():
    with tempfile.TemporaryDirectory() as test_vault:
        print(f"테스트 볼트: {test_vault}")
        
        # 1. 파일 생성
        content = "# README\n\n게이미피케이션 프로젝트입니다."
        result = obs_upsert_markdown(test_vault, "docs/readme.md", content)
        print(f"파일 생성: {result}")
        
        # 2. 파일 시스템 확인
        vault_path = Path(test_vault)
        print(f"볼트 내 모든 파일:")
        for p in vault_path.rglob("*"):
            print(f"  {p.relative_to(vault_path)} ({'파일' if p.is_file() else '디렉토리'})")
        
        # 3. .md 파일만 확인  
        print(f"볼트 내 .md 파일:")
        for p in vault_path.rglob("*.md"):
            print(f"  {p.relative_to(vault_path)}")
            if p.is_file():
                text = p.read_text()
                print(f"    내용: {repr(text)}")
        
        # 4. 검색 실행
        search_result = obs_search(test_vault, "게이미피케이션")
        print(f"검색 결과: {search_result}")
        
        # 5. 직접 검색 로직 테스트
        print("\n직접 검색 테스트:")
        base_path = Path(test_vault)
        keyword = "게이미피케이션"
        keyword_lower = keyword.lower()
        
        for file_path in base_path.rglob("*.md"):
            print(f"  검사 중: {file_path}")
            
            # 파일명 매치
            filename_match = keyword_lower in file_path.name.lower()
            print(f"    파일명 매치: {filename_match} ({file_path.name})")
            
            # 내용 매치
            try:
                content_text = file_path.read_text(encoding="utf-8")
                content_match = keyword_lower in content_text.lower()
                print(f"    내용 매치: {content_match}")
                print(f"    내용: {repr(content_text)}")
            except Exception as e:
                print(f"    내용 읽기 실패: {e}")

if __name__ == "__main__":
    debug_search()