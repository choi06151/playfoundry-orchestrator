# Environment (2026-12-28 확인)

| 항목 | 값 |
|---|---|
| OS | Windows 11 Pro 10.0.26300 |
| CPU / RAM | Intel i9-14900HX / 31.7 GB |
| GPU | NVIDIA RTX 4060 Laptop 8 GB, Intel UHD |
| Storage | **C: 여유 3~5 GB** (엔진 빌드 위험) |
| Python | 3.12.10 (PATH), Core venv 3.13 |
| Node / Git / uv / .NET | 24.20.0 / 2.55.0 / 0.13.4 / 11.0 rc |
| Unity | 6000.3.22f1 |
| Unreal | 5.8 |
| Blender | 5.2 (PATH에는 없음) |
| Docker | 없음 |
| Agent CLI | Claude Code 2.1.356, Codex 0.173.0, Ollama(서버 꺼짐) |
| MCP | Core venv의 `mcp` 2.x |
| Sub-agent | Claude Code의 `.claude/agents` 지원 |

## 기술 선택

| 후보 | 결정 | 이유 |
|---|---|---|
| Studio Core의 Workflow Engine, Job, Artifact, 승인 | 사용 | 이미 있고 실제로 동작함 |
| LangGraph, OpenAI Agents SDK, MS Agent Framework, CrewAI, PydanticAI, Temporal, Prefect | 도입 안 함 | Core와 중복. 설치 여부, 라이선스, 유지보수 상태는 **조사하지 않음** |
| Python 표준 라이브러리 | 사용 | 디스크 여유가 작고 의존성이 필요 없음 |
| 저장소 | Core의 SQLite + JSON 파일 | 별도 DB 불필요 |
| Claude Code CLI (`-p`) | 선택 기능 | 의도 분석에만. 사용량이 듭니다 |
| FastAPI, Next.js | 도입 안 함 | REST와 Dashboard는 Core에 있음 |
