# Studio Inventory

2026-12-28에 Studio Core의 Registry에서 조회한 결과입니다. 다시 만들기: `game-master studios health`.
여러 Studio가 조회 당시에도 개발 중이어서(파일이 계속 바뀜) 그 시점의 상태입니다.

| studio_id | version | health | adapter | protocols | 실행 가능 | pending | 승인 필요 | integration | root_path |
|---|---|---|---|---|---|---|---|---|---|
| agents | 0.1.0 | Unknown | agent | native | 0 | 0 | 0 | Registered without capabilities | `-` |
| art-studio | 0.1.0 | Available | art | cli | 8 | 0 | 0 | Connected | `C:\PlayFoundry\AI 애셋 생성 파이프라인` |
| audio-studio | 0.1.0 | Available | cli | cli, mcp, rest | 39 | 0 | 0 | Connected | `C:\PlayFoundry\AI 오디오 파이프라인` |
| core | 0.1.0 | Available | builtin | native | 2 | 0 | 0 | Connected | `-` |
| design-studio | 0.1.0 | Available | cli | cli, mcp, rest | 50 | 1 | 11 | Connected | `C:\PlayFoundry\게임 디자인 파이프라인` |
| development-studio | 0.1.0 | Available | cli | cli, mcp, rest | 50 | 3 | 3 | Connected | `C:\PlayFoundry\게임 개발 파이프라인` |
| research-lab | 0.1.0 | Available | research | python, cli | 7 | 1 | 0 | Connected | `C:\PlayFoundry\시장조사용 파이프라인` |
| ui-studio | 0.1.0 | Available | cli | cli, mcp, rest | 27 | 0 | 1 | Connected | `C:\PlayFoundry\게임 UI 파이프라인` |
| world-studio | 0.1.0 | Available | world | cli | 12 | 0 | 0 | Connected | `C:\PlayFoundry\레벨 디자인 생성용 파이프 라인` |
| qa-studio | - | Unconfigured | - | - | 0 | 0 | 0 | Folder is empty: not implemented | `C:\PlayFoundry\AI QA 파이프라인` |
| marketing-studio | - | Development | - | - | 0 | 0 | 0 | Files present, not registered | `C:\PlayFoundry\AI 마카팅 파이프라인` |

## 산출물 타입

- **art-studio**: animation, blender_file, model_3d, preview_image, qa_report, rig, sprite_sheet, texture
- **audio-studio**: audio, audio-studio.audio_specification, audio-studio.build, audio-studio.event_manifest, data, document, qa_report, unity_package
- **core**: data, document, game_specification, level_specification
- **design-studio**: balance_data, data, design-studio.asset_requirements, design-studio.audio_requirements, design-studio.development_requirements, design-studio.game_design, design-studio.marketing_brief, design-studio.system_graph, design-studio.ui_requirements, document, game_design_document, game_specification, level_specification, prototype
- **development-studio**: build, data, document, prototype, source_code, unity_prefab, unity_scene
- **research-lab**: market_research_report, research_data
- **ui-studio**: document, image, qa_report, ui-studio.asset_set, ui-studio.data_contract, ui-studio.design_system, ui-studio.design_tokens, ui-studio.icon_set, ui-studio.performance, ui-studio.request, ui-studio.result, ui-studio.ui_spec, ui-studio.umg_document, ui-studio.unity_bundle, ui-studio.user_flow, ui-studio.uxml, ui-studio.wireframes
- **world-studio**: level_specification, model_3d, preview_image, qa_report, terrain, tilemap, voxel_world

## 알려진 미구현 기능

- `design.build_prototype`: 시제품은 Claude Code의 ds-prototype-engineer가 만든다. 한 번의 작업 요청으로 자동 제작하는 기능은 없다
- `development.create_multiplayer_game`: 네트워크 모듈이 없다
- `development.implement_unreal_feature`: 자동 구현은 Unity만 지원한다
- `development.publish_to_store`: 외부 배포는 이 Studio가 하지 않는다
- `research.generate_report`: the lab's report generator is not callable yet
