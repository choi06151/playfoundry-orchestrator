# Architecture Decision Records

## ADR-1. 실행은 Core에 맡긴다
Job, Workflow, Artifact, 승인, 예산, 재시도, 자원 잠금은 Core의 것입니다. Orchestrator는 계획, 라우팅, 결과 판단만 합니다.

## ADR-2. REST와 agent 토큰만 쓴다
Core가 agent 토큰의 승인, 예산 변경, Studio 등록을 403으로 거절합니다. `operator.token`은 읽지 않습니다. Core 코드를 import하지 않습니다.
한계: 같은 Windows 사용자의 프로그램은 토큰 파일을 읽을 수 있어, 보안 벽은 아닙니다.

## ADR-3. 자체 Core 홈 (`Workspace/core`, 포트 8711)
Core 저장소의 설정과 데이터베이스를 바꾸지 않고 7개 Studio를 등록합니다. 사용자의 Core를 쓰려면 `config/orchestrator.local.json`에서 `core_home`과 `port`를 바꿉니다.

## ADR-4. 의존성 단계마다 Core workflow 하나
단계 사이에서 결과물을 검사하고, 통과한 것만 정확한 artifact ID로 넘깁니다. 한 workflow로 하면 같은 타입의 결과물이 여럿일 때 고를 수 없고, 검사 전에 후속 작업이 시작됩니다.
대가: Core 대시보드에는 workflow 실행이 여러 개로 보입니다.

## ADR-5. `data` 타입은 자동 연결하지 않는다
아무 JSON 파일이나 일치하므로 조용히 틀린 입력이 전달됩니다. 명시한 bridge만 허용합니다.

## ADR-6. 기본 의도 분석은 키워드 방식
무료이고 재현 가능합니다. 한계가 크므로 `--provider claude`를 선택할 수 있습니다.

## ADR-7. 역할 Agent는 Claude Code sub-agent 정의
별도 Agent 런타임을 만들지 않습니다. 요청서의 14개 역할 중 판단이 뚜렷이 다른 5개만 정의했습니다.
