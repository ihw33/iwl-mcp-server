"""IWL MCP 서버 보안 가드 - 볼트 경로 화이트리스트"""

from pathlib import Path
import os

def safe_join(vault_root: str, rel_path: str) -> Path:
    """볼트 루트 경로 내부로만 접근 허용 (디렉터리 트래버설 차단)
    
    Args:
        vault_root: 볼트 루트 디렉토리 절대 경로
        rel_path: 상대 경로
        
    Returns:
        Path: 안전한 절대 경로 (볼트 내부만)
        
    Raises:
        PermissionError: 볼트 외부 접근 시도 시
        ValueError: 유효하지 않은 경로
    """
    try:
        # 경로 정규화
        root = Path(vault_root).resolve()
        target = (root / rel_path).resolve()
        
        # 볼트 루트 하위에 있는지 확인 (디렉터리 트래버설 차단)
        if not str(target).startswith(str(root)):
            raise PermissionError(f"볼트 외부 접근 금지: {rel_path} -> {target}")
        
        return target
        
    except Exception as e:
        if isinstance(e, PermissionError):
            raise
        raise ValueError(f"유효하지 않은 경로: {rel_path}") from e

def validate_vault_path(vault_root: str) -> dict:
    """볼트 경로 유효성 검증
    
    Args:
        vault_root: 볼트 루트 디렉토리
        
    Returns:
        dict: 검증 결과 및 정보
    """
    result = {
        "valid": False,
        "path": vault_root,
        "exists": False,
        "is_directory": False,
        "readable": False,
        "writable": False,
        "error": None
    }
    
    try:
        path = Path(vault_root)
        
        result["exists"] = path.exists()
        if result["exists"]:
            result["is_directory"] = path.is_dir()
            result["readable"] = os.access(path, os.R_OK)
            result["writable"] = os.access(path, os.W_OK)
            
            # 모든 조건 만족 시 유효
            result["valid"] = result["is_directory"] and result["readable"] and result["writable"]
        
        if not result["valid"]:
            if not result["exists"]:
                result["error"] = "경로가 존재하지 않음"
            elif not result["is_directory"]:
                result["error"] = "디렉토리가 아님"
            elif not result["readable"]:
                result["error"] = "읽기 권한 없음"
            elif not result["writable"]:
                result["error"] = "쓰기 권한 없음"
                
    except Exception as e:
        result["error"] = f"경로 검증 실패: {str(e)}"
    
    return result

def sanitize_path_component(component: str) -> str:
    """경로 구성요소 정제 (파일/디렉토리명)
    
    Args:
        component: 경로 구성요소
        
    Returns:
        str: 정제된 구성요소
    """
    # 위험한 문자 제거
    dangerous_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|', '\0']
    safe_component = component
    
    for char in dangerous_chars:
        safe_component = safe_component.replace(char, '')
    
    # 상대 경로 참조 제거
    dangerous_patterns = ['..', './', '~']
    for pattern in dangerous_patterns:
        safe_component = safe_component.replace(pattern, '')
    
    # 앞뒤 공백 및 점 제거
    safe_component = safe_component.strip('. ')
    
    return safe_component