# Capability Matrix

200개. Registry 조회 결과이며, "등록됨"은 "실행해 확인함"이 아닙니다. 실행해 확인한 것은 `../STATUS.md`를 보십시오.

## art-studio

| capability | status | side effects | 입력 역할(타입) | 산출물 |
|---|---|---|---|---|
| art.export_asset | implemented | workspace_write | model(model_3d,blender_file,rig,animation) | model_3d |
| art.generate_animation | implemented | workspace_write | model(model_3d,blender_file,rig,animation) | animation |
| art.generate_asset | implemented | workspace_write |  | model_3d, blender_file, texture, sprite_sheet, preview_image, qa_report |
| art.generate_model | implemented | workspace_write |  | model_3d, blender_file, texture, preview_image, qa_report |
| art.generate_sprite | implemented | workspace_write |  | sprite_sheet, preview_image, qa_report |
| art.generate_spritesheet | implemented | workspace_write | model(model_3d,blender_file,rig,animation) | sprite_sheet, preview_image |
| art.rig_model | implemented | workspace_write | model(model_3d,blender_file,rig,animation) | rig |
| art.validate_asset | implemented | read_only | model(model_3d,blender_file,rig,animation) | qa_report |

## audio-studio

| capability | status | side effects | 입력 역할(타입) | 산출물 |
|---|---|---|---|---|
| audio.analyze | implemented | read_only | source(audio) |  |
| audio.analyze_frequency | implemented | read_only | source(audio) |  |
| audio.analyze_loudness | implemented | read_only | source(audio) |  |
| audio.analyze_requirements | implemented | read_only | spec(audio-studio.audio_specification) |  |
| audio.compare_candidates | implemented | read_only | candidates(audio) |  |
| audio.configure_unity_mixer | implemented | workspace_write | build(audio-studio.build) | audio-studio.build, audio-studio.event_manifest |
| audio.convert | implemented | workspace_write | source(audio) | audio |
| audio.create_event | implemented | workspace_write | build(audio-studio.build) | audio-studio.build, audio-studio.event_manifest |
| audio.create_loop | implemented | workspace_write | source(audio) | audio |
| audio.create_specification | implemented | read_only | design_spec(game_spec,data); design_audio(audio_requirements,data) | audio-studio.audio_specification |
| audio.detect_clipping | implemented | read_only | source(audio) |  |
| audio.find_similar | implemented | read_only | source(audio) |  |
| audio.generate_ambient | implemented | workspace_write |  | audio |
| audio.generate_audio_set | implemented | workspace_write | spec(audio-studio.audio_specification) | audio-studio.build, audio-studio.event_manifest, qa_report, audio, document |
| audio.generate_event_list | implemented | read_only | spec(audio-studio.audio_specification) |  |
| audio.generate_music | implemented | workspace_write |  | audio |
| audio.generate_music_controller | implemented | workspace_write | build(audio-studio.build) | audio-studio.build, audio-studio.event_manifest |
| audio.generate_procedural | implemented | workspace_write |  | audio |
| audio.generate_sound_effect | partial | workspace_write |  | audio |
| audio.generate_unity_package | implemented | workspace_write | build(audio-studio.build) | unity_package, data |
| audio.generate_unreal_package | implemented | workspace_write | build(audio-studio.build) | data |
| audio.generate_variations | implemented | workspace_write | source(audio) | audio |
| audio.generate_voice | implemented | workspace_write |  | audio |
| audio.get_license_report | implemented | read_only | build(audio-studio.build) |  |
| audio.integrate_assets | partial | workspace_write | build(audio-studio.build) | data |
| audio.layer | implemented | workspace_write | layers(audio) | audio |
| audio.list_options | implemented | read_only |  |  |
| audio.map_animation | implemented | read_only | clip(data,animation) |  |
| audio.normalize | implemented | workspace_write | source(audio) | audio |
| audio.plan_level | implemented | read_only | map(data,level) |  |
| audio.process | implemented | workspace_write | source(audio) | audio |
| audio.repair | implemented | workspace_write | source(audio) | audio |
| audio.route_request | implemented | read_only |  |  |
| audio.run_performance_test | partial | workspace_write | build(audio-studio.build) |  |
| audio.search_library | implemented | read_only |  |  |
| audio.search_references | implemented | read_only |  |  |
| audio.validate_asset | implemented | read_only | source(audio) | qa_report |
| audio.validate_loop | implemented | read_only | source(audio) |  |
| audio.validate_package | implemented | read_only | build(audio-studio.build) | qa_report |

## core

| capability | status | side effects | 입력 역할(타입) | 산출물 |
|---|---|---|---|---|
| core.check_artifacts | implemented | read_only | input() |  |
| core.compose_document | implemented | workspace_write | source() | data, game_specification, level_specification, document |

## design-studio

| capability | status | side effects | 입력 역할(타입) | 산출물 |
|---|---|---|---|---|
| design.add_hypothesis | implemented | workspace_write |  |  |
| design.analyze_change_impact | implemented | read_only |  |  |
| design.analyze_design_risks | implemented | read_only |  |  |
| design.analyze_playtest | implemented | workspace_write |  |  |
| design.analyze_sensitivity | implemented | workspace_write |  | balance_data |
| design.build_prototype | pending | workspace_write |  |  |
| design.combine_mechanics | implemented | read_only |  |  |
| design.compare_design_versions | implemented | read_only |  |  |
| design.compare_game_ideas | implemented | read_only |  |  |
| design.create_game_spec | implemented | workspace_write |  | balance_data, data, design-studio.asset_requirements, design-studio.audio_requirements, design-studio.development_requirements, design-studio.game_design, design-studio.marketing_brief, design-studio.system_graph, design-studio.ui_requirements, document, game_design_document, game_specification, level_specification |
| design.create_prototype_spec | implemented | workspace_write |  | prototype |
| design.design_game_system | implemented | external_or_destructive |  |  |
| design.develop_game_concept | implemented | external_or_destructive |  |  |
| design.estimate_development_scope | implemented | read_only |  |  |
| design.evaluate_game_idea | implemented | read_only |  |  |
| design.find_compatible_mechanics | implemented | read_only |  |  |
| design.generate_acceptance_criteria | implemented | read_only |  |  |
| design.generate_asset_requirements | implemented | read_only |  |  |
| design.generate_audio_requirements | implemented | read_only |  |  |
| design.generate_core_loop | implemented | external_or_destructive |  |  |
| design.generate_development_requirements | implemented | read_only |  |  |
| design.generate_economy | implemented | external_or_destructive |  |  |
| design.generate_feature_backlog | implemented | read_only |  |  |
| design.generate_game_ideas | implemented | external_or_destructive |  |  |
| design.generate_gdd | implemented | workspace_write |  | balance_data, data, design-studio.asset_requirements, design-studio.audio_requirements, design-studio.development_requirements, design-studio.game_design, design-studio.marketing_brief, design-studio.system_graph, design-studio.ui_requirements, document, game_design_document, game_specification, level_specification |
| design.generate_level_requirements | implemented | read_only |  |  |
| design.generate_mvp | implemented | read_only |  |  |
| design.generate_progression | implemented | external_or_destructive |  |  |
| design.generate_ui_requirements | implemented | read_only |  |  |
| design.get_decision_history | implemented | read_only |  |  |
| design.get_design_pattern | implemented | read_only |  |  |
| design.get_design_project | implemented | read_only |  |  |
| design.get_design_version | implemented | read_only |  |  |
| design.get_market_evidence | implemented | read_only |  |  |
| design.get_mechanic_details | implemented | read_only |  |  |
| design.get_simulation_results | implemented | read_only |  |  |
| design.interpret_playtest | implemented | external_or_destructive |  |  |
| design.optimize_balance | implemented | workspace_write |  | balance_data |
| design.propose_design_change | implemented | external_or_destructive |  |  |
| design.register_playtest | implemented | workspace_write |  |  |
| design.request_prototype | implemented | external_or_destructive |  |  |
| design.review_game_design | implemented | external_or_destructive |  |  |
| design.revise_design | implemented | workspace_write |  |  |
| design.run_design_debate | implemented | external_or_destructive |  |  |
| design.search_design_knowledge | implemented | read_only |  |  |
| design.search_mechanics | implemented | read_only |  |  |
| design.simulate_builds | implemented | workspace_write |  | balance_data |
| design.simulate_combat | implemented | workspace_write |  | balance_data |
| design.simulate_economy | implemented | workspace_write |  | balance_data |
| design.simulate_growth | implemented | workspace_write |  | balance_data |
| design.simulate_probability | implemented | workspace_write |  | balance_data |

## development-studio

| capability | status | side effects | 입력 역할(타입) | 산출물 |
|---|---|---|---|---|
| development.add_knowledge | implemented | workspace_write |  |  |
| development.analyze_change_impact | implemented | read_only |  |  |
| development.analyze_compile_errors | implemented | read_only |  |  |
| development.analyze_game_project | implemented | read_only |  |  |
| development.analyze_game_spec | implemented | read_only | spec(game_specification) |  |
| development.analyze_performance | implemented | workspace_write |  |  |
| development.assemble_scene | implemented | workspace_write | spec(game_specification) |  |
| development.build_game | implemented | workspace_write |  | build |
| development.build_prototype | implemented | external_or_destructive | spec(game_specification); level(map_data) | prototype, source_code, build |
| development.check_module_compatibility | implemented | read_only |  |  |
| development.clean_project | implemented | workspace_write |  |  |
| development.compile_project | implemented | workspace_write |  |  |
| development.create_from_starter_kit | implemented | workspace_write |  |  |
| development.create_game_project | implemented | workspace_write |  |  |
| development.create_implementation_plan | implemented | read_only | spec(game_specification) |  |
| development.create_multiplayer_game | pending | workspace_write |  |  |
| development.create_scene | implemented | workspace_write | spec(game_specification) |  |
| development.generate_optimization_report | implemented | read_only |  |  |
| development.generate_technical_design | implemented | workspace_write | spec(game_specification) | document, data |
| development.get_build_artifact | implemented | read_only |  |  |
| development.get_build_status | implemented | read_only |  |  |
| development.get_development_pattern | implemented | read_only |  |  |
| development.get_engine_logs | implemented | read_only |  |  |
| development.get_engine_status | implemented | read_only |  |  |
| development.get_framework_module | implemented | read_only |  |  |
| development.get_project_dependencies | implemented | read_only |  |  |
| development.get_project_status | implemented | read_only |  |  |
| development.get_project_structure | implemented | read_only |  |  |
| development.get_scene_structure | implemented | workspace_write |  |  |
| development.get_test_results | implemented | read_only |  |  |
| development.implement_feature | implemented | external_or_destructive | feature() | source_code |
| development.implement_game_system | implemented | external_or_destructive | spec(game_specification) | source_code |
| development.implement_unreal_feature | pending | workspace_write |  |  |
| development.import_asset | implemented | workspace_write |  |  |
| development.install_framework_module | implemented | workspace_write |  |  |
| development.integrate_asset | implemented | workspace_write | artifact() | unity_prefab |
| development.integrate_feature | implemented | workspace_write |  |  |
| development.integrate_level | implemented | workspace_write | level(map_data) | unity_scene |
| development.list_module_candidates | implemented | read_only |  |  |
| development.list_starter_kits | implemented | read_only |  |  |
| development.publish_to_store | pending | workspace_write |  |  |
| development.register_module_candidate | implemented | workspace_write |  |  |
| development.run_code_review | implemented | read_only |  |  |
| development.run_game | implemented | workspace_write |  |  |
| development.run_tests | implemented | workspace_write |  |  |
| development.search_code | implemented | read_only |  |  |
| development.search_development_knowledge | implemented | read_only |  |  |
| development.search_framework_modules | implemented | read_only |  |  |
| development.search_troubleshooting | implemented | read_only |  |  |
| development.search_verified_code | implemented | read_only |  |  |
| development.validate_build | implemented | workspace_write |  |  |
| development.validate_module_candidate | implemented | workspace_write |  |  |
| development.verify_framework | implemented | workspace_write |  |  |

## research-lab

| capability | status | side effects | 입력 역할(타입) | 산출물 |
|---|---|---|---|---|
| research.analyze_genre | implemented | read_only |  | research_data |
| research.analyze_market | implemented | read_only |  | research_data |
| research.analyze_mechanics | implemented | read_only |  | research_data |
| research.compare_games | implemented | read_only |  | research_data |
| research.find_opportunities | implemented | read_only |  | research_data |
| research.generate_report | pending | workspace_write |  | market_research_report |
| research.get_game_details | implemented | read_only |  | research_data |
| research.search_games | implemented | read_only |  | research_data |

## ui-studio

| capability | status | side effects | 입력 역할(타입) | 산출물 |
|---|---|---|---|---|
| ui.analyze_information_hierarchy | implemented | read_only | ui_spec(ui-studio.ui_spec) | ui-studio.result |
| ui.analyze_ui_performance | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | ui-studio.performance, ui-studio.result |
| ui.bind_ui_data | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | ui-studio.data_contract, ui-studio.result |
| ui.capture_ui_screenshot | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | image, ui-studio.result |
| ui.compare_ui_candidates | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | image, ui-studio.result |
| ui.create_design_system | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | ui-studio.design_system, ui-studio.result |
| ui.create_ui_specification | implemented | workspace_write | game_spec(game_specification) | ui-studio.result, ui-studio.ui_spec |
| ui.evaluate_user_flow | implemented | read_only | ui_spec(ui-studio.ui_spec) | ui-studio.result |
| ui.export_design_file | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | document, ui-studio.design_tokens, ui-studio.result |
| ui.generate_design_tokens | implemented | workspace_write |  | ui-studio.design_tokens, ui-studio.result |
| ui.generate_icon_set | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | image, ui-studio.icon_set, ui-studio.result |
| ui.generate_ui_asset | implemented | workspace_write |  | image, ui-studio.asset_set, ui-studio.result |
| ui.generate_ui_mockup | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | image, ui-studio.result |
| ui.generate_ui_toolkit_screen | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | ui-studio.result, ui-studio.uxml |
| ui.generate_unity_ui | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | ui-studio.result, ui-studio.unity_bundle |
| ui.generate_unreal_widget | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | ui-studio.result, ui-studio.umg_document |
| ui.generate_user_flow | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | ui-studio.result, ui-studio.user_flow |
| ui.generate_wireframe | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | ui-studio.result, ui-studio.wireframes |
| ui.get_ui_patterns | implemented | read_only |  | ui-studio.result |
| ui.integrate_ui_screen | implemented | project_modification | ui_spec(ui-studio.ui_spec) | ui-studio.result |
| ui.repair_ui | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | qa_report, ui-studio.result, ui-studio.ui_spec |
| ui.search_ui_components | implemented | read_only |  | ui-studio.result |
| ui.search_ui_references | implemented | read_only |  | ui-studio.result |
| ui.validate_ui_layout | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | qa_report, ui-studio.result |
| ui.validate_ui_localization | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | qa_report, ui-studio.result |
| ui.validate_ui_style | implemented | read_only | ui_spec(ui-studio.ui_spec) | ui-studio.result |
| ui.write_studio_request | implemented | workspace_write | ui_spec(ui-studio.ui_spec) | ui-studio.request, ui-studio.result |

## world-studio

| capability | status | side effects | 입력 역할(타입) | 산출물 |
|---|---|---|---|---|
| world.create_level_spec | implemented | workspace_write |  | level_specification |
| world.export_scene | partial | workspace_write | map() | model_3d |
| world.generate_dungeon | implemented | workspace_write | design(game_specification,level_specification,game_design_document); asset() | level_specification, preview_image, qa_report |
| world.generate_graybox | implemented | workspace_write | design(game_specification,level_specification,game_design_document); asset() | level_specification, preview_image, qa_report |
| world.generate_map | implemented | workspace_write | design(game_specification,level_specification,game_design_document); asset() | level_specification, preview_image, qa_report |
| world.generate_terrain | implemented | workspace_write | design(game_specification,level_specification,game_design_document); asset() | terrain, preview_image, qa_report |
| world.generate_tilemap | implemented | workspace_write | design(game_specification,level_specification,game_design_document); asset() | tilemap, preview_image, qa_report |
| world.generate_voxel_world | implemented | workspace_write | design(game_specification,level_specification,game_design_document); asset() | voxel_world, preview_image, qa_report |
| world.place_assets | implemented | workspace_write | map() | level_specification, preview_image, qa_report |
| world.repair_map | implemented | workspace_write | map() | level_specification, preview_image, qa_report |
| world.run_playtest | implemented | read_only | map() | qa_report |
| world.validate_map | implemented | read_only | map() | qa_report |
