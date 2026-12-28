# Integration Gap Analysis

실제 실행에서 확인한 것만 적습니다. 우회는 `config/bridges.json`에 있습니다. 근본 해결은 해당 Studio의 몫이며, 이 저장소는 다른 Studio를 고치지 않았습니다.

| # | 연결 | 문제 | 확인 방법 | 현재 처리 | 권장 수정 |
|---|---|---|---|---|---|
| 1 | Design → Development | Dev는 입력 `spec`을 `game_specification`으로 선언하지만 Design의 `design_spec.json`(schema_version 1.x)만 읽음 | `BAD_SPEC`으로 실제 실패 | 파일 경로를 입력으로 전달 | Dev가 선언 타입을 `design-studio.game_design`으로 바꾸거나 공통 `game_spec`을 읽기 |
| 2 | Design → Audio | Audio의 `design_spec` 타입 `game_spec`은 Core에 없고, 대안 `data`는 아무 JSON이나 받음 | 타입 비교 | 내용을 입력으로 전달 | `game_specification`을 받기 |
| 3 | Design → Audio | `audio_requirements` ≠ `design-studio.audio_requirements` | 타입 비교 | 내용을 입력으로 전달 | 타입 이름 통일 |
| 4 | Audio manifest | `audio.create_specification`의 `brief`가 필수인데 `input_schema.required`에 없음 | `brief: Field required`로 실제 실패 | 명세의 pitch를 전달 | manifest에 required 표시 |
| 5 | Core | workflow 검증이 artifact 타입을 보지 않아 실행 중에야 실패 | Core 코드 확인 | 계획 단계에서 검사 | Core `validate`에 타입 검사 추가 |
| 6 | Core 설정 | Development, UI, Audio가 Core의 `config/studios.yaml`에 없음 | 파일 확인 | 자체 Core 홈에 등록 | 사용자가 Core에도 등록 |
| 7 | QA | 폴더가 비어 있음 | 파일 확인 | `qa` 작업은 blocked | QA Studio 구현 |
| 8 | Marketing | 작성 중, manifest 없음 | 파일 확인 | `marketing` 작업은 blocked | Core 형식 manifest |

1~3은 2026-12-28의 manifest 기준입니다. Studio가 타입을 맞추면 `bridges.json`의 항목을 지우십시오.
