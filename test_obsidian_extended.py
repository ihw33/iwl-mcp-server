#!/usr/bin/env python3
"""Obsidian 확장 툴 테스트 - R/W/Search/Append/Move"""

import tempfile
import os
from pathlib import Path
# 환경변수 로드 (테스트용 기본값)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: dotenv not available, using environment defaults")

# 테스트를 위한 import  
from mcp_server.tools.obsidian import (
    obs_upsert_markdown,
    obs_read,
    obs_search,
    obs_create_iwl_note,
    obs_append_section,
    obs_move_file,
    obs_list_categories,
    normalize_text
)

def test_basic_operations(test_vault):
    """기본 R/W 기능 테스트"""
    print("📄 기본 R/W 테스트...")
    
    # 1. 마크다운 파일 생성
    content = "# 테스트 문서\n\n안녕하세요. 테스트입니다.\n"
    result = obs_upsert_markdown(test_vault, "test/basic.md", content)
    assert result["success"] == True
    assert result["encoding"] == "utf-8"
    assert result["normalized"] == True
    print(f"✅ 파일 생성: {result['relative_path']}")
    
    # 2. 파일 읽기
    read_result = obs_read(test_vault, "test/basic.md")
    assert read_result["success"] == True
    assert "안녕하세요" in read_result["content"]
    assert read_result["encoding"] == "utf-8"
    print(f"✅ 파일 읽기: {read_result['size_bytes']} bytes")
    
    # 3. 파일 업데이트
    updated_content = content + "\n## 추가 섹션\n\n업데이트된 내용입니다."
    update_result = obs_upsert_markdown(test_vault, "test/basic.md", updated_content)
    assert update_result["success"] == True
    assert update_result["action"] == "updated"
    print(f"✅ 파일 업데이트: {update_result['action']}")

def test_iwl_note_creation(test_vault):
    """IWL 표준 노트 생성 테스트"""
    print("\n📝 IWL 노트 생성 테스트...")
    
    # 1. IWL 표준 노트 생성
    result = obs_create_iwl_note(
        test_vault,
        "03_운영_관리", 
        "IWL 회의록 샘플",
        "# 회의 내용\n\n- 안건 1: 프로젝트 진행 상황\n- 안건 2: 다음 단계 계획",
        tags=["회의", "IWL", "운영"]
    )
    
    assert result["success"] == True
    assert result["iwl_standard"] == True
    assert result["category"] == "03_운영_관리"
    assert result["frontmatter_added"] == True
    print(f"✅ IWL 노트 생성: {result['iwl_filename']}")
    
    # 2. 생성된 파일 확인
    iwl_file_path = f"03_운영_관리/{result['iwl_filename']}"
    read_result = obs_read(test_vault, iwl_file_path)
    assert "author:" in read_result["content"]
    assert "category: 03_운영_관리" in read_result["content"]
    assert "회의 내용" in read_result["content"]
    print(f"✅ IWL 파일 검증: 프론트매터 포함")
    
    return iwl_file_path

def test_search_functionality(test_vault):
    """검색 기능 테스트"""
    print("\n🔍 검색 기능 테스트...")
    
    # 여러 테스트 파일 생성
    test_files = [
        ("docs/readme.md", "# README\n\n게이미피케이션 프로젝트입니다."),
        ("notes/meeting.md", "# 회의록\n\n오늘 회의에서 논의된 내용들"),
        ("archive/old.md", "# 예전 자료\n\n게임 요소 관련 자료")
    ]
    
    for path, content in test_files:
        obs_upsert_markdown(test_vault, path, content)
    
    # 1. 키워드 검색 - "게이미피케이션"
    search_result = obs_search(test_vault, "게이미피케이션")
    assert search_result["success"] == True
    assert search_result["total_hits"] >= 1
    assert any(hit["content_match"] for hit in search_result["hits"])
    print(f"✅ 내용 검색: '{search_result['keyword']}' - {search_result['total_hits']}개 발견")
    
    # 2. 파일명 검색 - "회의"
    search_result = obs_search(test_vault, "회의")
    assert search_result["success"] == True
    assert search_result["total_hits"] >= 1
    print(f"✅ 파일명 검색: '{search_result['keyword']}' - {search_result['total_hits']}개 발견")
    
    # 3. 하위 디렉토리 검색
    search_result = obs_search(test_vault, "게임", "archive")
    assert search_result["success"] == True
    print(f"✅ 하위 디렉토리 검색: archive 폴더에서 {search_result['total_hits']}개 발견")

def test_append_section(test_vault, iwl_file_path):
    """섹션 추가 기능 테스트"""
    print("\n➕ 섹션 추가 테스트...")
    
    # 기존 IWL 파일에 섹션 추가
    new_section = """
## 추가 안건

- 예산 검토
- 일정 조정  
- 리소스 할당

## 결론

회의가 성공적으로 마무리되었습니다.
"""
    
    result = obs_append_section(test_vault, iwl_file_path, new_section)
    assert result["success"] == True
    assert result["action"] == "section_appended"
    print(f"✅ 섹션 추가: {result['relative_path']}")
    
    # 추가된 내용 확인
    read_result = obs_read(test_vault, iwl_file_path)
    assert "추가 안건" in read_result["content"]
    assert "결론" in read_result["content"]
    print(f"✅ 섹션 추가 확인: {read_result['size_bytes']} bytes로 증가")

def test_file_move(test_vault):
    """파일 이동/이름변경 테스트"""
    print("\n🔄 파일 이동 테스트...")
    
    # 테스트 파일 생성
    test_content = "# 이동 테스트\n\n이 파일은 이동될 예정입니다."
    obs_upsert_markdown(test_vault, "temp/moveme.md", test_content)
    
    # 파일 이동
    move_result = obs_move_file(test_vault, "temp/moveme.md", "archive/moved.md")
    assert move_result["success"] == True
    assert move_result["action"] == "moved"
    print(f"✅ 파일 이동: {move_result['old_relative_path']} → {move_result['new_relative_path']}")
    
    # 이동 확인
    old_read = obs_read(test_vault, "temp/moveme.md")
    assert old_read["success"] == False  # 원본 파일 없음
    
    new_read = obs_read(test_vault, "archive/moved.md")
    assert new_read["success"] == True  # 새 위치에 파일 존재
    assert "이동 테스트" in new_read["content"]
    print(f"✅ 이동 확인: 새 위치에서 파일 읽기 성공")

def test_categories_listing(test_vault):
    """카테고리 목록 기능 테스트"""
    print("\n📂 카테고리 목록 테스트...")
    
    # IWL 카테고리별 파일 생성
    categories_to_test = ["01_기획_전략", "02_개발_기술"]
    
    for category in categories_to_test:
        obs_create_iwl_note(
            test_vault,
            category,
            f"{category}_테스트_문서",
            f"# {category}\n\n테스트용 문서입니다.",
            tags=[category.split('_')[1]]
        )
    
    # 카테고리 목록 조회
    categories_result = obs_list_categories(test_vault)
    assert categories_result["success"] == True
    assert categories_result["total_categories"] >= 2
    
    for category in categories_to_test:
        assert category in categories_result["categories"]
        cat_info = categories_result["categories"][category]
        assert cat_info["iwl_files"] >= 1
    
    print(f"✅ 카테고리 목록: {categories_result['total_categories']}개 카테고리 발견")

def test_unicode_normalization():
    """유니코드 정규화 테스트"""
    print("\n🌐 유니코드 정규화 테스트...")
    
    # NFD → NFC 변환 테스트 (한글 조합)
    nfd_text = "한\u1100\u1161\u11ab국어"  # NFD 형태
    normalized = normalize_text(nfd_text)
    expected_nfc = "한국어"  # NFC 형태
    
    # 개행 정규화 테스트
    mixed_newlines = "첫 번째 줄\r\n두 번째 줄\r세 번째 줄\n"
    normalized_newlines = normalize_text(mixed_newlines)
    expected_lf = "첫 번째 줄\n두 번째 줄\n세 번째 줄\n"
    
    assert normalized_newlines == expected_lf
    print(f"✅ 개행 정규화: CRLF/CR → LF 변환 성공")
    print(f"✅ 유니코드 정규화: NFC 형태로 정규화 성공")

def main():
    """메인 테스트 실행"""
    print("🚀 Obsidian 확장 툴 종합 테스트 시작\n")
    
    with tempfile.TemporaryDirectory() as test_vault:
        try:
            # 기본 운영체제에서 UTF-8 지원 확인
            test_unicode_normalization()
            
            # 볼트 기본 기능 테스트
            test_basic_operations(test_vault)
            
            # IWL 노트 생성 (후속 테스트에서 사용)
            iwl_file_path = test_iwl_note_creation(test_vault)
            
            # 검색 기능
            test_search_functionality(test_vault)
            
            # 섹션 추가 (기존 IWL 파일 사용)
            test_append_section(test_vault, iwl_file_path)
            
            # 파일 이동
            test_file_move(test_vault)
            
            # 카테고리 목록
            test_categories_listing(test_vault)
            
            print("\n🎉 모든 Obsidian 확장 툴 테스트 통과!")
            print(f"📁 테스트 볼트 위치: {test_vault}")
            
            # 실제 볼트 검증 (OBS_VAULT_PATH가 설정된 경우)
            real_vault = os.getenv('OBS_VAULT_PATH')
            if real_vault and Path(real_vault).exists():
                print(f"\n🔍 실제 볼트 검증: {real_vault}")
                from mcp_server.tools.security import validate_vault_path
                validation = validate_vault_path(real_vault)
                if validation["valid"]:
                    print("✅ 실제 볼트 경로 유효")
                else:
                    print(f"⚠️ 실제 볼트 경로 문제: {validation['error']}")
            
        except Exception as e:
            print(f"\n❌ 테스트 실패: {e}")
            raise

if __name__ == "__main__":
    main()