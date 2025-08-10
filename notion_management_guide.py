#!/usr/bin/env python3
"""
IWL v.04 노션 데이터베이스 실행흐름 항목 관리 스크립트
사용자가 노션 토큰을 설정한 후 실행할 수 있습니다.
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mcp_server.tools.notion import (
    notion_query_database, 
    notion_create_page_item,
    notion_update_page_status,
    notion_bulk_create_tasks
)

# 데이터베이스 ID (사용자 제공)
DATABASE_ID = "24b3b64b-a468-81b7-b77f-c9d4271282da"

# 실행흐름 항목들 정의
EXECUTION_FLOW_TASKS = [
    {
        "task_name": "[v.04-실행흐름] 유튜브 주제 3~5개 선정",
        "category": "실행흐름", 
        "priority": "High",
        "status": "📝 Backlog",
        "notes": "컨텐츠 기획 단계 - 타겟 오디언스와 주제 적합성 고려"
    },
    {
        "task_name": "[v.04-실행흐름] 유튜브 스크립트 초안 제작",
        "category": "실행흐름",
        "priority": "High", 
        "status": "📝 Backlog",
        "notes": "선정된 주제를 바탕으로 스크립트 작성"
    },
    {
        "task_name": "[v.04-실행흐름] MVP 수업 주제 1개 선정",
        "category": "실행흐름",
        "priority": "High",
        "status": "📝 Backlog", 
        "notes": "교육 프로토타입 개발을 위한 핵심 주제 선정"
    },
    {
        "task_name": "[v.04-실행흐름] 교수 설계안 별도 미팅 진행",
        "category": "실행흐름",
        "priority": "Medium",
        "status": "📝 Backlog",
        "notes": "교육 전문가와의 협업을 통한 설계안 검토"
    },
    {
        "task_name": "[v.04-실행흐름] 설계안을 AI 학습 데이터로 변환",
        "category": "실행흐름", 
        "priority": "High",
        "status": "📝 Backlog",
        "notes": "교수 설계안을 AI 모델 학습용 데이터셋으로 변환"
    },
    {
        "task_name": "[v.04-실행흐름] 챗봇 MVP 구현",
        "category": "실행흐름",
        "priority": "High",
        "status": "📝 Backlog",
        "notes": "최소 기능 제품(MVP) 형태의 교육용 챗봇 개발"
    },
    {
        "task_name": "[v.04-실행흐름] 유튜브→체험→서비스 전환 흐름 구축",
        "category": "실행흐름",
        "priority": "Medium", 
        "status": "📝 Backlog",
        "notes": "사용자 여정(User Journey) 및 전환 퍼널 설계"
    }
]

def check_notion_token():
    """노션 토큰 설정 확인"""
    token = os.getenv("NOTION_TOKEN")
    if not token:
        print("❌ NOTION_TOKEN 환경변수가 설정되지 않았습니다.")
        print("\n설정 방법:")
        print("1. https://www.notion.so/my-integrations 에서 새 통합 생성")
        print("2. 통합 토큰 복사")
        print("3. export NOTION_TOKEN='your_token_here' 실행")
        print("4. 데이터베이스에 통합 권한 부여")
        return False
    else:
        print(f"✅ NOTION_TOKEN 설정됨: {token[:20]}...")
        return True

def query_current_items():
    """현재 데이터베이스 항목들 조회"""
    print("\n🔍 현재 데이터베이스 항목 조회 중...")
    result = notion_query_database(DATABASE_ID)
    
    if result["success"]:
        items = result["items"]
        print(f"✅ 총 {len(items)}개 항목 발견")
        
        # 실행흐름 항목들만 필터링
        execution_flow_items = [
            item for item in items 
            if "실행흐름" in item.get("Task", "") or "v.04-실행흐름" in item.get("Task", "")
        ]
        
        print(f"📋 실행흐름 관련 항목: {len(execution_flow_items)}개")
        
        for item in execution_flow_items:
            print(f"  • {item.get('Task', 'No Title')} - {item.get('Status', 'No Status')}")
            
        return execution_flow_items
    else:
        print(f"❌ 조회 실패: {result['error']}")
        return []

def create_execution_flow_tasks():
    """실행흐름 작업들 생성"""
    print("\n📝 실행흐름 작업들 생성 중...")
    
    result = notion_bulk_create_tasks(DATABASE_ID, EXECUTION_FLOW_TASKS)
    
    if result["success"]:
        print(f"✅ {result['created_count']}개 작업 생성 완료")
        if result["failed_count"] > 0:
            print(f"❌ {result['failed_count']}개 작업 생성 실패")
    else:
        print(f"❌ 작업 생성 실패: {result['error']}")
        
    return result

def update_task_status_example():
    """작업 상태 업데이트 예제"""
    print("\n🔄 작업 상태 업데이트 예제:")
    print("notion_update_page_status(page_id, '🔄 In Progress')")
    print("notion_update_page_status(page_id, '✅ Done')")

def main():
    """메인 실행 함수"""
    print("🚀 IWL v.04 노션 데이터베이스 실행흐름 관리")
    print("=" * 50)
    
    # 1. 노션 토큰 확인
    if not check_notion_token():
        return
        
    # 2. 현재 항목들 조회
    current_items = query_current_items()
    
    # 3. 실행흐름 작업이 없다면 생성
    if len(current_items) == 0:
        create_execution_flow_tasks()
    else:
        print(f"\n✅ 실행흐름 항목들이 이미 {len(current_items)}개 존재합니다.")
        
        # 사용자에게 선택 옵션 제공
        choice = input("\n새로운 작업을 추가하시겠습니까? (y/n): ")
        if choice.lower() == 'y':
            create_execution_flow_tasks()
    
    # 4. 상태 업데이트 가이드
    update_task_status_example()
    
    print("\n✅ 노션 데이터베이스 관리 완료!")
    print("💡 웹브라우저에서 노션 데이터베이스를 칸반 보드 뷰로 전환하여 관리하세요.")

if __name__ == "__main__":
    main()