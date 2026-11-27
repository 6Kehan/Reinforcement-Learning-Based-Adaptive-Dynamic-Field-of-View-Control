# Reinforcement Learning-Based Adaptive Dynamic Field-of-View Control for Cybersickness Risk Mitigation in Virtual Reality

**M.Sc. Dissertation in Computer Science (Augmented and Virtual Reality)**
Trinity College Dublin, 2026

- **Author:** Kehan Liu
- **Supervisor:** Michael Manzke
- **Thesis PDF:** [`Dissertation_Kehan.pdf`](Dissertation_Kehan.pdf)

---

## Overview

Virtual reality (VR) cybersickness — nausea, dizziness, headache and disorientation — affects
roughly 60–95 % of head-mounted-display users and is a major barrier to the usability of VR.
Dynamic field-of-view (FOV) restriction is a well-known mitigation technique: it dims the
peripheral visual field to reduce visual-motion stimuli that conflict with the vestibular system.

Existing FOV controllers, however, rely on hand-tuned thresholds, use motion cues only, or act on
delayed user feedback. This dissertation formulates dynamic FOV control as a **Markov Decision
Process** and learns a continuous control policy with **Proximal Policy Optimisation (PPO)**, so
that restriction timing, restriction strength and FOV recovery are decided jointly and adaptively
from motion, visual and risk information.

The work was evaluated in a PC simulation environment and deployed on a **PICO 4** standalone
headset, against three baselines:

| Method | Input used | Description |
|---|---|---|
| `RLPolicy` | motion + optical flow + cumulative risk + control history | 23-dim observation, continuous action, 10 Hz PPO inference |
| `EstimatedSicknessFOV` | fused cumulative risk estimate | rule mapping of estimated sickness to FOV reduction |
| `FernandesFeinerFOV` | linear / angular velocity only | classic motion-driven rule baseline |
| `NoFOVRestriction` | — | no intervention, reference condition |

All FOV methods share the same actuator (max FOV reduction 0.4, lerp speed 8) and the same
smooth mask renderer, so differences reflect control policies rather than display animation.

### Research questions

1. **RQ1** — Can the RL policy adapt the FOV restriction to changes in motion intensity and scene visual complexity?
2. **RQ2** — Can it apply restriction promptly after a stimulus appears and release it promptly after the stimulus is removed?
3. **RQ3** — During continuous operation, does it keep a stable, sufficiently smooth, temporally adaptive control behaviour?
4. **RQ4** — Is the runtime overhead on a real VR headset acceptable?

---

## Experimental evaluation

| Experiment | Platform | Design | Scale | Question |
|---|---|---|---|---|
| **EXP1** — 3×3 adaptivity | PC (Unity 6000.3.7f1) | full-factorial motion M1–M3 × visual complexity V1–V3, 5 seeded procedural scenes | 45 condition instances, 180 method runs | RQ1 |
| **EXP2** — closed-loop timing & stability | PC | 70 s closed route (linear-speed, rotation, visual-complexity, combined events), 5 continuous cycles, 4 seeds | 16 method runs, 80 cycles, 320 event-cycle observations | RQ2, RQ3 |
| **EXP3** — on-device performance | PICO 4 (SD 8 Gen-class XR2, 90 Hz) | one fixed 600 s random motion trace replayed by all methods | 4 × 10 min runs, 216 002 frame records | RQ4 |

Every condition captures a **shared input trace** (motion states, calibrated optical-flow features,
pre-intervention risk) exactly once; all four methods then replay the same trace. Input-trace and
motion-trace SHA-256 checks, risk-consistency checks and baseline-invariance checks are reported in
each experiment folder.

### Headline results

**EXP1 (adaptivity).** RL restriction increased strictly with motion in **15/15** seed×V groups and
with visual complexity in **15/15** seed×M groups. Seed-level effects: motion M3−M1 = **0.2362**
(95 % CI 0.2288–0.2436), visual V3−V1 = **0.1379** (95 % CI 0.1105–0.1653); both main effects
significant, interaction not significant. Fernandes responded to motion only; Estimated responded
to both but with a low-risk dead zone; No-FOV stayed at zero.

**EXP2 (timing & stability).** RL reached **100 % effective responses** for all four event types —
the only method that responded to the pure visual-complexity event. Mean response latency was
0.30–0.67 s, and all responses recovered within the 6 s window. Over five cycles the policy kept
100 % response coverage but showed moderate baseline drift (baseline +0.079, cycle-mean +0.074) and
a higher output variation rate than the rule baselines — fast and multimodal, but not perfectly
smooth or drift-free.

**EXP3 (PICO 4 deployment).** RL held **89.9965 fps** (PICO system: 90 fps), with P99 app-GPU time
**9.69 ms** against the 11.11 ms budget. Mean/P99 inference time was **0.46 / 0.68 ms** at 10 Hz.
No sustained memory growth (+0.005 MB/min Unity allocated; negative PSS trend), 0 KB/frame GC, no
second-half performance degradation. Late frames (15) stayed within the baseline range (8–17).

---

## Repository structure

```text
.
├── Dissertation_Kehan.pdf              # Final dissertation (PDF)
├── Dissertation_Kehan/                 # LaTeX source and thesis figures
│   ├── thesis.tex                      # Main document
│   ├── Introduction.tex … Conclusions.tex
│   ├── refs.bib
│   └── *.png / *.jpeg                  # Figures used in the thesis
├── experiments/
│   ├── EXP1_FINAL_EXPERIMENT_REPORT.md # Full method/results report (Chinese)
│   ├── EXP2_FINAL_EXPERIMENT_REPORT.md
│   ├── EXP3_FINAL_EXPERIMENT_REPORT.md
│   ├── EXP1_20260725_152109/           # 45 conditions × 4 methods, shared input traces,
│   ├── EXP2_20260726_124742/           #   summaries, QC reports, analysis outputs
│   └── EXP3_20260727_153717/           # PICO 4 frame-level and system-level data
├── pictures_model/                     # Result figures used in the thesis (PNG + SVG)
├── image_VR/                           # Architecture diagram and PICO 4 mask screenshots
└── Submission_Materials_Kehan_Liu/     # Abstract, declaration, final PDF, checklist
```

Each experiment condition folder contains, per method, a per-sample CSV plus a summary JSON, and a
shared `input_trace.csv` / metadata with its SHA-256. Analysis folders (`analysis_exp1_factorial/`,
`analysis_exp2_closed_loop/`) hold the aggregated metrics and quality-check reports used for the
thesis figures.

> **Scope note:** this repository hosts the dissertation and its complete experimental evidence.
> The Unity / ML-Agents project sources referenced in the reports (`Assets/Script/...`,
> `Tools/analysis/...`) are not part of this repository.

---

## Reproducing the thesis PDF

```bash
cd Dissertation_Kehan
latexmk -pdf -outdir='$build' thesis.tex
```

Requires a LaTeX distribution with `natbib`, `hyperref`, `caption`, `fancyhdr` and the included
`tcdthesis.sty`. The compiled PDF is written to `Dissertation_Kehan/$build/thesis.pdf`.

## Data conventions

- **Normalized FOV restriction** = `ActualFOVReduction / 0.4`, in `[0, 1]`.
- Some legacy JSON fields named `meanFOVReduction` actually store the normalized restriction — see
  the experiment reports before re-analysing.
- The risk proxy is a model estimate, **not** a clinical or subjective cybersickness score.
- Frames are not independent samples: analyses aggregate within a run and treat seeds as the
  independent repetition unit.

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

The dissertation text, figures and experimental data are © 2026 Kehan Liu. All rights reserved.
Please cite the dissertation if you use the data or results. For collaboration or reuse requests,
contact the author.

---

## 中文简介

本仓库收录硕士毕业论文《基于强化学习的自适应动态视场控制用于缓解虚拟现实晕动症》的完整材料：

- **论文**：`Dissertation_Kehan.pdf` 及 `Dissertation_Kehan/` 中的 LaTeX 源文件与插图；
- **实验数据**：`experiments/` 下三组实验的原始逐帧数据、汇总指标、质量检查报告与分析图表；
  - EXP1：3×3 运动强度 × 视觉复杂度双因素实验，验证策略的自适应调节能力；
  - EXP2：闭环路线连续循环实验，评价调节时机与长期稳定性；
  - EXP3：PICO 4 头显上 10 分钟固定轨迹的实时性能与内存稳定性实验；
- **结果图表**：`pictures_model/`、`image_VR/`。

方法上，将动态 FOV 控制建模为马尔可夫决策过程，使用 PPO 学习连续控制策略，并与
Estimated Sickness、Fernandes–Feiner 以及无干预三种基线方法在完全相同的输入轨迹下对比。
详细的实验设计、指标定义、结果与适用边界见 `experiments/` 中的三份实验报告。
