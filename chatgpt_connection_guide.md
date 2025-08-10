# ChatGPT ↔ IWL MCP 연결 가이드

## 🎯 연결 정보

### 서버 URL
```
https://newman-d-notification-cornwall.trycloudflare.com
```

### 인증 토큰
```
iwl-mcp-secure-token-2025
```

## 📋 ChatGPT 설정 단계

### 1단계: ChatGPT 설정 접근
1. ChatGPT 웹사이트 또는 앱 접속
2. **Settings** (설정) 메뉴 클릭
3. **Connectors** 또는 **Apps** 또는 **Custom GPTs** 섹션 찾기

### 2단계: 커스텀 MCP 추가
1. **Add custom MCP** 또는 **Add connector** 클릭
2. 다음 정보 입력:
   - **Name**: `IWL MCP Server`
   - **URL**: `https://newman-d-notification-cornwall.trycloudflare.com`
   - **Authentication Type**: `Bearer Token`
   - **Authorization Header**: `Bearer iwl-mcp-secure-token-2025`

### 3단계: 연결 테스트
ChatGPT 대화창에서 다음 명령어 테스트:

```
/tools
```

또는

```
IWL MCP 서버의 도구 목록을 보여줘
```

## 🔧 사용 가능한 도구들

### Obsidian 도구 (7개)
- `obs_search_tool` - 볼트 내 문서 검색
- `obs_read_tool` - 문서 읽기
- `obs_upsert_markdown_tool` - 문서 생성/수정
- `obs_create_iwl_note_tool` - IWL 표준 노트 생성
- `obs_append_section_tool` - 섹션 추가
- `obs_move_file_tool` - 파일 이동
- `obs_lint_markdown_tool` - 문서 품질 검사

### GitHub 도구 (8개)
- `gh_create_branch_tool` - 브랜치 생성
- `gh_upsert_file_tool` - 파일 생성/수정
- `gh_create_pr_tool` - PR 생성
- `gh_get_pr_tool` - PR 정보 조회
- `gh_list_pr_tool` - PR 목록 조회
- `gh_add_labels_tool` - 라벨 추가
- `gh_remove_label_tool` - 라벨 제거
- `gh_comment_pr_tool` - PR 코멘트

## 🧪 테스트 명령어 예시

### 기본 테스트
```
IWL MCP 서버가 연결되었는지 확인해줘
```

### Obsidian 테스트
```
Obsidian 볼트에서 "회의" 키워드로 문서를 검색해줘
```

### GitHub 테스트
```
iwl-studio 레포의 열린 PR 목록을 보여줘
```

### 통합 작업 예시
```
Obsidian에 "프로젝트 회의록" 문서를 만들고, 
GitHub에 새 브랜치를 생성한 다음 PR을 만들어줘
```

## 🚨 문제 해결

### 연결 실패 시
1. **URL 확인**: `https://newman-d-notification-cornwall.trycloudflare.com`
2. **토큰 확인**: `iwl-mcp-secure-token-2025`
3. **서버 상태 확인**: 브라우저에서 `/health` 엔드포인트 접속

### 도구 실행 실패 시
- 환경변수 확인 (GitHub Token, Obsidian 볼트 경로)
- 권한 확인 (파일 읽기/쓰기, GitHub API 접근)

## 📊 서버 상태 모니터링

### Health Check
```curl
curl https://newman-d-notification-cornwall.trycloudflare.com/health
```

### 도구 목록 확인
```curl
curl -H "Authorization: Bearer iwl-mcp-secure-token-2025" \
     https://newman-d-notification-cornwall.trycloudflare.com/tools
```

---

✅ **모든 준비 완료!** ChatGPT에서 위 정보로 연결 설정을 진행하세요.