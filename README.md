# AI Game Master Orchestrator

> [PlayFoundry](https://github.com/choi06151/playfoundry)를 이루는 11개 스튜디오 중 하나입니다. 전체를 한 번에 설치하는 방법과 사용법은 [그곳](https://github.com/choi06151/playfoundry)에서 시작하세요.

자연어 요청을 작업 계획으로 바꾸고, AI Game Studio Core를 통해 Studio들에게 맡긴 뒤 결과를 검사합니다. 지금은 **MVP**입니다. 할 수 있는 것과 없는 것은 [기능 상태](Docs/STATUS.md)에 있습니다.

## 시작하기
필요한 것: Python 3.12+, 형제 폴더의 Studio Core(`uv sync` 완료)와 Studio들. 추가 설치는 없습니다. 경로는 `config/orchestrator.json`에 있습니다.

```powershell
.\game-master.cmd doctor
.\game-master.cmd server start
.\game-master.cmd studios health
.\game-master.cmd plan --request "레이저 파츠를 조합하는 모바일 키우기 게임의 프로토타입을 만들어줘. UI와 사운드도." --spec examples\laser_game_spec.json
.\game-master.cmd workflow execute --plan plan_...
```

`examples/laser_game_spec.json`은 Design Studio의 **계약 시험용 자료**(Beam Lab)이며 실제 기획 결과가 아닙니다.

## 명령
| 명령 | 하는 일 |
|---|---|
| `plan [--spec F] [--autonomy 0-4] [--provider claude]` / `plan review --id` | 계획 / 기계적 검토 |
| `workflow execute --plan [--request-approvals]` | 실행. 같은 계획을 다시 실행하면 이어서 함 |
| `workflow status\|replan\|cancel --id` | 상태, 진단과 제한된 재시도, 취소 |
| `project impact --id RUN --task T` / `project context --id PLAN --task T` | 변경 영향 / 작업 문맥 |
| `portfolio overview`, `usage`, `studios discover` | 프로젝트, 사용량, Studio |

종료 코드: 0 성공, 1 실패, 2 입력 오류, 3 사람의 확인이나 남은 작업이 있음.

MCP: `.mcp.json`(도구 11개). 승인 도구는 없습니다.

## 승인
유료이거나 기존 파일을 바꾸는 작업은 Core가 막습니다. `--request-approvals`는 승인 대기열에 올릴 뿐이며, 승인은 Core 대시보드에서 사용자가 합니다. 대시보드 주소와 토큰은 Core를 `GAMESTUDIO_HOME=<이 폴더>/Workspace/core`로 직접 실행하면 출력됩니다.

## 구조
`gamemaster/` intent → planner → runner → quality / repair, `core.py`(REST), `api.py`(CLI와 MCP 공통). 결정 이유는 [ADR](Docs/Architecture/ArchitectureDecisionRecords.md), 연동 문제는 [Gap Analysis](Docs/Discovery/IntegrationGapAnalysis.md).

## 라이선스

[MIT](LICENSE). 자유롭게 쓰고 고치고 팔 수 있습니다. 함께 들어 있는 다른 사람의 폰트, 소리, 코드는 각자의 라이선스를 따릅니다.
