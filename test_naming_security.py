#!/usr/bin/env python3
"""naming.py와 security.py 테스트"""

import tempfile
import os
from pathlib import Path

# 테스트를 위한 import
from mcp_server.tools.naming import standardize_filename, parse_iwl_filename, CATEGORIES
from mcp_server.tools.security import safe_join, validate_vault_path, sanitize_path_component

def test_naming():
    """파일명 표준화 테스트"""
    print("🧪 Naming 테스트 시작...")
    
    # 1. 정상 케이스
    result = standardize_filename("01_기획_전략", "IWL 회의록 샘플", "2025-01-15")
    expected = "01_기획_전략_2025-01-15_IWL_회의록_샘플.md"
    assert result == expected, f"Expected: {expected}, Got: {result}"
    print(f"✅ 정상 케이스: {result}")
    
    # 2. 날짜 자동 생성 (오늘 날짜)
    result = standardize_filename("02_개발_기술", "API 설계서")
    print(f"✅ 자동 날짜: {result}")
    
    # 3. 특수문자 제거
    result = standardize_filename("03_운영_관리", "회의록/메모?<파일>*", "2025-01-15")
    expected = "03_운영_관리_2025-01-15_회의록메모파일.md"
    assert result == expected, f"Expected: {expected}, Got: {result}"
    print(f"✅ 특수문자 제거: {result}")
    
    # 4. 유효하지 않은 카테고리
    try:
        standardize_filename("99_잘못된_카테고리", "테스트")
        assert False, "예외가 발생해야 함"
    except ValueError as e:
        print(f"✅ 유효하지 않은 카테고리 차단: {e}")
    
    # 5. 파일명 파싱 테스트
    parsed = parse_iwl_filename("01_기획_전략_2025-01-15_IWL_회의록_샘플.md")
    assert parsed["valid"] == True
    assert parsed["category"] == "01_기획_전략"
    assert parsed["date"] == "2025-01-15"
    assert parsed["title"] == "IWL 회의록 샘플"
    print(f"✅ 파일명 파싱: {parsed}")

def test_security():
    """보안 가드 테스트"""
    print("\n🔒 Security 테스트 시작...")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        # 1. 정상 경로
        safe_path = safe_join(temp_dir, "test/file.md")
        expected_path = Path(temp_dir) / "test" / "file.md"
        assert safe_path == expected_path.resolve()
        print(f"✅ 정상 경로: {safe_path}")
        
        # 2. 디렉터리 트래버설 차단 (../)
        try:
            safe_join(temp_dir, "../outside.md")
            assert False, "디렉터리 트래버설이 차단되어야 함"
        except PermissionError as e:
            print(f"✅ 디렉터리 트래버설 차단: {e}")
        
        # 3. 절대 경로 차단
        try:
            safe_join(temp_dir, "/etc/passwd")
            assert False, "절대 경로가 차단되어야 함"
        except PermissionError as e:
            print(f"✅ 절대 경로 차단: {e}")
        
        # 4. 볼트 경로 검증
        validation = validate_vault_path(temp_dir)
        assert validation["valid"] == True
        print(f"✅ 볼트 경로 검증: {validation}")
        
        # 5. 존재하지 않는 경로 검증
        validation = validate_vault_path("/nonexistent/path")
        assert validation["valid"] == False
        assert "존재하지 않음" in validation["error"]
        print(f"✅ 존재하지 않는 경로 차단: {validation['error']}")

def test_edge_cases():
    """경계 조건 테스트"""
    print("\n🎯 경계 조건 테스트...")
    
    # 1. 빈 제목
    result = standardize_filename("01_기획_전략", "")
    print(f"✅ 빈 제목: {result}")
    
    # 2. 공백만 있는 제목  
    result = standardize_filename("01_기획_전략", "   ")
    print(f"✅ 공백 제목: {result}")
    
    # 3. 경로 구성요소 정제
    safe_name = sanitize_path_component("파일명../테스트?.txt")
    expected = "파일명테스트.txt"
    assert safe_name == expected
    print(f"✅ 경로 구성요소 정제: '{safe_name}'")

if __name__ == "__main__":
    print("🚀 IWL Naming & Security 테스트 시작\n")
    
    try:
        test_naming()
        test_security()
        test_edge_cases()
        
        print("\n🎉 모든 테스트 통과!")
        
    except Exception as e:
        print(f"\n❌ 테스트 실패: {e}")
        raise