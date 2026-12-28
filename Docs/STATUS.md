# 기능 상태 (2026-12-28)

## 실제로 실행해 확인한 것
- Core를 통한 7개 Studio 등록과 health check `Available`
- 실제 4개 Studio 연결 실행: Design(명세, 범위) → UI(명세, 와이어프레임), Audio(명세, 소리 생성), Development(명세 분석, 구현 계획). 작업 8개 Completed, mock 없음, 결과는 `INCOMPLETE`(prototype은 승인 대기)
- Research Lab 시장 분석(US, CN) 1건
- 승인 대기 생성, agent 토큰의 승인 시도 거절(`OPERATOR_ONLY`)
- 잘못된 명세 실패 → 후속 작업 시작 안 함, 검증 오류는 재시도 안 함
- 같은 계획 재실행 시 중복 제출 없음
- 자동 시험: 단위 19개, 실제 Core 2개 통과

## 기능별
| 기능 | 상태 | 남은 것 |
|---|---|---|
| Studio Discovery, Capability 조회, Core 연동 | Fully Verified | |
| 계획, 의존성·순환·타입 검사, 라우팅 | Partially Verified | 라우팅은 "후보 순서 중 첫 번째"이며 품질 이력, 비용 비교 없음. 작업 종류는 템플릿 16개로 고정(동적 분해 아님) |
| 의도 분석(키워드) | Partially Verified | 단순함. 새 표현을 놓칠 수 있음 |
| 의도 분석(Claude haiku) | Partially Verified | 1회 실행. 장르, 엔진 등은 여전히 키워드 결과 |
| 단계별 실행, 이어하기 | Fully Verified | |
| 결과물 검사 | Partially Verified | 파일 무결성, 형식, 무음, QA 판정만. acceptance criteria의 내용 판단은 사람 |
| 실패 진단 | Partially Verified | |
| 자동 재시도 | Implemented but Untested | 규칙은 단위 시험, 실제 rerun은 일어난 적 없음 |
| 승인 연동 | Partially Verified | 승인 뒤 실행은 해 보지 않음(유료) |
| 변경 영향 분석 | Partially Verified | 계획 그래프 확인. Core artifact 영향 값의 내용은 검토 안 함 |
| 문맥 패키지, 결정 기록, portfolio, usage | Partially Verified | 기본 기능만 |
| CLI, MCP | Partially Verified | MCP는 도구 4개 호출 확인. 에이전트에 등록해 보지 않음 |
| 역할 Agent 5개 | Implemented but Untested | 실행해 보지 않음 |
| 프로토타입 게임 빌드 | Blocked | 사용자 승인 필요(예상 $3, Studio 추정), 디스크 여유 3~5 GB |
| 아트, 레벨 작업의 연결 | Implemented but Untested | 템플릿만 있음. 입력 연결이 없어 `needs_input`이 될 수 있음 |
| QA, Marketing | Blocked | Studio 없음 |
| 자체 REST API, Dashboard, Scope·Risk·Schedule 관리, Workflow 템플릿 라이브러리, 지속 개선, Benchmark, Studio 개선 모드, 충돌 해결, 재사용 탐색 | Not Implemented | |

## MVP 기준 (요청서 58절)
1~13, 15는 확인했습니다. 14(제한된 재작업)는 구현했으나 실제로 발생시키지 않았습니다.

## 주의
- 다른 Studio들이 개발 중이라 manifest가 바뀌면 `config/bridges.json`이 맞지 않을 수 있습니다.
- Development의 읽기 작업 결과는 artifact가 아니라 job 출력으로만 남습니다.
- 작업 중 `development-studio`가 한 번 `Incompatible`로 조회되었습니다. 그 Studio의 manifest가 다시 쓰이던 시점이었고, `gamestudio studio sync` 뒤 `Available`로 돌아왔습니다. Studio를 바꾼 뒤에는 Core 서버를 다시 시작하거나 sync 하십시오.
