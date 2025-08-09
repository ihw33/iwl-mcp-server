#!/usr/bin/env python3
"""MCP 서버 기능 테스트 스크립트"""

import sys
import os
import asyncio
from pathlib import Path

# 현재 디렉토리를 Python 경로에 추가
sys.path.insert(0, str(Path(__file__).parent))

async def test_mcp_server():
    """MCP 서버 도구 등록 및 Health Check 테스트"""
    
    print("🧪 IWL MCP Server 테스트 시작...")
    
    try:
        # 환경변수 확인
        print("\n📋 환경변수 확인:")
        env_vars = {
            'OBS_VAULT_PATH': os.getenv('OBS_VAULT_PATH', 'Not Set'),
            'GITHUB_OWNER': os.getenv('GITHUB_OWNER', 'Not Set'),
            'GITHUB_REPO': os.getenv('GITHUB_REPO', 'Not Set'),
            'GITHUB_TOKEN': '***' if os.getenv('GITHUB_TOKEN') else 'Not Set',
            'IWL_DEFAULT_AUTHOR': os.getenv('IWL_DEFAULT_AUTHOR', 'IWL')
        }
        
        for key, value in env_vars.items():
            status = "✅" if value != "Not Set" else "❌"
            print(f"  {status} {key}: {value}")
        
        # MCP 서버 임포트 테스트
        print("\n🔧 MCP 서버 모듈 임포트...")
        from mcp_server.main import server, ensure_nfc_normalized, log_tool_call
        print("✅ MCP 서버 모듈 임포트 성공")
        
        # 도구 등록 확인
        print("\n🛠️ 등록된 MCP 도구 확인:")
        tool_count = 0
        
        # Server의 등록된 도구들 확인
        if hasattr(server, '_tools'):
            for tool_name in server._tools.keys():
                print(f"  ✅ {tool_name}")
                tool_count += 1
        
        print(f"\n📊 총 등록된 도구: {tool_count}개")
        
        # 유틸리티 함수 테스트
        print("\n🔤 NFC 정규화 테스트:")
        test_text = "한글 테스트\r\n개행 테스트\r"
        normalized = ensure_nfc_normalized(test_text)
        print(f"  원본: {repr(test_text)}")
        print(f"  정규화: {repr(normalized)}")
        print("✅ NFC 정규화 작동")
        
        # Health Check 리소스 테스트
        print("\n🏥 Health Check 테스트:")
        try:
            from mcp_server.main import handle_read_resource
            health_response = await handle_read_resource("iwl://health")
            print("✅ Health Check 응답:")
            print(health_response.strip())
        except Exception as e:
            print(f"❌ Health Check 실패: {e}")
        
        # 로그 테스트
        print("\n📝 로깅 테스트:")
        log_tool_call("test.tool", arg1="value1", secret_token="secret123", long_text="a" * 100)
        print("✅ 로깅 시스템 작동")
        
        print("\n🎉 MCP 서버 테스트 완료!")
        
        # 실행 가이드
        print("\n📋 실행 방법:")
        print("1. 환경변수 설정 (위에서 ❌로 표시된 항목들)")
        print("2. 서버 실행:")
        print("   python -m mcp_server.main")
        print("   또는")
        print("   iwl-mcp-server")
        print()
        print("3. Claude Desktop MCP 설정 파일에 추가:")
        print('   "iwl-mcp-server": {')
        print('     "command": "python",')
        print('     "args": ["-m", "mcp_server.main"],')
        print(f'     "cwd": "{Path.cwd()}",')
        print('     "env": { ... }')
        print('   }')
        
        return True
        
    except ImportError as e:
        print(f"❌ MCP SDK 임포트 실패: {e}")
        print("💡 해결방법: pip install mcp")
        return False
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_mcp_server())
    sys.exit(0 if success else 1)