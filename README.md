# IWL MCP Server

**단일 MCP 서버**로 GitHub(온라인) ↔ Obsidian(로컬 볼트) ↔ Claude Code/ChatGPT 흐름을 연결합니다.

## 🎯 주요 기능

### GitHub 툴
- 브랜치 생성/관리
- 파일 업서트 (생성/수정)
- 커밋 및 PR 생성
- **머지는 수동으로 유지** 🔒

### Obsidian 툴
- 볼트 내 파일 검색/읽기/생성
- IWL 파일명 표준화
- 안전한 볼트 접근 (화이트리스트)

## 📋 IWL 파일명 규칙

```
{카테고리}_{YYYY-MM-DD}_{제목}.md

카테고리:
- 01_기획_전략
- 02_개발_기술
- 03_운영_관리
- 04_자료_리소스
- 99_원본_파일
```

## 🚀 설치 및 실행

### 1. 환경 설정
```bash
# 저장소 클론 후
cd iwl-mcp-server

# 가상환경 생성 및 활성화
python3 -m venv .venv
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate   # Windows

# 의존성 설치
pip install -e .
```

### 2. 환경변수 설정
```bash
# .env 파일 생성
cp .env.example .env

# .env 파일 편집하여 실제 값 입력
# GITHUB_TOKEN=ghp_your_token_here
# GITHUB_OWNER=your-username
# GITHUB_REPO=iwl-docs
# OBS_VAULT_PATH=/path/to/your/obsidian/vault
```

### 3. 서버 실행
```bash
# MCP 서버 실행 (포트 27123)
iwl-mcp
```

## 🔌 클라이언트 연결

### Claude Code 연결
1. Claude Code 설정에서 MCP 서버 추가
2. URL: `http://127.0.0.1:27123`

### ChatGPT 연결 (선택사항)
```bash
# Cloudflare Tunnel로 외부 노출
cloudflared tunnel --url http://127.0.0.1:27123
```

## 🔒 보안 정책

- **머지 수동**: 모든 PR은 수동으로 머지
- **볼트 접근 제한**: OBS_VAULT_PATH 외부 접근 금지
- **GitHub 권한**: repo 스코프 토큰 필요

## 📖 사용 가이드

### Obsidian 작업
```python
# IWL 노트 생성
obs.create_iwl_note("03_운영_관리", "회의록_샘플", "# 회의 내용", ["회의", "IWL"])

# 파일 검색
obs.search("회의", "03_운영_관리")

# 파일 읽기
obs.read("03_운영_관리/03_운영_관리_2025-01-15_회의록_샘플.md")
```

### GitHub 작업
```python
# 브랜치 생성
gh.create_branch("main", "feature/obsidian-sync")

# 파일 업서트
gh.upsert_file("docs/meeting.md", "내용", "docs: add meeting", "feature/obsidian-sync")

# PR 생성
gh.create_pr("feature/obsidian-sync", "main", "Meeting notes", "자동 생성")
```

## 🔄 운영 플로우

1. Obsidian에서 문서 작성
2. MCP를 통해 GitHub에 브랜치/파일 생성
3. PR 자동 생성
4. **사람이 수동으로 리뷰 후 머지** 
5. Obsidian Git 플러그인으로 pull (또는 수동)

---

**주의**: 머지는 항상 수동으로 진행하여 코드 품질을 유지합니다.