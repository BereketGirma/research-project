# Cross-task failure analysis

Cases are selected mechanically by lowest mean Recall@10 across methods, then lowest mean RR. Explanations are explicitly hypotheses, not verified causes.

## edit2ripple

### `117ee2d955a751ce27afa1e9`

- Repository: `etcd-io/etcd`
- Given/anchor files: `server/features/etcd_features.go`
- Query summary: KEP-4578: migrate experimental-initial-corrupt-check flag to feature gate. Please read https://github.com/etcd-io/etcd/blob/main/CONTRIBUTING.md#contribution-flow. migrating experimental-initial-corrupt-check flag to fe…
- Gold files: `server/etcdmain/help.go`
- BM25 top results: `server/embed/config_test.go, server/etcdmain/config_test.go, pkg/featuregate/feature_gate.go, server/embed/config.go, pkg/featuregate/feature_gate_test.go, server/config/config.go, tests/e2e/failover_test.go, Documentation/contributor-guide/features.md, CHANGELOG/CHANGELOG-4.0.md, server/etcdserver/api/v3rpc/health.go`
- Semantic top results: `server/etcdmain/config_test.go, server/etcdserver/api/v2error/error.go, tests/robustness/validate/patch_history.go, tests/robustness/scenarios.go, tests/robustness/watch.go, server/etcdserver/apply/corrupt.go, api/etcdserverpb/raft_internal_stringer_test.go, tests/e2e/etcd_release_upgrade_test.go, pkg/featuregate/feature_gate.go, tests/integration/corrupt_test.go`
- Hybrid RRF top results: `server/etcdmain/config_test.go, pkg/featuregate/feature_gate.go, server/embed/config_test.go, server/etcdserver/api/v2error/error.go, tests/robustness/validate/patch_history.go, server/embed/config.go, tests/robustness/scenarios.go, pkg/featuregate/feature_gate_test.go, tests/robustness/watch.go, server/config/config.go`
- **Possible explanation:** Possible indirect ripple or cross-module relationship not expressed strongly in the anchored edit.

### `262ecc80fa3618111feb4987`

- Repository: `huggingface/transformers`
- Given/anchor files: `src/transformers/cli/serving/model_manager.py`
- Query summary: Multimodal serve support Multimodal serve support (#45220) * add audio and video * multimodal in chat and response api * fix ! * remove file * style * let's have this here for now * qwen omni works also * more coverage …
- Gold files: `src/transformers/cli/serving/chat_completion.py`
- BM25 top results: `src/transformers/cli/serving/transcription.py, src/transformers/cli/serving/utils.py, src/transformers/dynamic_module_utils.py, tests/test_pipeline_mixin.py, examples/pytorch/speech-recognition/run_speech_recognition_seq2seq.py, src/transformers/pipelines/__init__.py, src/transformers/models/auto/auto_factory.py, examples/pytorch/contrastive-image-text/run_clip.py, src/transformers/cli/serving/server.py, src/transformers/safetensors_conversion.py`
- Semantic top results: `tests/models/qwen2_5_omni/test_processing_qwen2_5_omni.py, tests/models/qwen3_omni_moe/test_processing_qwen3_omni_moe.py, tests/models/qwen2_5_omni/test_modeling_qwen2_5_omni.py, tests/models/qwen2_5_vl/test_modeling_qwen2_5_vl.py, tests/models/qwen3_omni_moe/test_modeling_qwen3_omni_moe.py, tests/models/qwen3_vl/test_processing_qwen3_vl.py, tests/models/qwen3_5/test_modeling_qwen3_5.py, tests/models/internvl/test_modeling_internvl.py, tests/models/qwen2_5_vl/test_processing_qwen2_5_vl.py, tests/models/qwen2_vl/test_processing_qwen2_vl.py`
- Hybrid RRF top results: `src/transformers/cli/serving/transcription.py, tests/models/qwen2_5_omni/test_processing_qwen2_5_omni.py, src/transformers/cli/serving/utils.py, tests/models/qwen3_omni_moe/test_processing_qwen3_omni_moe.py, src/transformers/dynamic_module_utils.py, tests/models/qwen2_5_omni/test_modeling_qwen2_5_omni.py, tests/models/qwen2_5_vl/test_modeling_qwen2_5_vl.py, tests/test_pipeline_mixin.py, examples/pytorch/speech-recognition/run_speech_recognition_seq2seq.py, tests/models/qwen3_omni_moe/test_modeling_qwen3_omni_moe.py`
- **Possible explanation:** Possible indirect ripple or cross-module relationship not expressed strongly in the anchored edit.

### `269e3e34c64f7e5d74b5fefd`

- Repository: `clap-rs/clap`
- Given/anchor files: `clap_builder/src/output/help_template.rs`
- Query summary: Quote empty default values in help output ## Summary - quote empty default values in help output so they render as `""` instead of an empty token - keep existing behavior for whitespace-containing values - add a derive …
- Gold files: `clap_builder/src/util/mod.rs`
- BM25 top results: `clap_builder/src/output/help.rs, clap_builder/src/output/mod.rs, clap_builder/src/output/usage.rs, clap_builder/src/builder/command.rs, clap_builder/src/builder/debug_asserts.rs, tests/builder/cargo.rs, clap_complete/src/aot/shells/fish.rs, clap_builder/src/builder/arg.rs, tests/builder/help_env.rs, clap_mangen/src/lib.rs`
- Semantic top results: `src/_features.rs, tests/builder/help.rs, tests/derive/default_value.rs, tests/builder/opts.rs, clap_builder/src/builder/command.rs, tests/derive/doc_comments_help.rs, tests/builder/possible_values.rs, clap_builder/src/builder/arg.rs, tests/builder/default_vals.rs, tests/derive/flatten.rs`
- Hybrid RRF top results: `clap_builder/src/builder/command.rs, clap_builder/src/builder/arg.rs, clap_builder/src/output/help.rs, src/_features.rs, clap_builder/src/output/mod.rs, tests/builder/help.rs, clap_builder/src/output/usage.rs, tests/derive/default_value.rs, tests/builder/opts.rs, clap_builder/src/builder/debug_asserts.rs`
- **Possible explanation:** Possible indirect ripple or cross-module relationship not expressed strongly in the anchored edit.

## trace2code

### `0f4d4723a06149a5172fed0a`

- Repository: `gin-gonic/gin`
- Given/anchor files: `none`
- Query summary: go test ./. $ go test ./. FAIL github.com/gin-gonic/gin [build failed] FAIL # github.com/gin-gonic/gin [github.com/gin-gonic/gin.test] ./context_test.go:1644:21: undefined: MIMEPROTOBUF go_test_package local_test_reprod…
- Gold files: `context.go`
- BM25 top results: `CHANGELOG.md, README.md, doc.go, ginS/README.md, .github/ISSUE_TEMPLATE/config.yml, docs/doc.md, gin_test.go, utils_test.go, go.mod, context_test.go`
- Semantic top results: `ginS/gins.go, context_test.go, ginS/README.md, doc.go, version.go, .github/ISSUE_TEMPLATE/config.yml, gin.go, errors.go, examples/README.md, debug.go`
- Hybrid RRF top results: `doc.go, ginS/README.md, .github/ISSUE_TEMPLATE/config.yml, context_test.go, CHANGELOG.md, ginS/gins.go, README.md, version.go, docs/doc.md, gin.go`
- **Possible explanation:** Possible trace-to-implementation vocabulary gap or a generic failure surface that does not name the root-cause file.

### `1132f037ebb462f13652adff`

- Repository: `tokio-rs/tokio`
- Given/anchor files: `none`
- Query summary: cargo test --features full,test-util -p tokio --test sync_mpsc $ cargo test --features full,test-util -p tokio --test sync_mpsc ... ... ok test test_rx_unbounded_is_closed_when_there_are_no_senders_and_there_are_message…
- Gold files: `tokio/src/sync/mpsc/block.rs`
- BM25 top results: `tokio-util/tests/io_stream_reader.rs, tokio/tests/io_buf_writer.rs, tokio-test/Cargo.toml, tokio-util/Cargo.toml, tokio/src/sync/tests/semaphore_batch.rs, tokio/tests/sync_watch.rs, tokio/Cargo.toml, tokio/tests/sync_mpsc.rs, tokio/tests/io_buf_reader.rs, tokio/tests/sync_semaphore_owned.rs`
- Semantic top results: `tokio/tests/sync_mpsc.rs, tokio/src/sync/mpsc/bounded.rs, tokio/tests/sync_mpsc_weak.rs, tokio/src/sync/mpsc/unbounded.rs, tokio-util/tests/mpsc.rs, tokio/tests/sync_oneshot.rs, tokio-util/tests/length_delimited.rs, tokio/src/sync/mpsc/error.rs, tests-integration/Cargo.toml, tokio/src/sync/tests/semaphore_batch.rs`
- Hybrid RRF top results: `tokio/tests/sync_mpsc.rs, tokio/src/sync/tests/semaphore_batch.rs, tokio-util/tests/io_stream_reader.rs, tokio/src/sync/mpsc/bounded.rs, tokio/tests/io_buf_writer.rs, tokio-test/Cargo.toml, tokio/tests/sync_mpsc_weak.rs, tokio-util/Cargo.toml, tokio/src/sync/mpsc/unbounded.rs, tokio-util/tests/mpsc.rs`
- **Possible explanation:** Possible trace-to-implementation vocabulary gap or a generic failure surface that does not name the root-cause file.

### `118b720b3e60d4c6679b9ec0`

- Repository: `tokio-rs/tokio`
- Given/anchor files: `none`
- Query summary: cargo test --features full,test-util -p tokio --test sync_mpsc $ cargo test --features full,test-util -p tokio --test sync_mpsc ... _is_called_before_dropping_sender ... ok test test_rx_unbounded_is_empty_all_senders_ar…
- Gold files: `tokio/src/sync/mpsc/chan.rs`
- BM25 top results: `tokio-util/tests/io_stream_reader.rs, tokio/tests/io_buf_writer.rs, tokio-util/Cargo.toml, tokio/tests/sync_watch.rs, tokio-test/Cargo.toml, tokio/tests/io_buf_reader.rs, tokio/tests/sync_broadcast.rs, tokio/tests/sync_mpsc.rs, tokio-stream/Cargo.toml, tokio/tests/macros_select.rs`
- Semantic top results: `tokio/tests/sync_mpsc.rs, tokio/tests/sync_mpsc_weak.rs, tokio/src/sync/mpsc/bounded.rs, tokio/src/sync/mpsc/unbounded.rs, tokio-util/tests/mpsc.rs, tokio/src/sync/mpsc/error.rs, tokio-util/tests/length_delimited.rs, tokio/tests/sync_broadcast.rs, tokio/tests/sync_broadcast_weak.rs, tokio-stream/src/wrappers/mpsc_bounded.rs`
- Hybrid RRF top results: `tokio/tests/sync_mpsc.rs, tokio/tests/sync_broadcast.rs, tokio-util/tests/io_stream_reader.rs, tokio/tests/io_buf_writer.rs, tokio/tests/sync_mpsc_weak.rs, tokio-util/Cargo.toml, tokio/src/sync/mpsc/bounded.rs, tokio/src/sync/mpsc/unbounded.rs, tokio/tests/sync_watch.rs, tokio-test/Cargo.toml`
- **Possible explanation:** Possible trace-to-implementation vocabulary gap or a generic failure surface that does not name the root-cause file.

## code2test

### `15959167576a87987d8f9f1f`

- Repository: `etcd-io/etcd`
- Given/anchor files: `none`
- Query summary: cache: Support WithProgressNotify() for cache watch Added support for WithProgressNotify() for cache watch with default interval as 10 minutes Used AI for writing unit tests which I modified and cleaned up. Part of #193…
- Gold files: `cache/cache_test.go, cache/demux_test.go, tests/integration/cache_test.go`
- BM25 top results: `.github/PULL_REQUEST_TEMPLATE.md, CONTRIBUTING.md, Documentation/contributor-guide/triage_issues.md, Documentation/contributor-guide/prow_jobs.md, GOVERNANCE.md, Documentation/contributor-guide/triage_prs.md, Documentation/contributor-guide/release.md, Documentation/contributor-guide/dependency_management.md, README.md, .github/ISSUE_TEMPLATE/bug-report.yml`
- Semantic top results: `.github/PULL_REQUEST_TEMPLATE.md, tests/robustness/coverage/patches/kubernetes/0003-Add-1m-timeout-to-Watch-to-ensure-Spans-are-exported.patch, tests/robustness/coverage/patches/kubernetes/0004-Configure-cmd-tests.patch, cache/progress_requestor_test.go, tests/robustness/coverage/README.md, cache/progress_requestor.go, CHANGELOG/CHANGELOG-3.6.md, CHANGELOG/CHANGELOG-3.5.md, CHANGELOG/CHANGELOG-3.4.md, tests/robustness/traffic/kubernetes.go`
- Hybrid RRF top results: `.github/PULL_REQUEST_TEMPLATE.md, CONTRIBUTING.md, tests/robustness/coverage/patches/kubernetes/0003-Add-1m-timeout-to-Watch-to-ensure-Spans-are-exported.patch, Documentation/contributor-guide/triage_issues.md, tests/robustness/coverage/patches/kubernetes/0004-Configure-cmd-tests.patch, Documentation/contributor-guide/prow_jobs.md, cache/progress_requestor_test.go, GOVERNANCE.md, tests/robustness/coverage/README.md, Documentation/contributor-guide/triage_prs.md`
- **Possible explanation:** Possible implementation-to-test naming or directory-structure gap; test targets may describe behavior differently from the change summary.

### `176cf95c04cde79a4e1ef372`

- Repository: `vitejs/vite`
- Given/anchor files: `none`
- Query summary: fix(build): emptyOutDir should happen for watch rebuilds Rollup seems to run `options` hook for rebuilds, but Rolldown doesn't seem to. fixes #22205 refs https://github.com/rolldown/rolldown/pull/9053 5 implementation f…
- Gold files: `playground/assets/__tests__/assets.spec.ts`
- BM25 top results: `packages/vite/src/node/build.ts, playground/environment-react-ssr/vite.config.ts, packages/vite/src/node/plugins/prepareOutDir.ts, packages/vite/src/node/plugins/workerImportMetaUrl.ts, packages/vite/src/node/server/index.ts, packages/vite/src/node/watch.ts, packages/vite/src/node/__tests__/config.spec.ts, packages/vite/src/node/utils.ts, packages/plugin-legacy/CHANGELOG.md, playground/legacy/vite.config-watch.js`
- Semantic top results: `packages/vite/rolldown.config.ts, packages/vite/src/node/build.ts, packages/vite/src/node/server/environments/fullBundleEnvironment.ts, packages/vite/src/node/server/pluginContainer.ts, packages/vite/src/node/__tests__/build.spec.ts, playground/vitestSetup.ts, packages/vite/src/node/__tests__/plugins/modulePreloadPolyfill/modulePreloadPolyfill.spec.ts, packages/vite/src/node/config.ts, packages/vite/src/node/__tests__/config.spec.ts, packages/vite/src/node/plugins/worker.ts`
- Hybrid RRF top results: `packages/vite/src/node/build.ts, packages/vite/src/node/__tests__/config.spec.ts, packages/vite/rolldown.config.ts, playground/environment-react-ssr/vite.config.ts, packages/vite/src/node/plugins/prepareOutDir.ts, packages/vite/src/node/server/environments/fullBundleEnvironment.ts, packages/vite/src/node/plugins/workerImportMetaUrl.ts, packages/vite/src/node/server/pluginContainer.ts, packages/vite/src/node/__tests__/build.spec.ts, packages/vite/src/node/server/index.ts`
- **Possible explanation:** Possible implementation-to-test naming or directory-structure gap; test targets may describe behavior differently from the change summary.

### `210933147c231644eeebdaae`

- Repository: `huggingface/diffusers`
- Given/anchor files: `none`
- Query summary: fix(freeu): run FFT in float32 for float16 inputs to avoid ComplexHalf ## What does this PR do? Closes #12504. `fourier_filter` (the FFT helper used by `enable_freeu`) already upcasts `bfloat16` inputs to `float32` befo…
- Gold files: `tests/others/test_utils.py`
- BM25 top results: `src/diffusers/utils/torch_utils.py, examples/dreambooth/train_dreambooth_flux.py, examples/dreambooth/train_dreambooth_lora_flux.py, src/diffusers/models/autoencoders/autoencoder_vidtok.py, examples/dreambooth/train_dreambooth_lora_flux_kontext.py, src/diffusers/models/modeling_flax_utils.py, examples/instruct_pix2pix/train_instruct_pix2pix_sdxl.py, src/diffusers/pipelines/free_init_utils.py, src/diffusers/pipelines/pipeline_utils.py, src/diffusers/models/transformers/t5_film_transformer.py`
- Semantic top results: `examples/dreambooth/train_dreambooth_lora_flux_kontext.py, examples/dreambooth/train_dreambooth_lora_flux.py, examples/dreambooth/train_dreambooth_flux.py, src/diffusers/quantizers/bitsandbytes/bnb_quantizer.py, src/diffusers/modular_pipelines/modular_pipeline.py, tests/models/unets/test_models_unet_1d.py, tests/lora/utils.py, examples/consistency_distillation/train_lcm_distill_sd_wds.py, examples/consistency_distillation/train_lcm_distill_sdxl_wds.py, tests/quantization/bnb/test_mixed_int8.py`
- Hybrid RRF top results: `examples/dreambooth/train_dreambooth_flux.py, examples/dreambooth/train_dreambooth_lora_flux.py, examples/dreambooth/train_dreambooth_lora_flux_kontext.py, src/diffusers/utils/torch_utils.py, src/diffusers/models/autoencoders/autoencoder_vidtok.py, src/diffusers/quantizers/bitsandbytes/bnb_quantizer.py, src/diffusers/modular_pipelines/modular_pipeline.py, src/diffusers/models/modeling_flax_utils.py, tests/models/unets/test_models_unet_1d.py, examples/instruct_pix2pix/train_instruct_pix2pix_sdxl.py`
- **Possible explanation:** Possible implementation-to-test naming or directory-structure gap; test targets may describe behavior differently from the change summary.

## Recurring candidate failure patterns

- **edit2ripple:** indirect or cross-module impact can be weakly represented in the anchor diff.
- **trace2code:** the observed failure location can differ from the root-cause implementation location, especially when traces are generic or dominated by test frames.
- **code2test:** implementation descriptions and regression-test paths can use different naming and directory conventions; large repositories also create many plausible test distractors.
- **Across tasks:** broad signals, multiple gold files, and file-level targets represented by only a few relevant chunks can reduce both recall and early rank.

These categories are supported by the selected examples as plausible recurring descriptions; confirming causal mechanisms would require targeted query/document ablations or dependency-aware analysis.
