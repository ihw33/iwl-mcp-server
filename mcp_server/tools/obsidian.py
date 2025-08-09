"""Obsidian 볼트 관리 툴 - 확장 버전 (R/W/Search/Append/Move)"""

import os
import re
import unicodedata
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from .security import safe_join, validate_vault_path, sanitize_path_component
from .naming import standardize_filename, parse_iwl_filename, CATEGORIES

def normalize_text(text: str) -> str:
    """유니코드 NFC 정규화 및 개행 정규화
    
    Args:
        text: 정규화할 텍스트
        
    Returns:
        str: NFC 정규화된 텍스트 (LF 개행)
    """
    # 유니코드 NFC 정규화
    normalized = unicodedata.normalize('NFC', text)
    
    # 개행 문자를 LF(\n)로 통일
    normalized = normalized.replace('\r\n', '\n').replace('\r', '\n')
    
    return normalized

def obs_upsert_markdown(vault_root: str, rel_path: str, content: str) -> Dict[str, Any]:
    """마크다운 파일 생성 또는 업데이트 (UTF-8, LF, NFC 정규화)
    
    Args:
        vault_root: 볼트 루트 경로
        rel_path: 상대 경로 (naming.py 규칙 강제하지 않음)
        content: 파일 내용
        
    Returns:
        dict: 생성/수정 결과
    """
    try:
        target_path = safe_join(vault_root, rel_path)
        target_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 파일 존재 여부 확인
        existed_before = target_path.exists()
        
        # 내용 정규화
        normalized_content = normalize_text(content)
        
        # UTF-8로 저장 (BOM 없음)
        target_path.write_text(normalized_content, encoding="utf-8")
        
        return {
            "success": True,
            "path": str(target_path),
            "relative_path": rel_path,
            "size_bytes": target_path.stat().st_size,
            "action": "updated" if existed_before else "created",
            "encoding": "utf-8",
            "normalized": True
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "path": rel_path
        }

def obs_read(vault_root: str, rel_path: str) -> Dict[str, Any]:
    """마크다운 파일 읽기 (UTF-8, NFC 정규화)
    
    Args:
        vault_root: 볼트 루트 경로
        rel_path: 상대 경로
        
    Returns:
        dict: 파일 내용 및 메타데이터
    """
    try:
        target_path = safe_join(vault_root, rel_path)
        
        if not target_path.exists():
            return {
                "success": False,
                "error": f"파일이 존재하지 않음: {rel_path}"
            }
        
        # UTF-8로 읽기
        raw_content = target_path.read_text(encoding="utf-8")
        content = normalize_text(raw_content)
        
        stat = target_path.stat()
        
        result = {
            "success": True,
            "path": str(target_path),
            "relative_path": rel_path,
            "content": content,
            "size_bytes": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "encoding": "utf-8",
            "normalized": True
        }
        
        # IWL 파일인 경우 추가 정보
        if target_path.suffix == '.md':
            iwl_info = parse_iwl_filename(target_path.name)
            if iwl_info.get("valid"):
                result["iwl_info"] = iwl_info
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "path": rel_path
        }

def obs_search(vault_root: str, keyword: str, subdir: str = "", limit: int = 50) -> Dict[str, Any]:
    """볼트 내 파일 검색 (파일명 + 내용)
    
    Args:
        vault_root: 볼트 루트 경로
        keyword: 검색 키워드
        subdir: 검색할 하위 디렉토리
        limit: 결과 제한
        
    Returns:
        dict: 검색 결과
    """
    try:
        base_path = safe_join(vault_root, subdir or ".")
        hits = []
        keyword_lower = keyword.lower()
        
        for file_path in base_path.rglob("*.md"):
            try:
                # 절대경로로 정규화하여 symlink 문제 해결
                vault_path = Path(vault_root).resolve()
                file_path_resolved = file_path.resolve()
                relative_path = str(file_path_resolved.relative_to(vault_path))
                
                # subdir 필터링 (subdir이 지정된 경우)
                if subdir and not relative_path.startswith(subdir):
                    continue
                
                # 파일명 매치
                filename_match = keyword_lower in file_path.name.lower()
                
                # 내용 매치
                content_match = False
                content_snippet = ""
                try:
                    content = file_path.read_text(encoding="utf-8")
                    content_normalized = normalize_text(content)
                    
                    if keyword_lower in content_normalized.lower():
                        content_match = True
                        # 키워드 주변 텍스트 스니펫 생성
                        lines = content_normalized.split('\n')
                        for i, line in enumerate(lines):
                            if keyword_lower in line.lower():
                                start = max(0, i-1)
                                end = min(len(lines), i+2)
                                content_snippet = '\n'.join(lines[start:end])
                                break
                except Exception:
                    pass
                
                if filename_match or content_match:
                    hit_info = {
                        "path": relative_path,
                        "filename": file_path.name,
                        "filename_match": filename_match,
                        "content_match": content_match,
                        "content_snippet": content_snippet,
                        "size_bytes": file_path.stat().st_size,
                        "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                    }
                    
                    # IWL 파일 정보
                    iwl_info = parse_iwl_filename(file_path.name)
                    if iwl_info.get("valid"):
                        hit_info["iwl_info"] = iwl_info
                    
                    hits.append(hit_info)
                    
                    if len(hits) >= limit:
                        break
                        
            except Exception as e:
                print(f"파일 처리 중 오류: {file_path}, {e}")
                continue
        
        # 수정 시간 역순 정렬
        hits.sort(key=lambda x: x["modified"], reverse=True)
        
        return {
            "success": True,
            "keyword": keyword,
            "subdir": subdir,
            "total_hits": len(hits),
            "hits": hits
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "keyword": keyword
        }

def obs_create_iwl_note(
    vault_root: str, 
    category: str, 
    title: str, 
    body: str, 
    tags: List[str] = None,
    author: str = None,
    version: str = None
) -> Dict[str, Any]:
    """IWL 표준 노트 생성 (naming.py 규칙 강제)
    
    Args:
        vault_root: 볼트 루트 경로
        category: IWL 카테고리 (CATEGORIES 화이트리스트 강제)
        title: 노트 제목
        body: 노트 본문
        tags: 태그 목록
        author: 작성자 (환경변수 기본값)
        version: 버전 (환경변수 기본값)
        
    Returns:
        dict: 생성 결과
    """
    try:
        # naming.py 규칙으로 파일명 생성
        filename = standardize_filename(category, title)
        
        # 프론트매터 생성
        frontmatter_lines = [
            "---",
            f"author: {author or os.getenv('IWL_DEFAULT_AUTHOR', 'IWL')}",
            f"version: {version or os.getenv('IWL_DEFAULT_VERSION', 'v1.0.0')}",
            f"created: {datetime.now().isoformat()}",
            f"category: {category}",
        ]
        
        if tags:
            # 태그 정규화
            normalized_tags = [normalize_text(tag) for tag in tags]
            frontmatter_lines.append(f"tags: {normalized_tags}")
        
        frontmatter_lines.extend(["---", ""])
        
        # 전체 내용 구성
        full_content = "\n".join(frontmatter_lines) + normalize_text(body.strip()) + "\n"
        
        # 카테고리 디렉토리에 저장
        rel_path = f"{category}/{filename}"
        
        result = obs_upsert_markdown(vault_root, rel_path, full_content)
        
        if result["success"]:
            result.update({
                "iwl_filename": filename,
                "category": category,
                "title": title,
                "frontmatter_added": True,
                "iwl_standard": True
            })
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "category": category,
            "title": title
        }

def obs_append_section(vault_root: str, rel_path: str, section_content: str) -> Dict[str, Any]:
    """파일에 섹션 추가 (append)
    
    Args:
        vault_root: 볼트 루트 경로
        rel_path: 대상 파일 상대 경로
        section_content: 추가할 내용
        
    Returns:
        dict: 추가 결과
    """
    try:
        target_path = safe_join(vault_root, rel_path)
        
        if not target_path.exists():
            return {
                "success": False,
                "error": f"파일이 존재하지 않음: {rel_path}"
            }
        
        # 기존 내용 읽기
        existing_content = target_path.read_text(encoding="utf-8")
        
        # 내용 정규화 및 결합
        normalized_existing = normalize_text(existing_content)
        normalized_new = normalize_text(section_content)
        
        # 기존 내용 끝에 개행이 없으면 추가
        if normalized_existing and not normalized_existing.endswith('\n'):
            normalized_existing += '\n'
        
        # 새 내용 앞에 개행 추가 (섹션 구분)
        combined_content = normalized_existing + '\n' + normalized_new + '\n'
        
        # 파일 업데이트
        target_path.write_text(combined_content, encoding="utf-8")
        
        return {
            "success": True,
            "path": str(target_path),
            "relative_path": rel_path,
            "action": "section_appended",
            "size_bytes": target_path.stat().st_size,
            "appended_content": section_content,
            "encoding": "utf-8"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "path": rel_path
        }

def obs_move_file(vault_root: str, old_rel_path: str, new_rel_path: str) -> Dict[str, Any]:
    """파일 이동/이름변경 (security.py 안전 가드 적용)
    
    Args:
        vault_root: 볼트 루트 경로
        old_rel_path: 기존 파일 상대 경로
        new_rel_path: 새 파일 상대 경로
        
    Returns:
        dict: 이동 결과
    """
    try:
        old_path = safe_join(vault_root, old_rel_path)
        new_path = safe_join(vault_root, new_rel_path)
        
        if not old_path.exists():
            return {
                "success": False,
                "error": f"원본 파일이 존재하지 않음: {old_rel_path}"
            }
        
        if new_path.exists():
            return {
                "success": False,
                "error": f"대상 파일이 이미 존재함: {new_rel_path}"
            }
        
        # 대상 디렉토리 생성
        new_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 파일 이동
        old_path.rename(new_path)
        
        return {
            "success": True,
            "old_path": str(old_path),
            "new_path": str(new_path),
            "old_relative_path": old_rel_path,
            "new_relative_path": new_rel_path,
            "action": "moved",
            "size_bytes": new_path.stat().st_size
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "old_path": old_rel_path,
            "new_path": new_rel_path
        }

def obs_lint_markdown(vault_root: str, rel_path: str) -> Dict[str, Any]:
    """마크다운 파일 검증 규칙 검사
    
    Args:
        vault_root: 볼트 루트 경로
        rel_path: 검사할 파일의 상대 경로
        
    Returns:
        dict: 검사 결과 및 상세 리포트
    """
    try:
        target_path = safe_join(vault_root, rel_path)
        
        if not target_path.exists():
            return {
                "success": False,
                "error": f"파일이 존재하지 않음: {rel_path}"
            }
        
        # 파일 내용 읽기
        content = target_path.read_text(encoding="utf-8")
        content_normalized = normalize_text(content)
        
        # 검증 결과 초기화
        issues = []
        warnings = []
        
        # 1. 금칙어 확인 ('TBD', '???', '<!-- todo -->')
        forbidden_patterns = [
            (r'\bTBD\b', 'TBD'),
            (r'\?\?\?', '???'),
            (r'<!--\s*todo\s*-->', '<!-- todo -->'),
            (r'<!--\s*TODO\s*-->', '<!-- TODO -->')
        ]
        
        forbidden_found = []
        for pattern, name in forbidden_patterns:
            matches = re.findall(pattern, content_normalized, re.IGNORECASE | re.MULTILINE)
            if matches:
                forbidden_found.append(f"{name} ({len(matches)}회)")
        
        if forbidden_found:
            issues.append(f"금칙어 발견: {', '.join(forbidden_found)}")
        
        # 2. 출처/근거 확인
        source_patterns = [
            r'##?\s*출처',
            r'##?\s*근거',  
            r'##?\s*참고',
            r'##?\s*reference',
            r'##?\s*source',
            r'\[.*\]\(.*\)',  # 마크다운 링크
            r'https?://\S+'   # HTTP/HTTPS URL
        ]
        
        source_count = 0
        source_types = []
        
        for pattern in source_patterns:
            matches = re.findall(pattern, content_normalized, re.IGNORECASE | re.MULTILINE)
            if matches:
                if pattern.startswith('##?'):
                    source_types.append("섹션")
                elif pattern.startswith(r'\['):
                    source_types.append("링크")
                else:
                    source_types.append("URL")
                source_count += len(matches)
        
        if source_count == 0:
            issues.append("출처/근거 섹션 또는 참조 링크 없음")
        else:
            warnings.append(f"참조 자료: {source_count}개 ({', '.join(set(source_types))})")
        
        # 3. 결정사항 확인 (리뷰/계획 문서인 경우)
        is_review_or_plan = any(keyword in rel_path.lower() 
                              for keyword in ['review', 'plan', '리뷰', '계획'])
        
        has_decision = False
        if is_review_or_plan:
            decision_patterns = [
                r'##?\s*결정사항',
                r'##?\s*결론',
                r'##?\s*decision',
                r'##?\s*conclusion'
            ]
            
            for pattern in decision_patterns:
                if re.search(pattern, content_normalized, re.IGNORECASE | re.MULTILINE):
                    has_decision = True
                    break
            
            if not has_decision:
                issues.append("결정사항/결론 섹션 누락 (리뷰/계획 문서)")
            else:
                warnings.append("결정사항 섹션 확인됨")
        
        # 4. 기본 통계
        word_count = len(content_normalized.split())
        line_count = len(content_normalized.split('\n'))
        
        # 결과 종합
        is_valid = len(issues) == 0
        
        return {
            "success": True,
            "path": rel_path,
            "valid": is_valid,
            "issues": issues,
            "warnings": warnings,
            "stats": {
                "word_count": word_count,
                "line_count": line_count,
                "source_references": source_count,
                "has_decision_section": has_decision,
                "is_review_or_plan": is_review_or_plan
            },
            "summary": f"{'✅ 검증 통과' if is_valid else '❌ 검증 실패'} - {len(issues)}개 이슈, {len(warnings)}개 경고"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "path": rel_path
        }

def obs_list_categories(vault_root: str) -> Dict[str, Any]:
    """볼트 내 IWL 카테고리 목록 및 통계
    
    Args:
        vault_root: 볼트 루트 경로
        
    Returns:
        dict: 카테고리별 파일 통계
    """
    try:
        root = Path(vault_root)
        categories = {}
        
        for cat_dir in root.iterdir():
            if cat_dir.is_dir() and cat_dir.name in CATEGORIES:
                md_files = list(cat_dir.glob("*.md"))
                iwl_files = [f for f in md_files if parse_iwl_filename(f.name).get("valid")]
                
                categories[cat_dir.name] = {
                    "path": str(cat_dir.relative_to(root)),
                    "total_files": len(md_files),
                    "iwl_files": len(iwl_files),
                    "recent_files": [f.name for f in sorted(md_files, key=lambda x: x.stat().st_mtime, reverse=True)[:5]]
                }
        
        return {
            "success": True,
            "vault_root": vault_root,
            "categories": categories,
            "total_categories": len(categories)
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "vault_root": vault_root
        }