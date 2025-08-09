#!/usr/bin/env python3
"""
iwl-studio 레포지토리 PR 문서 검증 스크립트

검사 대상: PR에서 변경된 *.md 파일 (plans, memos, reviews, logs, docs 폴더)
실패 조건:
  * '출처' 또는 '근거' 섹션/링크가 전혀 없음
  * '결정사항' 섹션 누락(리뷰/계획 문서에 해당)
  * 본문에 'TBD' 또는 '???' 또는 '<!-- todo -->' 남아있음
"""

import os
import sys
import re
import subprocess
from pathlib import Path
from typing import List, Dict, Tuple

# 검증 대상 폴더
TARGET_FOLDERS = ["plans", "memos", "reviews", "logs", "docs"]

# 금칙어 패턴
FORBIDDEN_PATTERNS = [
    r'\bTBD\b',           # TBD (단어 경계)
    r'\?\?\?',            # ???
    r'<!--\s*todo\s*-->', # <!-- todo -->
    r'<!--\s*TODO\s*-->', # <!-- TODO -->
]

# 출처/근거 패턴
SOURCE_PATTERNS = [
    r'##?\s*출처',         # ## 출처 또는 # 출처
    r'##?\s*근거',         # ## 근거 또는 # 근거  
    r'##?\s*참고',         # ## 참고 또는 # 참고
    r'##?\s*reference',    # ## reference (영문)
    r'##?\s*source',       # ## source (영문)
    r'\[.*\]\(.*\)',      # 마크다운 링크 [text](url)
    r'https?://\S+',       # HTTP/HTTPS URL
]

# 결정사항 패턴 (리뷰/계획 문서용)
DECISION_PATTERNS = [
    r'##?\s*결정사항',     # ## 결정사항
    r'##?\s*결론',         # ## 결론
    r'##?\s*decision',     # ## decision (영문)
    r'##?\s*conclusion',   # ## conclusion (영문)
]


def get_changed_md_files() -> List[str]:
    """PR에서 변경된 .md 파일 목록을 가져옴"""
    try:
        # GitHub Actions에서 PR 정보 가져오기
        if os.getenv('GITHUB_EVENT_NAME') == 'pull_request':
            # GitHub Actions 환경에서는 git diff 사용
            cmd = ["git", "diff", "--name-only", "origin/main...HEAD"]
        else:
            # 로컬 테스트 환경에서는 staged 파일 사용
            cmd = ["git", "diff", "--cached", "--name-only"]
            
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        files = result.stdout.strip().split('\n')
        
        # .md 파일만 필터링하고 대상 폴더에 있는 것만 선택
        md_files = []
        for file in files:
            if not file or not file.endswith('.md'):
                continue
                
            # 대상 폴더 확인
            path_parts = Path(file).parts
            if len(path_parts) > 0 and path_parts[0] in TARGET_FOLDERS:
                md_files.append(file)
                
        return md_files
        
    except subprocess.CalledProcessError as e:
        print(f"Git 명령 실행 실패: {e}")
        return []
    except Exception as e:
        print(f"파일 목록 가져오기 실패: {e}")
        return []


def check_forbidden_content(content: str) -> List[str]:
    """금칙어 확인"""
    issues = []
    
    for pattern in FORBIDDEN_PATTERNS:
        matches = re.findall(pattern, content, re.IGNORECASE | re.MULTILINE)
        if matches:
            issues.append(f"금칙어 발견: {pattern} (발견 횟수: {len(matches)})")
            
    return issues


def check_source_references(content: str) -> Tuple[bool, int]:
    """출처/근거 확인"""
    link_count = 0
    
    for pattern in SOURCE_PATTERNS:
        matches = re.findall(pattern, content, re.IGNORECASE | re.MULTILINE)
        link_count += len(matches)
        
    return link_count > 0, link_count


def check_decision_content(content: str, file_path: str) -> bool:
    """결정사항 섹션 확인 (리뷰/계획 문서만)"""
    # 리뷰나 계획 문서인지 확인
    is_review_or_plan = any(folder in file_path.lower() 
                           for folder in ['reviews', 'plans', 'review', 'plan'])
    
    if not is_review_or_plan:
        return True  # 리뷰/계획 문서가 아니면 통과
        
    # 결정사항 패턴 확인
    for pattern in DECISION_PATTERNS:
        if re.search(pattern, content, re.IGNORECASE | re.MULTILINE):
            return True
            
    return False


def verify_document(file_path: str) -> Dict:
    """단일 문서 검증"""
    try:
        if not os.path.exists(file_path):
            return {
                "file": file_path,
                "success": False,
                "error": "파일이 존재하지 않음"
            }
            
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        issues = []
        
        # 1. 금칙어 확인
        forbidden_issues = check_forbidden_content(content)
        issues.extend(forbidden_issues)
        
        # 2. 출처/근거 확인
        has_source, link_count = check_source_references(content)
        if not has_source:
            issues.append("출처/근거 섹션 또는 참조 링크가 없음")
            
        # 3. 결정사항 확인 (리뷰/계획 문서만)
        has_decision = check_decision_content(content, file_path)
        if not has_decision:
            issues.append("결정사항/결론 섹션이 누락됨 (리뷰/계획 문서)")
            
        return {
            "file": file_path,
            "success": len(issues) == 0,
            "issues": issues,
            "link_count": link_count,
            "has_decision": has_decision,
            "word_count": len(content.split())
        }
        
    except Exception as e:
        return {
            "file": file_path,
            "success": False,
            "error": str(e)
        }


def main():
    """메인 검증 실행"""
    print("🔍 iwl-studio 문서 검증 시작...")
    
    # 변경된 .md 파일 목록
    changed_files = get_changed_md_files()
    
    if not changed_files:
        print("✅ 검증할 .md 파일이 없습니다.")
        return 0
        
    print(f"📄 검증 대상 파일: {len(changed_files)}개")
    for file in changed_files:
        print(f"  - {file}")
    print()
    
    # 각 파일 검증
    results = []
    failed_files = []
    total_links = 0
    decision_count = 0
    
    for file_path in changed_files:
        result = verify_document(file_path)
        results.append(result)
        
        print(f"📝 {file_path}")
        
        if result["success"]:
            print("  ✅ 검증 통과")
            total_links += result.get("link_count", 0)
            if result.get("has_decision", False):
                decision_count += 1
        else:
            print("  ❌ 검증 실패")
            failed_files.append(file_path)
            
            if "error" in result:
                print(f"     오류: {result['error']}")
            else:
                for issue in result.get("issues", []):
                    print(f"     - {issue}")
                    
        print()
    
    # 최종 결과
    print("=" * 50)
    print(f"📊 검증 결과 요약:")
    print(f"  - 전체 파일: {len(changed_files)}개")
    print(f"  - 통과: {len(changed_files) - len(failed_files)}개")
    print(f"  - 실패: {len(failed_files)}개")
    print(f"  - 총 링크/참조: {total_links}개")
    print(f"  - 결정사항 포함: {decision_count}개")
    
    if failed_files:
        print(f"\n❌ 실패한 파일들:")
        for file in failed_files:
            print(f"  - {file}")
        print(f"\n검증 실패로 인해 PR이 blocked됩니다.")
        print(f"위 이슈들을 수정한 후 다시 커밋해주세요.")
        return 1
    else:
        print(f"\n🎉 모든 문서가 검증을 통과했습니다!")
        return 0


if __name__ == "__main__":
    sys.exit(main())