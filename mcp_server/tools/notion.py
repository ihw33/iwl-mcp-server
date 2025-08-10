#!/usr/bin/env python3
"""Notion 도구 - 칸반 보드 및 데이터베이스 관리"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from notion_client import Client

logger = logging.getLogger(__name__)

# Notion 클라이언트 초기화
def get_notion_client():
    """Notion 클라이언트 반환"""
    token = os.getenv("NOTION_TOKEN")
    if not token:
        raise ValueError("NOTION_TOKEN 환경변수가 설정되지 않았습니다.")
    return Client(auth=token)

def notion_create_database(
    parent_page_id: str,
    title: str,
    properties: Dict[str, Any]
) -> Dict[str, Any]:
    """
    새 Notion 데이터베이스 생성
    
    Args:
        parent_page_id: 상위 페이지 ID
        title: 데이터베이스 제목
        properties: 데이터베이스 속성 정의
    
    Returns:
        생성된 데이터베이스 정보
    """
    try:
        notion = get_notion_client()
        
        response = notion.databases.create(
            parent={
                "type": "page_id",
                "page_id": parent_page_id
            },
            title=[
                {
                    "type": "text",
                    "text": {
                        "content": title
                    }
                }
            ],
            properties=properties
        )
        
        logger.info(f"✅ Notion 데이터베이스 생성 성공: {title}")
        return {
            "success": True,
            "database_id": response["id"],
            "url": response["url"],
            "title": title
        }
        
    except Exception as e:
        error_msg = f"❌ Notion 데이터베이스 생성 실패: {str(e)}"
        logger.error(error_msg)
        return {"success": False, "error": error_msg}

def notion_create_kanban_board(
    parent_page_id: str,
    board_name: str = "IWL v.04 실행 체크리스트"
) -> Dict[str, Any]:
    """
    IWL v.04용 칸반 보드 데이터베이스 생성
    
    Args:
        parent_page_id: 상위 페이지 ID
        board_name: 칸반 보드 이름
    
    Returns:
        생성된 칸반 보드 정보
    """
    
    # 칸반 보드용 속성 정의
    properties = {
        "Task": {
            "title": {}
        },
        "Status": {
            "select": {
                "options": [
                    {
                        "name": "📝 Backlog",
                        "color": "gray"
                    },
                    {
                        "name": "🔄 In Progress", 
                        "color": "blue"
                    },
                    {
                        "name": "👀 Review",
                        "color": "yellow" 
                    },
                    {
                        "name": "✅ Done",
                        "color": "green"
                    }
                ]
            }
        },
        "Category": {
            "select": {
                "options": [
                    {
                        "name": "인프라",
                        "color": "purple"
                    },
                    {
                        "name": "실행흐름",
                        "color": "orange"
                    },
                    {
                        "name": "문서화", 
                        "color": "pink"
                    }
                ]
            }
        },
        "Priority": {
            "select": {
                "options": [
                    {
                        "name": "High",
                        "color": "red"
                    },
                    {
                        "name": "Medium",
                        "color": "yellow"
                    },
                    {
                        "name": "Low",
                        "color": "gray"
                    }
                ]
            }
        },
        "Assignee": {
            "rich_text": {}
        },
        "Notes": {
            "rich_text": {}
        }
    }
    
    return notion_create_database(parent_page_id, board_name, properties)

def notion_create_page_item(
    database_id: str,
    task_name: str,
    status: str = "📝 Backlog",
    category: str = "",
    priority: str = "Medium",
    assignee: str = "",
    notes: str = ""
) -> Dict[str, Any]:
    """
    칸반 보드에 새 아이템 추가
    
    Args:
        database_id: 데이터베이스 ID
        task_name: 작업 이름
        status: 상태 (Backlog, In Progress, Review, Done)
        category: 카테고리 (인프라, 실행흐름, 문서화)
        priority: 우선순위 (High, Medium, Low)
        assignee: 담당자
        notes: 메모
    
    Returns:
        생성된 페이지 정보
    """
    try:
        notion = get_notion_client()
        
        properties = {
            "Task": {
                "title": [
                    {
                        "text": {
                            "content": task_name
                        }
                    }
                ]
            },
            "Status": {
                "select": {
                    "name": status
                }
            }
        }
        
        # 선택적 속성 추가
        if category:
            properties["Category"] = {
                "select": {
                    "name": category
                }
            }
        
        if priority:
            properties["Priority"] = {
                "select": {
                    "name": priority
                }
            }
            
        if assignee:
            properties["Assignee"] = {
                "rich_text": [
                    {
                        "text": {
                            "content": assignee
                        }
                    }
                ]
            }
            
        if notes:
            properties["Notes"] = {
                "rich_text": [
                    {
                        "text": {
                            "content": notes
                        }
                    }
                ]
            }
        
        response = notion.pages.create(
            parent={
                "database_id": database_id
            },
            properties=properties
        )
        
        logger.info(f"✅ Notion 페이지 생성 성공: {task_name}")
        return {
            "success": True,
            "page_id": response["id"],
            "url": response["url"],
            "task_name": task_name
        }
        
    except Exception as e:
        error_msg = f"❌ Notion 페이지 생성 실패: {str(e)}"
        logger.error(error_msg)
        return {"success": False, "error": error_msg}

def notion_update_page_status(
    page_id: str,
    new_status: str
) -> Dict[str, Any]:
    """
    페이지 상태 업데이트
    
    Args:
        page_id: 페이지 ID
        new_status: 새 상태
    
    Returns:
        업데이트 결과
    """
    try:
        notion = get_notion_client()
        
        response = notion.pages.update(
            page_id=page_id,
            properties={
                "Status": {
                    "select": {
                        "name": new_status
                    }
                }
            }
        )
        
        logger.info(f"✅ Notion 페이지 상태 업데이트 성공: {new_status}")
        return {
            "success": True,
            "page_id": response["id"],
            "new_status": new_status
        }
        
    except Exception as e:
        error_msg = f"❌ Notion 페이지 상태 업데이트 실패: {str(e)}"
        logger.error(error_msg)
        return {"success": False, "error": error_msg}

def notion_query_database(
    database_id: str,
    filter_conditions: Optional[Dict] = None,
    sorts: Optional[List[Dict]] = None
) -> Dict[str, Any]:
    """
    데이터베이스 쿼리
    
    Args:
        database_id: 데이터베이스 ID
        filter_conditions: 필터 조건
        sorts: 정렬 조건
    
    Returns:
        쿼리 결과
    """
    try:
        notion = get_notion_client()
        
        query_params = {
            "database_id": database_id
        }
        
        if filter_conditions:
            query_params["filter"] = filter_conditions
            
        if sorts:
            query_params["sorts"] = sorts
        
        response = notion.databases.query(**query_params)
        
        # 결과 포맷팅
        items = []
        for page in response["results"]:
            item = {
                "id": page["id"],
                "url": page["url"],
                "created_time": page["created_time"],
                "last_edited_time": page["last_edited_time"]
            }
            
            # 속성 추출
            properties = page.get("properties", {})
            for prop_name, prop_data in properties.items():
                prop_type = prop_data["type"]
                
                if prop_type == "title":
                    item[prop_name] = prop_data["title"][0]["text"]["content"] if prop_data["title"] else ""
                elif prop_type == "select":
                    item[prop_name] = prop_data["select"]["name"] if prop_data["select"] else ""
                elif prop_type == "rich_text":
                    item[prop_name] = prop_data["rich_text"][0]["text"]["content"] if prop_data["rich_text"] else ""
                    
            items.append(item)
        
        logger.info(f"✅ Notion 데이터베이스 쿼리 성공: {len(items)}개 아이템")
        return {
            "success": True,
            "items": items,
            "total_count": len(items)
        }
        
    except Exception as e:
        error_msg = f"❌ Notion 데이터베이스 쿼리 실패: {str(e)}"
        logger.error(error_msg)
        return {"success": False, "error": error_msg}

def notion_bulk_create_tasks(
    database_id: str,
    tasks: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    여러 작업을 한 번에 생성
    
    Args:
        database_id: 데이터베이스 ID
        tasks: 작업 목록 (각각 task_name, category, priority 등 포함)
    
    Returns:
        생성 결과
    """
    try:
        results = []
        failed_tasks = []
        
        for task in tasks:
            result = notion_create_page_item(
                database_id=database_id,
                task_name=task.get("task_name", ""),
                status=task.get("status", "📝 Backlog"),
                category=task.get("category", ""),
                priority=task.get("priority", "Medium"),
                assignee=task.get("assignee", ""),
                notes=task.get("notes", "")
            )
            
            if result["success"]:
                results.append(result)
            else:
                failed_tasks.append(task)
        
        logger.info(f"✅ Notion 벌크 작업 생성 완료: {len(results)}개 성공, {len(failed_tasks)}개 실패")
        return {
            "success": True,
            "created_count": len(results),
            "failed_count": len(failed_tasks),
            "created_tasks": results,
            "failed_tasks": failed_tasks
        }
        
    except Exception as e:
        error_msg = f"❌ Notion 벌크 작업 생성 실패: {str(e)}"
        logger.error(error_msg)
        return {"success": False, "error": error_msg}