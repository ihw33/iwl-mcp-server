"""GitHub API 툴 - PR 검증 지원 기능"""

import os
import requests
from typing import List, Dict, Any

def get_github_headers() -> Dict[str, str]:
    """GitHub API 헤더 생성"""
    token = os.getenv('GITHUB_TOKEN')
    if not token:
        raise ValueError("GITHUB_TOKEN 환경변수가 설정되지 않았습니다")
    
    return {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github.v3+json',
        'Content-Type': 'application/json'
    }

def get_repo_info() -> tuple[str, str]:
    """저장소 정보 가져오기"""
    owner = os.getenv('GITHUB_OWNER')
    repo = os.getenv('GITHUB_REPO')
    
    if not owner or not repo:
        raise ValueError("GITHUB_OWNER, GITHUB_REPO 환경변수가 설정되지 않았습니다")
    
    return owner, repo

def gh_add_labels(number: int, labels: List[str]) -> Dict[str, Any]:
    """PR에 라벨 추가
    
    Args:
        number: PR 번호
        labels: 추가할 라벨 목록
        
    Returns:
        dict: API 응답 결과
    """
    try:
        owner, repo = get_repo_info()
        headers = get_github_headers()
        
        url = f'https://api.github.com/repos/{owner}/{repo}/issues/{number}/labels'
        data = {'labels': labels}
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        
        return {
            'success': True,
            'pr_number': number,
            'labels_added': labels,
            'api_response': response.json()
        }
        
    except requests.exceptions.RequestException as e:
        return {
            'success': False,
            'error': f'GitHub API 요청 실패: {str(e)}',
            'pr_number': number,
            'labels': labels
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'pr_number': number,
            'labels': labels
        }

def gh_remove_label(number: int, label: str) -> Dict[str, Any]:
    """PR에서 라벨 제거
    
    Args:
        number: PR 번호
        label: 제거할 라벨명
        
    Returns:
        dict: API 응답 결과
    """
    try:
        owner, repo = get_repo_info()
        headers = get_github_headers()
        
        url = f'https://api.github.com/repos/{owner}/{repo}/issues/{number}/labels/{label}'
        
        response = requests.delete(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        return {
            'success': True,
            'pr_number': number,
            'label_removed': label
        }
        
    except requests.exceptions.RequestException as e:
        return {
            'success': False,
            'error': f'GitHub API 요청 실패: {str(e)}',
            'pr_number': number,
            'label': label
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'pr_number': number,
            'label': label
        }

def gh_comment_pr(number: int, body: str) -> Dict[str, Any]:
    """PR에 코멘트 추가
    
    Args:
        number: PR 번호
        body: 코멘트 내용 (마크다운 지원)
        
    Returns:
        dict: API 응답 결과
    """
    try:
        owner, repo = get_repo_info()
        headers = get_github_headers()
        
        url = f'https://api.github.com/repos/{owner}/{repo}/issues/{number}/comments'
        data = {'body': body}
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        return {
            'success': True,
            'pr_number': number,
            'comment_id': result.get('id'),
            'comment_url': result.get('html_url'),
            'created_at': result.get('created_at')
        }
        
    except requests.exceptions.RequestException as e:
        return {
            'success': False,
            'error': f'GitHub API 요청 실패: {str(e)}',
            'pr_number': number,
            'body': body[:100] + '...' if len(body) > 100 else body
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'pr_number': number,
            'body': body[:100] + '...' if len(body) > 100 else body
        }