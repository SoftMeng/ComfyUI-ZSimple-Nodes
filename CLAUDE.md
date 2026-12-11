# CLAUDE.md

Project guidance for `ComfyUI-ZSimple-Nodes/`. Root repo guidance lives at `../CLAUDE.md`.

## Project Type

Small ComfyUI custom node plugin — 5 nodes, single-file-per-node, single-responsibility. **Independent subproject**. Personal/utility plugin. License: MIT.

## Hard Constraints

| # | Rule |
|---|------|
| 1 | Subproject root is **read-only by default** for the parent repo; treat own root normally. |
| 2 | Never modify `ComfyUI/` core — sibling, not a dependency. |
| 3 | Code uses **ComfyUI V3 schema** (`comfy_api.latest` / `io.ComfyNode`). |
| 4 | Python 3.10+; `pillow-jxl-plugin` is the **only** optional runtime dep (for `format="jxl"` in `SaveImagePlus`). |
| 5 | Don't run `pip install` at the parent repo root. |
| 6 | Don't delete/rename files or directories under this subproject. |
| 7 | This subdirectory IS the git repo root for `ComfyUI-ZSimple-Nodes` development. Run all `git` commands here, never from the parent `comfy-nodes/` aggregate. |

Full prohibitions → `../docs/constraint/prohibitions.md`.

## Architecture

### Layout

```
__init__.py                  # NODE_CLASS_MAPPINGS + NODE_DISPLAY_NAME_MAPPINGS
model_system_prompt/         # PromptEnhancePlus built-in .md templates (editable)
  ltx25_t2v.md / ltx25_i2v.md / h3_t2v.md / h3_i2v.md
  zimage_t2i.md / krea2_t2i.md / krea2_edit_i2v.md
system_prompt/               # ZSimpleAgent 节点的通用 markdown system prompts
nodes/
  __init__.py                # re-exports the node classes
  _partition_common.py      # _PARTITION_CACHE + locked noise handoff helpers (shared by ZImageTurboProgressive + ZImageUpscalePlus)
  _sigma_presets.py          # _SIGMA_PRESETS_BY_NAME + _get_sigma_preset (Z-Image Turbo alpha/bravo preset 集合)
  _sample_common.py          # _stage_sample_with_sigmas + _stage_seed (sample helper, 共用 v2 改后)
  _noise_inverse.py          # Karras-EDM noise inversion (stage 间桥接)
  _save_common.py            # shared helpers (counter scan, metadata)
  _agent_common.py           # agent helpers (_scan_system_prompts / _resolve_system)
  random_number_plus.py      # RandomNumberPlus
  random_number_plus_x.py   # RandomNumberPlusX
  save_image_plus.py         # SaveImagePlus
  save_text_plus.py          # SaveTextPlus
  save_video_plus.py         # SaveVideoPlus
  zimage_turbo_progressive.py # ZImageTurboProgressive
  z_image_upscale_plus.py    # ZImageUpscalePlus (shares _partition_common / _sample_common / _sigma_presets / _noise_inverse)
  ltx_video_turbo_progressive.py # ZLTXVideoTurboProgressive
  prompt_enhance_plus.py     # PromptEnhancePlus
  z_advanced_progressive_sampler.py # ZAdvancedProgressiveSampler (shares _sample_common / _noise_inverse / zimage_turbo_progressive.adjust_latent_size)
tests/
  test_zimage_turbo_progressive.py
  test_ltx_video_turbo_progressive.py
  test_prompt_enhance_plus.py
  test_random_number_plus.py
  test_random_number_plus_x.py
requirements.txt             # only pillow-jxl-plugin (commented)
README.md                    # primary user-facing docs
```

### Registration

Classic V1-style: 5 entries in `NODE_CLASS_MAPPINGS` + display names. Menu: `ZSimple-Nodes` with submenus `image`, `text`, `sampling`.

### Nodes (5 total, all active)

| Class | Menu Path | Purpose |
|---|---|---|
| `RandomNumberPlus` | `ZSimple-Nodes` | Seed generator; outputs `int_out` + `string_out` + `next_int` + `number_out`. |
| `RandomNumberPlusX` | `ZSimple-Nodes` | Seed generator with native control-after-generate step 10 (increment +10 / decrement −10 / random on multiples of 10); outputs `int_out` + `string_out` + `number_out` + `next_int` + `next_string_out` + `next_number_out`. |
| `SaveImagePlus` | `ZSimple-Nodes/image` | Save IMAGE to PNG/JPEG/WebP/JXL with per-format quality + metadata strategy + counter continuation. Outputs `images` / `paths` / `filename_first` / `workflow_json`. |
| `SaveTextPlus` | `ZSimple-Nodes/text` | Save STRING to `.txt`/`.md`/`.json`/`.csv`; counter continuation (same as SaveImagePlus, via `_save_common.resume_counter`); outputs `path` / `byte_count` / `workflow_json`. |
| `ZImageTurboProgressive` | `ZSimple-Nodes/sampling` | 3-stage progressive sampling for Z-Image Turbo. Hardcoded BRAVO/ALPHA sigma presets; `latent_scaling` size chain (fast/quality/none); `intensity` (V2 Adv formula); `creativity_mode` stage2 scramble; per-stage sampler. |
| `ZImageUpscalePlus` | `ZSimple-Nodes/image` | Progressive upscale + final-stage refinement for existing latent using Z-Image Turbo. v2: BRAVO/ALPHA sigma preset selection (`_SIGMA_PRESETS_BY_NAME`, `alpha_3..alpha_10` + `bravo_8`); tiled `upscale_model` integration (requires `vae` input, VAE round-trip + tiled scale with OOM retry); partial denoise final refinement (`denoise` param + `force_full_denoise=False`); per-stage sampling via `_sample_common._stage_sample_with_sigmas`; Karras-EDM `noise_inverse` between stages; shares `_partition_common` locked noise handoff with `ZImageTurboProgressive`. v3: optional `positive?` / `negative?` CONDITIONING inputs (cfg=1.0 keeps them no-op but exposes the hook); `sampler_name` propagated through `_stage_sample_with_sigmas` so DISCARD_PENULTIMATE_SIGMA_SAMPLERS optimization is reachable. `ZImageTurboProgressive._stage_denoise` mirrors the same `sampler_name` pass-through. Inputs: `latent_input` / `model` / `vae?` / `upscale_model?` / `upscale_factor` (1.0-24.0) / `max_step_scale` / `sigma_preset` / `tail_steps_first_upscale` / `tail_steps_last_upscale` / `refinement_model?` / `sampler?` / `scheduler?` / `denoise?` (0.0-1.0) / `positive?` / `negative?` / `seed`. Output: `latent`. |
| `ZLTXVideoTurboProgressive` | `ZSimple-Nodes/sampling` | LTX2.5 AV latent sampler driven by an N-stage `sigmas_pipe`. 12 inputs (`model` / `guider` / `av_latent` / `sampler_obj` / `sigmas_pipe` multiline / `upscale_model` / `guidance_rescale` / `enable_stg` / `enable_modality_guidance` / `stg_blocks` / `modality_scale` / `seed`), 1 output (`latent` NestedTensor). Each sigmas_pipe line = one stage's σ schedule; previous stage output is re-noised (by sampler) and used as clean latent_image for the next. `upscale_model=fast` derives a per-stage scale chain from the number of sigmas_pipe lines (`1=[1.00]`, `2=[0.75,1.00]`, `3=[0.50,0.75,1.00]`, `4=[0.50,0.50,0.75,1.00]`, `5=[0.50,0.50,0.50,0.75,1.00]`, `N>=6=[0.50]*(N-3)+[0.75,1.00]`). Per-stage optimizations: SD3 CFG rescale (`guidance_rescale>0`), STG bundle (`enable_stg`), Modality Guidance bundle (`enable_modality_guidance`). Karras EDM stochastic churn / SD3 resample / SDXL refiner pattern in one node. **Note**: the node consumes `av_latent` directly — no external `vae_video` is required or accepted. |
| `ZAdvancedProgressiveSampler` | `ZSimple-Nodes/sampling` | Generic 3-stage progressive sampling driven by user-supplied σ schedules (`sigmas_pipe` multiline, 3 lines = 3 stages). 11 inputs (`latent_input` / `model` / `positive` / `sigmas_pipe` / `stage1_scale` (0.5) / `stage2_scale` (0.75) / `stage3_scale` (1.0) / `stage1_sampler` / `stage2_sampler` / `stage3_sampler` / `stage_handoff` (`off`/`legacy`) / `cfg` (1.0) / `seed`), 3 outputs (`latent` / `debug_stage1_latent` / `debug_stage2_latent`; debug outputs expose per-stage clean latent for VAE Decode + Save Image inspection).

### Node Specifics

- **RandomNumberPlusX**:
  - 生成后控制用 ComfyUI 原生控件（`control_after_generate=True`），步长由输入规格的 `step=10` 决定 → 递增 +10 / 递减 −10 / 随机落在 10 的倍数。
  - 控件徽标文案固定 `+1`/`-1`（前端硬编码），实际步长看输入框 tooltip。
  - 手动输入的 seed 会被原生 step 语义取整到 10 的倍数；复现任意历史 seed 走外部连线。
  - `next_*` 三个输出恒为 `seed + 1`。

- **SaveImagePlus**:
  - Counter scan runs at `execute()` start; scans target subdir for `<prefix>_*.<ext>`, takes max `_NNNNN + 1`, starts at `_00001` if empty. Each of png/jpeg/webp/jxl counts independently.
  - JPEG EXIF segment hard limit **64KB** — overflow auto-downgrades to `prompt_only`.
  - `webp_lossless=on` ignores `quality`; uses PIL default lossless encoding.
  - Default compression: `quality=92` (JPEG/WebP), `png_compress_level=9`, `jpeg_subsampling=4:4:4`, `webp_method=4`.

- **ZImageTurboProgressive**:
  - Sigma presets (`_SIGMA_PRESETS_BY_NAME`): `alpha_3` … `alpha_10` + `bravo_8` (default when `steps=8`).
  - Stage sizes (`_LATENT_SCALING`): `fast=(0.25, 0.5, 1.0)` / `quality=(0.50, 0.75, 1.00)` / `aggressive=(0.25, 0.75, 1.00)` / `none=(1, 1, 1)`. `stage3` always forced back to input size.
  - `intensity`: `overdose = (intensity - 1) * 0.4` + `bias_level = intensity * 4 - 1`. `intensity=1.0` = no change.
  - `creativity_mode=on`: stage2 geometric scramble + 1-step euler preproc. `seed % 3 == 0` skips preproc.
  - `return_leftover_noise=enable`: stage3 keeps `sigmas3[-1] != 0`, output latent carries residual σ noise.
  - `seed` → stage1; stage2 uses `seed+16`; stage3 uses `seed=696969` derived.
  - **Not thread-safe** (per parent CLAUDE.md: shares `PARTITION_CACHE` model with PowerNodes).
  - Algorithm derived from `ComfyUI-ZImagePowerNodes/nodes/core/zsampler_turbo_core.py` and `zsampler_turbo_X21.py`.

- **ZLTXVideoTurboProgressive**:
  - AV latent sampler driven by an N-stage `sigmas_pipe` (one σ schedule per line). Each stage's output is re-noised by the sampler and fed to the next as clean latent_image, enabling iterative refinement à la Karras EDM stochastic churn / SD3 resample / SDXL refiner.
  - **sigmas_pipe parsing** (`_parse_sigmas_pipe`): each line stripped of `[`/`]` brackets, comma-split to `list[float]`. First σ of each line must be in (0, 1] — `1.0` = full-noise T2V; `<1.0` = V2V denoise strength. Only the LAST line must end at 0.0; intermediate lines may stop at σ>0 for **trajectory segmentation** (Z-Image style). Handoff: if next line's first σ == previous line's last σ (1e-6 tolerance), exact continuation via `noise = current_latent["samples"]` (flow-matching blend identity passes the noisy latent through unchanged); otherwise fresh-noise re-blend (Z-Image `_noise_inverse` approximation; keep jumps ≤ ~0.05). All lines monotonically non-increasing.
  - **Per-stage optimizations** (all gated by dedicated inputs, apply per stage):
    - **A. SD3 CFG rescale** (`guidance_rescale>0`): `_make_rescale_cfg_post_cfg` via `set_model_sampler_post_cfg_function`; only applies when σ > 0.5 (Lin et al. 2024).
    - **B. STG bundle** (`enable_stg=True`): `_make_stg_post_cfg` injected via `set_model_sampler_post_cfg_function`. Pattern from `LTXVSpatioTemporalGuidance` (`nodes_lt.py:940-990`).
    - **C. Modality Guidance bundle** (`enable_modality_guidance=True`): `_make_modality_post_cfg` injected via `set_model_sampler_post_cfg_function`. Pattern from `LTXVModalityGuidance` (`nodes_lt.py:994-1050`).
  - **Thread-safety**: depends on the underlying Guider + sampler.

- **ZAdvancedProgressiveSampler**:
  - User-supplied 3-stage σ via `sigmas_pipe` multiline (same parser as `ZLTXVideoTurboProgressive`). Per-stage `stage{N}_scale` is **absolute** (relative to input latent H/W; default 0.5 / 0.75 / 1.0) + independent `stage{N}_sampler` (default euler). Each stage resizes latent to `target_size=(round(target_h*scale/8)*8, round(target_w*scale/8)*8)` so scale=1.0 restores input size regardless of previous stage shape.
- **Auto trajectory segmentation**: stage i's σ list is silent-prepended with stage i-1's end σ when strictly lower (preserves denoising signal across stages). stage i start σ ≥ prev end σ (img2img / partial denoise / trajectory segmentation) is left intact — sampler internally re-scales noise to the start σ. Default `sigmas_pipe` (each row starts at 1.0) thus each stage prepends 0.0 → 11+12+12 step counts.
  - `stage_handoff=legacy` (default) bridges inter-stage via `_noise_inverse(prev, sigma_target=stages[i+1][0])` when next-stage shape differs (Karras-EDM stochastic churn); `off` passes prev as-is.
  - **Latent contract**: `latent_input["samples"].shape[1]` must equal `model.model.latent_format.latent_channels` (ComfyUI canonical path; helper falls back to `model.latent_format.latent_channels` if `model.model` is missing). Mismatch raises `RuntimeError` listing actual channel count and recommended upstream nodes (`TextEncodeQwenImage21.latent` for Qwen-Image 2.1; `Empty Latent Image` for SDXL/Flux). Hint: `EmptyQwenImageLayeredLatentImage` (16-ch 5D) is for Qwen-Image-Layered only — it will still fail this check.
  - σ validation: 3 lines, each ≥ 2 values, monotonically non-increasing, first σ ∈ (0, 1], last line ends at 0.0. Otherwise `ValueError`.
  - **Not thread-safe** in the same sense as `ZImageTurboProgressive` (no shared `_PARTITION_CACHE`); thread-safety depends on the underlying Guider/sampler.

- **PromptEnhancePlus image handling**:
  - **Gemma4 + image**: hardcodes `<|image><|image|><image|>` in the user turn (mirrors ComfyUI's `TextGenerateLTX2Prompt` at `comfy_extras/nodes_textgen.py:242`). gemma4's `tokenize_with_weights` replaces the 3 placeholders (id=258880) with 1 image embed dict.
  - **Qwen3-VL + image**: leaves the user turn text-only; `qwen35.py` tokenize injects `<|vision_start|><|image_pad|><|vision_end|>` itself. Writing the marker manually would falsely trigger `qwen35.py:744`'s skip_template=True path.
  - **Gemma3 + image**: leaves text-only (gemma3 image-soft support unverified; let upstream decide).
  - **Text-only CLIPs (Z-Image TE / Lumina2 / Qwen3_4B) + image**: `execute()` raises a clear `ValueError` naming the offending class and the fix (load `Qwen2.5-VL-7B-Instruct` or `Qwen-Image-Edit` instead). These tokenizers silently drop `image=` kwarg — previously the run "succeeded" with the LLM never seeing the picture.
  - **Diagnostics**: every `execute()` prints `family` + port state + image tensor `shape/dtype/device` + `formatted_text_len` + a structured `tokenize` output summary (`batch=1 total_tokens=N embeds=K qwen_image_pad/... qwen_vision_start/end gemma4_image/video/audio top_ids=[...]`). Lets you confirm at runtime whether the image is actually injected as vision tokens.
  - **Phrase output style** (`target_model="Phrase"`): outputs a single-line Chinese comma-separated phrase prompt for SD / FLUX / Z-Image etc. Independent of the model-specific caption templates — backed by `model_system_prompt/phrase_t2i.md`. T2I-only; `image` / `video` / `audio` ports are ignored. `_strip_think_blocks` keeps the output clean of chat preamble.
  - **PhraseEN output style** (`target_model="PhraseEN"`): outputs a single-line ENGLISH comma-separated phrase prompt (no full sentences, no subject-verb structures) for SD / FLUX / Z-Image etc. Backed by `model_system_prompt/phrase_en.md`. T2I-only; `image` / `video` / `audio` ports are ignored. Format requirements are baked into the template as a numbered list (user-provided content).
  - **Flux output style** (`target_model="Flux"`): Flux-tuned variant — same ENGLISH comma-separated phrase format as PhraseEN, with explicit guidance to add cinematic details (camera view, spatial layout, render quality terms). Backed by `model_system_prompt/phrase_flux.md` (user-provided content). T2I-only; `image` / `video` / `audio` ports are ignored.

## Adding a New Node

Per the project's stated convention (in README):

1. `touch nodes/my_new_node.py`.
2. Implement class (reference `nodes/random_number_plus.py` or `nodes/save_image_plus.py`).
3. Register in root `__init__.py`: import + add to both `NODE_CLASS_MAPPINGS` and `NODE_DISPLAY_NAME_MAPPINGS`.
4. Restart ComfyUI.

## Commands

| Action | Command |
|---|---|
| Install deps | `pip install -r requirements.txt` (no-op unless enabling JXL) |
| Run tests | `python tests/test_*.py` (each file is a standalone runner; pytest fails on this layout because root `__init__.py` imports `folder_paths` which isn't installed in dev envs) |

## Code Style

- One node class per file, file named `<snake_case>.py` matching class.
- Use `from comfy_api.latest import io` (V3 schema).
- Shared helpers go in `nodes/_save_common.py` (underscore prefix = private to plugin).
- README is the primary docs — keep node tables in sync when adding/changing IO.

## Skill Mapping

| Task | Skill |
|---|---|
| Plan a new node | `/harness-plan` |
| Add a node (Python) | `/harness-python-dev` |
| Code review | `/harness-code-review` |
| Debug sampler workflow | `/harness-debug` |
| Verify end-to-end | `/harness-quality-verification` |
| Update README | `/harness-doc-design` |

## Reference

- Parent: `../CLAUDE.md`.
- Companion plugin: `../ComfyUI-ZImagePowerNodes/` — algorithmic source for `ZImageTurboProgressive`.
- License: MIT.

## Notes

- **No CI / no linter config in repo.** Tests are minimal (one file per node — keep parity when adding new nodes).
- **`requirements.txt` is effectively a no-op** by default — only enable `pillow-jxl-plugin` if a user picks `format="jxl"`.
- **No frontend extensions** (`WEB_DIRECTORY` not set) — pure backend nodes.
- **Author chose `aggressive` scaling** in addition to `fast`/`quality`/`none` — README doesn't document this key; behavior is `stage3` still forced to input size like the others.
- **`ZLTXVideoTurboProgressive` is intentionally a wrapper around unimplemented methods** — the scaffolding validates inputs, builds AV latent lifecycle, and emits workflow_json, but `_encode_audio` / `_preprocess_image` / `_inject_image` / `_concat_av` / `_separate_av` / `_upscale_latent` / `_sample` / `_apply_creativity_stage1` raise `NotImplementedError` until GPU integration fills them. This is by design: the integration point is well-defined and the user can fill each method independently without re-reading the node's flow logic.
