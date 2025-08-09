# IWL MCP Server - 배포 가이드

## 🎯 프로젝트 개요

IWL MCP Server는 GitHub ↔ Obsidian ↔ Claude Code/ChatGPT를 연결하는 완전한 MCP (Model Context Protocol) 서버입니다.

### 핵심 기능
- **14개 MCP 도구**: 7개 Obsidian + 7개 GitHub 도구
- **자동 문서 검증**: PR 검증 워크플로우 및 품질 검사
- **표준화된 파일명**: IWL 네이밍 규칙 강제
- **완전한 유니코드 지원**: NFC 정규화, UTF-8, LF 개행

## 🚀 배포 단계

### 1단계: 환경 준비
```bash
# 저장소 클론
git clone <repository-url>
cd iwl-mcp-server

# Python 가상환경 생성
python3 -m venv .venv
source .venv/bin/activate  # macOS/Linux

# 의존성 설치
pip install -e .
pip install mcp  # MCP SDK
```

### 2단계: 환경변수 설정
```bash
# .env 파일 생성
cp .env.example .env

# .env 파일 편집
cat > .env << EOF
# GitHub Configuration
GITHUB_TOKEN=ghp_your_personal_access_token_here
GITHUB_OWNER=your-github-username
GITHUB_REPO=iwl-studio

# Obsidian Configuration
OBS_VAULT_PATH=/path/to/your/obsidian/vault

# IWL Defaults
IWL_DEFAULT_AUTHOR=Your-Name
IWL_DEFAULT_VERSION=v1.0.0
EOF
```

### 3단계: GitHub 설정
1. **Personal Access Token 발급**:
   - GitHub Settings → Developer settings → Personal access tokens
   - 권한: `repo` (전체 저장소 접근)

2. **iwl-studio 레포지토리 생성**:
   - 문서 전용 저장소
   - PR 템플릿과 검증 워크플로우 자동 적용

### 4단계: Obsidian 설정
```bash
# 볼트 구조 생성
mkdir -p /path/to/vault/{01_기획_전략,02_개발_기술,03_운영_관리,04_자료_리소스,99_원본_파일}

# 권한 확인
ls -la /path/to/vault/
```

### 5단계: 테스트 실행
```bash
# E2E 테스트 실행
python test_e2e.py

# 성공률 95% 이상 확인
# 실패한 경우 환경변수 재확인
```

### 6단계: Claude Desktop 연결
Claude Desktop 설정 파일에 추가:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "iwl-mcp-server": {
      "command": "python",
      "args": ["-m", "mcp_server.main"],
      "cwd": "/absolute/path/to/iwl-mcp-server",
      "env": {
        "GITHUB_TOKEN": "ghp_your_token_here",
        "GITHUB_OWNER": "your-username",
        "GITHUB_REPO": "iwl-studio",
        "OBS_VAULT_PATH": "/absolute/path/to/vault",
        "IWL_DEFAULT_AUTHOR": "Your-Name"
      }
    }
  }
}
```

### 7단계: 서버 실행 및 확인
```bash
# 직접 실행
python -m mcp_server.main

# 또는 스크립트 실행
iwl-mcp-server

# Health Check (별도 터미널)
curl http://localhost:27123/health  # HTTP 모드인 경우
```

## 🔧 문제 해결

### 일반적인 문제들

**1. MCP SDK 임포트 오류**
```bash
pip install mcp
# 또는 특정 버전
pip install mcp>=0.9.0
```

**2. GitHub API 인증 실패**
```bash
# 토큰 권한 확인
curl -H "Authorization: token YOUR_TOKEN" https://api.github.com/user

# 토큰 범위 확인 (repo 권한 필요)
```

**3. Obsidian 볼트 접근 오류**
```bash
# 경로 존재 확인
ls -la "$OBS_VAULT_PATH"

# 권한 확인
chmod 755 "$OBS_VAULT_PATH"
```

**4. 포트 충돌 (HTTP 모드)**
```bash
# 다른 포트 사용
uvicorn mcp_server.main:app --port 27124
```

### 디버깅 모드

```bash
# 로그 레벨 설정
export PYTHONPATH="$PWD"
export LOG_LEVEL=DEBUG
python -m mcp_server.main
```

## 📊 성능 및 모니터링

### 로그 모니터링
```bash
# 로그 파일 확인
tail -f mcp_server.log

# 특정 도구 호출 검색
grep "Tool called" mcp_server.log
```

### 메트릭 수집
- 도구 호출 빈도
- API 응답 시간
- 오류율 추적

## 🔐 보안 고려사항

1. **환경변수 보호**: `.env` 파일을 `.gitignore`에 추가
2. **토큰 권한 최소화**: 필요한 권한만 부여
3. **볼트 접근 제한**: 지정된 경로 외부 접근 금지
4. **로그 민감정보**: 토큰/패스워드 자동 마스킹

## 📈 확장 가능성

### 추가 도구 구현
```python
@server.call_tool()
async def custom_tool(arguments: dict) -> list[types.TextContent]:
    """사용자 정의 도구"""
    # 구현 내용
    pass
```

### 다른 플랫폼 연동
- Notion API 연동
- Discord 봇 통합
- Slack 앱 연결

## 🎉 배포 완료 확인

✅ Claude Desktop에서 iwl-mcp-server 도구들 사용 가능  
✅ Obsidian 볼트 읽기/쓰기 정상 작동  
✅ GitHub 레포지토리 관리 기능 동작  
✅ 문서 품질 검증 및 PR 워크플로우 활성화  
✅ E2E 테스트 95% 이상 통과  

**축하합니다! IWL MCP Server가 성공적으로 배포되었습니다.** 🚀