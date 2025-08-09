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

## 🛡️ 검증 레이어

iwl-studio 레포지토리에는 문서 품질을 보장하기 위한 자동 검증 시스템이 구축되어 있습니다.

### 📋 검증 규칙

**검사 대상**: `plans/`, `memos/`, `reviews/`, `logs/`, `docs/` 폴더의 `*.md` 파일

**필수 요소**:
- **출처/근거**: 모든 문서에 참조 자료, 링크 또는 근거가 명시되어야 함
- **결정사항**: 리뷰/계획 문서는 결론이나 결정사항 섹션 필요
- **완성도**: 'TBD', '???', '<!-- todo -->' 등 미완성 표시 제거

### 🏷️ 라벨 흐름

1. **PR 생성** → 자동 검증 실행
2. **검증 실패** → `needs-verification` 라벨 부착 + 상세 피드백
3. **검증 성공** → `verified` 라벨 부착 + `needs-verification` 제거
4. **수동 리뷰** → 최종 승인 후 머지 (기존 정책 유지)

### 🔄 검증 프로세스

```mermaid
graph LR
    A[PR 생성/수정] --> B[자동 검증]
    B --> C{통과?}
    C -->|실패| D[needs-verification 라벨]
    C -->|성공| E[verified 라벨]
    D --> F[문제 수정]
    F --> A
    E --> G[수동 리뷰]
    G --> H[머지]
```

**참고**: 머지는 여전히 수동으로만 가능하며, 검증은 코드 품질 보장을 위한 사전 단계입니다.

### 🛠️ 검증 지원 툴 사용 예

MCP를 통해 문서 검증과 PR 관리를 자동화할 수 있습니다:

```python
# 1. 문서 초안 작성 후 검증
lint_result = obs.lint_markdown("plans/new_feature_plan.md")

# 2. 검증 결과를 바탕으로 PR에 코멘트
if not lint_result["valid"]:
    comment_body = f"""## 📝 문서 품질 검사 결과
    
{lint_result["summary"]}

### 🔧 발견된 문제점:
{chr(10).join(f"- {issue}" for issue in lint_result["issues"])}

### 📊 문서 통계:
- 단어 수: {lint_result["stats"]["word_count"]}개
- 참조 자료: {lint_result["stats"]["source_references"]}개
- 결정사항 섹션: {"✅" if lint_result["stats"]["has_decision_section"] else "❌"}

**다음 단계**: 위 문제점들을 수정한 후 다시 커밋해주세요.
"""
    
    # PR에 검증 결과 코멘트 작성
    gh.comment_pr(123, comment_body)
    
    # needs-verification 라벨 부착
    gh.add_labels(123, ["needs-verification"])

else:
    # 검증 통과 시 성공 메시지
    gh.comment_pr(123, "✅ 문서 품질 검증을 통과했습니다!")
    gh.add_labels(123, ["verified"])
```

**워크플로우 예시**:
1. **문서 초안 저장** → `obs.upsert_markdown()` 또는 Obsidian 직접 작성
2. **품질 검사** → `obs.lint_markdown()` 실행
3. **결과 요약** → `gh.comment_pr()`로 PR에 피드백 남기기  
4. **라벨 관리** → 문제 시 `needs-verification`, 통과 시 `verified` 부착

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