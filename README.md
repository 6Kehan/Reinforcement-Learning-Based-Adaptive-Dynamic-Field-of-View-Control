# Reinforcement Learning-Based Adaptive Dynamic Field-of-View Control for Cybersickness Risk Mitigation in Virtual Reality

**M.Sc. Dissertation in Computer Science (Augmented and Virtual Reality)** — Trinity College Dublin, 2026

- **Author:** Kehan Liu
- **Supervisor:** Michael Manzke
- **Thesis:** [`Dissertation_Kehan.pdf`](Dissertation_Kehan.pdf) (77 pp.) · submitted version with signed declaration in [`Submission_Materials_Kehan_Liu/`](Submission_Materials_Kehan_Liu)
- **Language:** dissertation and code comments in English; the three experiment reports in [`experiments/`](experiments) are written in Chinese

---

## Overview

Virtual reality cybersickness — nausea, dizziness, headache, disorientation — affects a large share of head-mounted-display users and remains a major barrier to comfortable VR use. Dynamic field-of-view (FOV) restriction is an established mitigation technique: it dims the peripheral visual field so that visual motion cues agree better with what the vestibular system expects.

Conventional FOV controllers rely on hand-tuned thresholds, use motion cues only, or react to delayed self-reported discomfort. This dissertation formulates dynamic FOV control as a **Markov decision process** and learns a continuous control policy with **Proximal Policy Optimisation (PPO)**, so that restriction onset, restriction strength and FOV recovery are decided jointly from motion, visual and risk information.

The policy was trained in a Unity simulation and evaluated on a PC against three baselines, then deployed on a **PICO 4** standalone headset:

| Method | Input | Behaviour |
|---|---|---|
| `RLPolicy` | motion + optical flow + cumulative risk + control history (23-dim) | continuous action, PPO inference at 10 Hz |
| `EstimatedSicknessFOV` | fused cumulative risk estimate | rule mapping from estimated sickness to FOV reduction |
| `FernandesFeinerFOV` | linear / angular velocity only | classic motion-driven rule baseline |
| `NoFOVRestriction` | — | no intervention, reference condition |

All FOV methods drive the same actuator (maximum FOV reduction 0.4, lerp speed 8) and the same smooth mask shader, so measured differences reflect control policies rather than display animation.

### Research questions

1. **RQ1** — Can the RL policy adapt FOV restriction to changes in motion intensity and scene visual complexity?
2. **RQ2** — Does it restrict promptly after a stimulus appears and release promptly after it disappears?
3. **RQ3** — During continuous operation, is control stable, sufficiently smooth and temporally adaptive?
4. **RQ4** — Is runtime overhead on a real headset acceptable?

---

## Where to start

| If you want to… | Read |
|---|---|
| understand the argument and results | [`Dissertation_Kehan.pdf`](Dissertation_Kehan.pdf) |
| read the full experiment protocol and every metric | `experiments/EXP{1,2,3}_FINAL_EXPERIMENT_REPORT.md` |
| re-analyse the data | `experiments/EXP*/condition_*/` (per-frame CSV) and `experiments/EXP*/analysis_*/` (aggregated metrics, QC) |
| rebuild the thesis | `Dissertation_Kehan/thesis.tex` + `latexmk` |
| reuse a figure | `Dissertation_Kehan/*.png` (rasters used in the thesis), `figures/*.svg` (vector masters) |
| see the mask on device | `screenshots/` |

---

## Experimental evaluation

| Experiment | Platform | Design | Scale | Question |
|---|---|---|---|---|
| **EXP1** — 3×3 adaptivity | PC, Unity 6000.3.7f1 | full factorial: motion M1–M3 × visual complexity V1–V3, 5 seeded procedural scenes | 45 condition runs, 180 method runs | RQ1 |
| **EXP2** — closed-loop timing & stability | PC | 70 s closed route with linear-speed, rotation, visual-complexity and combined events; 5 consecutive cycles; 4 seeds | 16 method runs, 80 cycles, 320 event-cycle observations | RQ2, RQ3 |
| **EXP3** — on-device performance | PICO 4 | one fixed 600 s random motion trace replayed by all four methods | 4 × 10 min runs, 216 002 frame records | RQ4 |

Each condition records a **shared input trace** (motion state, calibrated optical-flow features, pre-intervention risk) exactly once; all four methods then replay the same trace. Input-trace and motion-trace SHA-256 checks, risk-consistency checks and baseline-invariance checks are reported in each experiment folder.

### Headline results

**EXP1 — adaptivity.** RL restriction rose strictly with motion in **15/15** seed×visual groups and with visual complexity in **15/15** seed×motion groups. Seed-level effects: motion M3−M1 = **0.2362** (95 % CI 0.2288–0.2436), visual V3−V1 = **0.1379** (95 % CI 0.1105–0.1653); both main effects significant, interaction not significant. `FernandesFeinerFOV` responded to motion only; `EstimatedSicknessFOV` responded to both but kept a low-risk dead zone; `NoFOVRestriction` stayed at zero by construction.

**EXP2 — timing and stability.** RL reached **100 % effective responses** for all four event types, the only method that reacted to the pure visual-complexity event. Mean response latency was 0.30–0.67 s and every response recovered inside the 6 s window. Across five cycles the policy kept 100 % response coverage but showed moderate baseline drift (baseline +0.079, cycle mean +0.074) and a higher output-variation rate than the rule baselines: fast and multimodal, not perfectly smooth or drift-free.

**EXP3 — PICO 4 deployment.** RL held **89.9965 fps** against a 90 fps system target, with P99 app-GPU time **9.69 ms** under the 11.11 ms budget. Mean / P99 inference latency was **0.46 / 0.68 ms** at 10 Hz over 6 001 decisions. No sustained memory growth (+0.005 MB/min Unity allocated; negative PSS trend), 0 KB/frame GC allocation, no second-half degradation; 15 late frames, inside the 8–17 baseline range.

### PICO 4 test device

| Item | Detail |
|---|---|
| SoC | Qualcomm Snapdragon XR2 |
| RAM | 8 GB |
| Display | 4320 × 2160 (panel); application eye-buffer resolution is set by the PICO runtime and render scaling |
| OS | Android 10, PICO system 5.11.2.S |
| Runtime | PICO Unity Integration SDK, 90 Hz |

---

## Repository structure

```text
.
├── README.md
├── .gitignore
├── Dissertation_Kehan.pdf             # final thesis, 77 pp.
├── Dissertation_Kehan/                # LaTeX source and thesis figures
│   ├── thesis.tex                     # main document (tcdthesis.sty)
│   ├── StateOfTheArt.tex … Conclusions.tex
│   ├── refs.bib
│   └── *.png, *.jpeg                  # figures included by the .tex files
├── experiments/
│   ├── EXP1_FINAL_EXPERIMENT_REPORT.md
│   ├── EXP2_FINAL_EXPERIMENT_REPORT.md
│   ├── EXP3_FINAL_EXPERIMENT_REPORT.md
│   ├── EXP1_20260725_152109/          # 45 conditions × 4 methods
│   │   ├── condition_###_M#_V#_repeat_#_seed_########/
│   │   └── analysis_exp1_factorial/   # aggregates, QC, figures
│   ├── EXP2_20260726_124742/          # 4 seeds × 4 methods, 5 cycles each
│   └── EXP3_20260727_153717/          # PICO 4 frame-level and system-level data
├── figures/                           # vector (SVG) masters of three key figures
├── screenshots/                       # PICO 4 mask comparisons, PC scene captures
└── Submission_Materials_Kehan_Liu/    # abstract, signed declaration, submitted PDF, checklist
```

### What each experiment folder holds

`experiments/EXP1_20260725_152109/condition_001_M3_V1_repeat_001_seed_20260801/` is representative of every condition:

| File | Content |
|---|---|
| `input_trace.csv` | shared, method-independent input sequence (motion, optical flow, risk) |
| `input_motion_trace.csv` | motion part of that trace, shared across conditions of the same motion level |
| `input_trace_metadata.json` | trace identifiers, SHA-256 of the input and motion traces |
| `RLPolicy.csv`, `EstimatedSicknessFOV.csv`, `FernandesFeinerFOV.csv`, `NoFOVRestriction.csv` | per-sample records of each method replayed on the same trace |
| `*_summary.json` | per-run summary metrics for each method |
| `trial_config.json`, `trial_quality_report.json` | protocol parameters and automated QC verdict |

`analysis_exp1_factorial/` and `analysis_exp2_closed_loop/` contain the aggregated metrics, factorial statistics, consistency tables and the figures used in the thesis.

EXP3 has a single trace folder, with per-method `*_frames.csv`, `*_summary.json`, `*_pico_summary.json`, plus `PICO_system_metrics.csv`, `fixed_motion_trace.csv`, `protocol.json`, `COMPLETE.json` and `EXP3_judgement.txt`.

### CSV schema

All per-sample CSVs share one wide schema, useful for re-analysis:

- **Identity and design:** `experimentId`, `trialId`, `repeatIndex`, `trialSeed`, `conditionId`, `motionLevel`, `visualLevel`, `method`, `sampleIndex`, `time`, `deltaTime`
- **Motion / route:** `position*`, `routeIndex`, `routeSegmentIndex`, `distanceAlongRoute`, `routeSpeed`, `commandedSpeed`, `commandedLinearAcceleration`, `yawPerturbation`, `linearVelocity`, `linearAcceleration`, `angularVelocity*`, `angularAcceleration`
- **Risk pipeline:** `rawConflict`, `kinematicConflict`, `visualConflict`, `visualConfidence`, `smoothedConflict`, `riskTrend`, `effectiveConflict`, `normalizedSickness`
- **Control:** `targetFOVReduction`, `actualFOVReduction`, `normalizedMask`, `policyDecisionIndex`
- **Vision features:** `peripheralMean`, `peripheralHighMotionMean`, `centerMean`, `divergence`, `curl`, `edgeWeightedFlow`, `visualRisk`, `reliableBlockFraction`, raw/calibrated variants
- **Trace provenance:** `inputTraceId`, `inputTraceSha256`, `inputMotionSha256`, `inputTraceReplayEnabled`
- **Runtime:** `fps`, `frameTimeMs`, `mainThreadTimeMs`, `renderThreadTimeMs`, `gpuFrameTimeMs`, GC and memory counters, `drawCalls`, `triangles`, `screenWidth`, `screenHeight`

---

## Reproducing the thesis PDF

```bash
cd Dissertation_Kehan
latexmk -pdf -outdir='$build' thesis.tex
```

Requires a LaTeX distribution providing `natbib`, `hyperref`, `caption`, `fancyhdr` and the bundled `tcdthesis.sty`. Output lands in `Dissertation_Kehan/$build/thesis.pdf` (ignored by Git).

## Data conventions and caveats

- **Normalised FOV restriction** = `ActualFOVReduction / 0.4`, in `[0, 1]`. Some legacy `*_summary.json` fields named `meanFOVReduction` store this normalised value, not the raw degrees — check the experiment reports before re-analysing.
- The **risk proxy** is an engineering estimate built for policy training; it is not a validated clinical or subjective cybersickness score. Thresholds and coefficients were chosen heuristically and are judged only through controller behaviour.
- **Frames are not independent samples.** Aggregate within a run and treat seeds as the independent repetition unit; per-frame significance tests are invalid.
- Snapshot size: the working tree is about 240 MB, dominated by per-frame CSV evidence. Cloning is plain Git (no LFS attributes); the PDF and large CSVs are below GitHub's 100 MB per-file limit.

## Local-only material

Personal working copies that must not be published — defence slides, Chinese translation drafts, LaTeX render scratch, superseded declaration pages — live in `_local/` and are excluded via `.gitignore`. Deleting `_local/` never affects anything the repository tracks.

> **Scope note:** this repository hosts the dissertation and its complete experimental evidence. The Unity / ML-Agents project sources and analysis tooling referenced in the reports (`Assets/Script/...`, `Tools/analysis/...`) are not included.

---

## Citation

```bibtex
@mastersthesis{liu2026fov,
  author  = {Kehan Liu},
  title   = {Reinforcement Learning-Based Adaptive Dynamic Field-of-View Control
             for Cybersickness Risk Mitigation in Virtual Reality},
  school  = {Trinity College Dublin},
  year    = {2026},
  type    = {M.Sc. Dissertation},
  address = {Dublin, Ireland}
}
```

## License

The dissertation text, figures and experimental data are © 2026 Kehan Liu. All rights reserved. Please cite the dissertation if you use the data or results; for collaboration or reuse, contact the author.

---

## 中文简介

本仓库收录硕士毕业论文《基于强化学习的自适应动态视场控制用于缓解虚拟现实晕动症》的全部材料。

**内容**

- **论文**：根目录 `Dissertation_Kehan.pdf`（正文 77 页）；`Dissertation_Kehan/` 为 LaTeX 源文件与论文插图；`Submission_Materials_Kehan_Liu/` 为提交版 PDF（含签字声明页）、摘要与提交清单。
- **实验数据**：`experiments/` 下三组实验的逐帧原始数据、汇总指标、质量检查报告与分析图表，以及三份中文实验报告。
  - **EXP1**：3×3 运动强度 × 视觉复杂度双因素实验，检验策略的自适应调节能力（RQ1）；
  - **EXP2**：闭环路线连续五轮循环实验，评价调节时机与长期稳定性（RQ2、RQ3）；
  - **EXP3**：PICO 4 头显上 10 分钟固定轨迹的实时性能与内存稳定性实验（RQ4）。
- **图表**：`Dissertation_Kehan/` 中为论文使用的位图，`figures/` 为三张核心图的 SVG 矢量版，`screenshots/` 为头显内视野遮罩对比截图。

**方法**：将动态 FOV 控制建模为马尔可夫决策过程，用 PPO 学习连续控制策略（23 维观测：运动、光流、累积风险与控制历史；10 Hz 推理），并与“估计晕动症规则”“Fernandes–Feiner 速度规则”“无干预”三种基线在完全相同的输入轨迹下对比。

**结论要点**：RL 策略对运动强度与视觉复杂度均严格单调响应（15/15）；四类事件响应率 100%，平均响应延迟 0.30–0.67 s，但存在一定基线漂移；在 PICO 4 上稳定 89.9965 fps，P99 应用 GPU 9.69 ms（预算 11.11 ms），推理均值 0.46 ms，无持续内存增长。

**说明**：`_local/` 为个人本地资料（答辩 PPT、中文译稿、渲染中间产物等），已被忽略，不属于仓库内容；详细的实验设计、指标定义、结果与适用边界见 `experiments/` 中的三份实验报告。Unity 工程源码与分析脚本不在本仓库内。
