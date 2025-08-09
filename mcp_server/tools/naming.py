"""IWL 프로젝트 파일명 표준화 규칙"""

from datetime import date
import re

# IWL 카테고리 화이트리스트
CATEGORIES = {
    "01_기획_전략",
    "02_개발_기술", 
    "03_운영_관리",
    "04_자료_리소스",
    "99_원본_파일"
}

def standardize_filename(category: str, title: str, ymd: str | None = None) -> str:
    """IWL 표준 파일명 생성
    
    Args:
        category: 카테고리 코드 (01_기획_전략 등)
        title: 파일 제목
        ymd: 날짜 (YYYY-MM-DD), None이면 오늘 날짜
        
    Returns:
        표준화된 파일명: {category}_{YYYY-MM-DD}_{safe_title}.md
        
    Raises:
        ValueError: 유효하지 않은 카테고리
    """
    if category not in CATEGORIES:
        raise ValueError(f"유효하지 않은 카테고리: {category}. 사용 가능: {list(CATEGORIES)}")
    
    # 기본 날짜는 오늘
    if not ymd:
        ymd = date.today().isoformat()
    
    # 파일명에 사용할 수 없는 특수문자 제거, 공백을 언더스코어로 변환
    safe_title = re.sub(r'[\\/:"*?<>|]+', '', title).strip().replace(' ', '_')
    
    return f"{category}_{ymd}_{safe_title}.md"

def parse_iwl_filename(filename: str) -> dict:
    """IWL 파일명에서 정보 추출
    
    Args:
        filename: IWL 표준 파일명
        
    Returns:
        dict: category, date, title 정보 또는 오류
    """
    # .md 확장자 제거
    name = filename.replace('.md', '')
    
    # 패턴 매칭: {category}_{YYYY-MM-DD}_{title}
    # 한글 카테고리명을 포함한 패턴
    pattern = r'^(\d{2}_[\w가-힣]+)_(\d{4}-\d{2}-\d{2})_(.+)$'
    match = re.match(pattern, name)
    
    if not match:
        return {"valid": False, "filename": filename, "error": "파일명 패턴 불일치"}
    
    category, date_str, title = match.groups()
    
    if category not in CATEGORIES:
        return {"valid": False, "filename": filename, "error": f"유효하지 않은 카테고리: {category}"}
    
    return {
        "valid": True,
        "filename": filename,
        "category": category,
        "date": date_str, 
        "title": title.replace('_', ' ')
    }