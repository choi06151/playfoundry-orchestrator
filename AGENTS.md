# 이 저장소에서 일하는 에이전트에게

## 지킬 것
1. 다른 Studio와 Core의 폴더는 읽기만 한다.
2. `operator.token`을 읽지 않고, 승인과 예산 변경을 우회하지 않는다.
3. 실행하지 않은 것을 완료나 확인됨으로 쓰지 않는다. 확인 범위가 바뀌면 `Docs/STATUS.md`를 고친다.
4. Core가 이미 하는 일(Job, Workflow, Artifact, 승인)을 다시 만들지 않는다.

## 게임 요청을 처리하는 순서
1. `game-master server start`
2. `game-master plan --request "..." [--spec game_spec.json]` — 가정(`assumptions`)과 blocked 작업을 사용자에게 알린다.
3. 큰 결정이면 `.claude/agents/`의 역할에게 검토를 맡긴다. 매 요청마다 부르지 않는다.
4. 사용자가 동의하면 `game-master workflow execute --plan ID`
5. `quality.verdict`를 그대로 보고한다. `INCOMPLETE`, `NEEDS_HUMAN_REVIEW`는 완료가 아니다.

## 시험
```bash
PY="../코어 파이프라인/.venv/Scripts/python.exe"
"$PY" -m unittest tests.test_unit
GAMEMASTER_REAL=1 "$PY" -m unittest tests.test_real_core   # 임시 Core 홈, 실제 Design·UI Studio, 유료 호출 없음
```
