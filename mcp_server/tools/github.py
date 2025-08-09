"""GitHub API 툴 - iwl-studio 레포지토리 완전 관리"""

import os
import base64
import unicodedata
import re
import requests
from typing import List, Dict, Any, Optional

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

def normalize_content(content: str) -> str:
    """컨텐츠 정규화 (UTF-8, LF, NFC)"""
    # 유니코드 NFC 정규화
    normalized = unicodedata.normalize('NFC', content)
    
    # 개행 문자를 LF(\n)로 통일  
    normalized = normalized.replace('\r\n', '\n').replace('\r', '\n')
    
    return normalized

def detect_commit_category(path: str) -> str:
    """파일 경로에서 커밋 카테고리 감지"""
    path_lower = path.lower()
    
    if any(folder in path_lower for folder in ['docs/', 'plans/', 'memos/', 'logs/']):
        return 'docs'
    elif any(folder in path_lower for folder in ['.github/', 'workflows/']):
        return 'chore'
    elif any(folder in path_lower for folder in ['scripts/', 'tools/']):
        return 'feat'
    else:
        return 'docs'  # 기본값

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

# ===== 새로 추가된 GitHub 완전 관리 기능들 =====

def gh_create_branch(branch_name: str, from_branch: str = "main") -> Dict[str, Any]:
    """브랜치 생성
    
    Args:
        branch_name: 생성할 브랜치명
        from_branch: 기준 브랜치 (기본값: main)
        
    Returns:
        dict: 브랜치 생성 결과
    """
    try:
        owner, repo = get_repo_info()
        headers = get_github_headers()
        
        # 1. 기준 브랜치의 SHA 가져오기
        ref_url = f'https://api.github.com/repos/{owner}/{repo}/git/ref/heads/{from_branch}'
        ref_response = requests.get(ref_url, headers=headers, timeout=30)
        ref_response.raise_for_status()
        
        base_sha = ref_response.json()['object']['sha']
        
        # 2. 새 브랜치 생성
        create_url = f'https://api.github.com/repos/{owner}/{repo}/git/refs'
        create_data = {
            'ref': f'refs/heads/{branch_name}',
            'sha': base_sha
        }
        
        create_response = requests.post(create_url, headers=headers, json=create_data, timeout=30)
        create_response.raise_for_status()
        
        result = create_response.json()
        
        return {
            'success': True,
            'branch': branch_name,
            'from_branch': from_branch,
            'sha': result['object']['sha'],
            'ref': result['ref'],
            'url': result['url']
        }
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 422:
            return {
                'success': False,
                'error': f'브랜치 이미 존재: {branch_name}',
                'branch': branch_name,
                'from_branch': from_branch
            }
        else:
            return {
                'success': False,
                'error': f'HTTP 오류 {e.response.status_code}: {e.response.text}',
                'branch': branch_name,
                'from_branch': from_branch
            }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'branch': branch_name,
            'from_branch': from_branch
        }

def gh_upsert_file(
    branch: str, 
    path: str, 
    content: str, 
    commit_message: str,
    author: Optional[str] = None
) -> Dict[str, Any]:
    """파일 생성/업데이트
    
    Args:
        branch: 대상 브랜치
        path: 파일 경로
        content: 파일 내용
        commit_message: 커밋 메시지
        author: 작성자 (환경변수에서 기본값)
        
    Returns:
        dict: 파일 업데이트 결과
    """
    try:
        owner, repo = get_repo_info()
        headers = get_github_headers()
        
        # 컨텐츠 정규화
        normalized_content = normalize_content(content)
        
        # Base64 인코딩
        content_encoded = base64.b64encode(normalized_content.encode('utf-8')).decode('utf-8')
        
        # 1. 기존 파일 확인 (SHA 획득)
        file_url = f'https://api.github.com/repos/{owner}/{repo}/contents/{path}'
        params = {'ref': branch}
        
        existing_sha = None
        action = 'created'
        
        try:
            file_response = requests.get(file_url, headers=headers, params=params, timeout=30)
            if file_response.status_code == 200:
                existing_sha = file_response.json()['sha']
                action = 'updated'
        except:
            pass  # 파일이 없으면 신규 생성
        
        # 2. 커밋 메시지에 카테고리 태그 추가
        category = detect_commit_category(path)
        if not commit_message.startswith(f'{category}:'):
            formatted_message = f'{category}: {commit_message}'
        else:
            formatted_message = commit_message
        
        # 3. 파일 업데이트/생성
        update_data = {
            'message': formatted_message,
            'content': content_encoded,
            'branch': branch
        }
        
        if existing_sha:
            update_data['sha'] = existing_sha
            
        if author:
            update_data['author'] = {
                'name': author,
                'email': f'{author}@iwl-studio.local'
            }
        
        update_response = requests.put(file_url, headers=headers, json=update_data, timeout=30)
        update_response.raise_for_status()
        
        result = update_response.json()
        
        return {
            'success': True,
            'path': path,
            'branch': branch,
            'action': action,
            'sha': result['content']['sha'],
            'size': result['content']['size'],
            'commit_sha': result['commit']['sha'],
            'commit_message': formatted_message,
            'html_url': result['content']['html_url'],
            'download_url': result['content']['download_url']
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'path': path,
            'branch': branch,
            'commit_message': commit_message
        }

def gh_create_pr(
    branch: str,
    title: str, 
    body: str,
    base: str = "main",
    draft: bool = False
) -> Dict[str, Any]:
    """Pull Request 생성
    
    Args:
        branch: 소스 브랜치
        title: PR 제목  
        body: PR 설명
        base: 대상 브랜치 (기본값: main)
        draft: 드래프트 여부
        
    Returns:
        dict: PR 생성 결과
    """
    try:
        owner, repo = get_repo_info()
        headers = get_github_headers()
        
        url = f'https://api.github.com/repos/{owner}/{repo}/pulls'
        
        # body 정규화
        normalized_body = normalize_content(body)
        
        data = {
            'title': title,
            'body': normalized_body,
            'head': branch,
            'base': base,
            'draft': draft
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        return {
            'success': True,
            'number': result['number'],
            'title': result['title'],
            'url': result['html_url'],
            'api_url': result['url'],
            'state': result['state'],
            'draft': result['draft'],
            'head': result['head']['ref'],
            'base': result['base']['ref'],
            'author': result['user']['login'],
            'created_at': result['created_at']
        }
        
    except requests.exceptions.HTTPError as e:
        error_detail = ""
        if e.response.status_code == 422:
            try:
                error_info = e.response.json()
                if 'errors' in error_info:
                    error_detail = f" - {error_info['errors'][0]['message']}"
            except:
                pass
                
        return {
            'success': False,
            'error': f'PR 생성 실패{error_detail}',
            'branch': branch,
            'title': title,
            'base': base
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'branch': branch,
            'title': title,
            'base': base
        }

def gh_get_pr(number: int) -> Dict[str, Any]:
    """PR 정보 조회
    
    Args:
        number: PR 번호
        
    Returns:
        dict: PR 정보
    """
    try:
        owner, repo = get_repo_info()
        headers = get_github_headers()
        
        url = f'https://api.github.com/repos/{owner}/{repo}/pulls/{number}'
        
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        
        # 라벨 정보 추출
        labels = [label['name'] for label in result['labels']]
        
        return {
            'success': True,
            'number': result['number'],
            'title': result['title'],
            'state': result['state'],
            'draft': result['draft'],
            'labels': labels,
            'url': result['html_url'],
            'head': result['head']['ref'],
            'base': result['base']['ref'],
            'author': result['user']['login'],
            'created_at': result['created_at'],
            'updated_at': result['updated_at'],
            'merged_at': result['merged_at'],
            'mergeable': result['mergeable'],
            'body': result['body']
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'number': number
        }

def gh_list_pr(
    state: str = "open",
    head: Optional[str] = None,
    base: Optional[str] = None
) -> Dict[str, Any]:
    """PR 목록 조회
    
    Args:
        state: PR 상태 ("open", "closed", "all")
        head: 소스 브랜치 필터
        base: 대상 브랜치 필터
        
    Returns:
        dict: PR 목록
    """
    try:
        owner, repo = get_repo_info()
        headers = get_github_headers()
        
        url = f'https://api.github.com/repos/{owner}/{repo}/pulls'
        params = {'state': state}
        
        if head:
            params['head'] = f'{owner}:{head}'
        if base:
            params['base'] = base
            
        response = requests.get(url, headers=headers, params=params, timeout=30)
        response.raise_for_status()
        
        results = response.json()
        
        pr_list = []
        for pr in results:
            pr_list.append({
                'number': pr['number'],
                'title': pr['title'],
                'state': pr['state'],
                'draft': pr['draft'],
                'head': pr['head']['ref'],
                'base': pr['base']['ref'],
                'url': pr['html_url'],
                'author': pr['user']['login'],
                'created_at': pr['created_at'],
                'updated_at': pr['updated_at']
            })
        
        return {
            'success': True,
            'count': len(pr_list),
            'state_filter': state,
            'head_filter': head,
            'base_filter': base,
            'prs': pr_list
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'state': state
        }