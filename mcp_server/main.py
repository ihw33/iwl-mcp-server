"""IWL MCP Server Main Entry Point"""

import os
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    """MCP 서버 메인 엔트리포인트"""
    print("🚀 IWL MCP Server Starting...")
    print(f"📁 Vault Path: {os.getenv('OBS_VAULT_PATH', 'Not Set')}")
    print(f"🐙 GitHub: {os.getenv('GITHUB_OWNER', 'Not Set')}/{os.getenv('GITHUB_REPO', 'Not Set')}")
    
    # TODO: MCP SDK를 사용한 서버 실행 로직 구현 예정
    print("⚠️  MCP SDK integration pending...")
    print("💡 서버 실행은 다음 단계에서 구현됩니다.")

if __name__ == "__main__":
    main()