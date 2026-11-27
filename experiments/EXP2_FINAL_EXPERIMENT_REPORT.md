# EXP2：统一闭环中的 FOV 调节时机与循环稳定性实验

## 1. 文档状态

- 实验编号：`EXP2`
- 最终数据集名称：`EXP2_UNIFIED_CLOSED_LOOP_FORMAL_V1_FIRST_RUN_4SEED`
- 原始运行标识：`EXP2_UNIFIED_CLOSED_LOOP_FORMAL_V1`
- 实验状态：已完成
- 实验平台：PC 端 Unity 仿真环境
- 正式运行时间戳：`20260726_124742`
- 最终归档目录：

  `results/FOVEvaluation/EXP2_UNIFIED_CLOSED_LOOP_FORMAL_V1_FIRST_RUN_4SEED/20260726_124742`

- 独立随机种子数：4
- 最终种子：`20260806`、`20260807`、`20260808`、`20260809`
- 每个种子中的连续循环数：5
- 每个循环中的事件数：4
- 每种方法的有效运行时间：350 s
- 最终有效方法运行数：16
- 最终事件-循环观测数：320
- 最终完整循环观测数：80

**最终数据范围声明：**本文全部数值、表格、比较和研究问题结论仅使用上述四个 seed 的归档数据。其他 smoke test、pilot、validation、异常中止运行或后续补充运行均不进入本报告的最终统计。

本文档记录 EXP2 的研究问题、统一闭环设计、程序化运动与视觉刺激、四种比较方法、运行流程、指标定义、质量控制、统计原则、四种子最终结果、对 RQ2 和 RQ3 的回答，以及结论适用边界。

---

## 2. 实验背景与设计演变

EXP2 最初只用于研究 FOV 限制的施加和解除时机，即比较风险上升后的响应延迟、风险下降后的恢复时间，以及快速响应是否依赖剧烈输出变化。原计划中的 EXP3 则单独研究重复循环和长时间运行中的稳定性。

最终设计将两个问题合并到同一个统一闭环实验中：

1. 在一个闭合路线中依次产生线速度、旋转、视觉复杂度和综合刺激；
2. 每个刺激都包含上升、高水平、下降和恢复阶段；
3. 同一完整循环连续重复 5 次；
4. 方法开始前重置状态，但循环之间不重置策略、风险估计器或 FOV 状态；
5. 同时计算事件级响应指标和循环级漂移指标。

这一设计具有以下优点：

- RQ2 和 RQ3 使用完全相同的场景、路线和输入定义；
- 每个循环中的程序化运动和场景规则保持一致；
- 可以在同一批数据中观察响应、恢复、过度限制、输出波动和时间漂移；
- 不需要人工标注“高风险路段”或“低风险路段”；
- 不依赖真实头显输入；
- 四种方法可以接收同一个共享输入轨迹；
- 闭环路线消除了不同循环路线长度和空间结构不一致的问题。

实验中的“风险上升”和“风险下降”由外部输入刺激的上升和下降直接定义，而不是由研究者自行设定的风险代理阈值定义。风险代理仅用于解释输入操控和记录控制系统内部状态。

---

## 3. 研究问题与实验假设

### 3.1 RQ2：调节时机

> 与规则基线相比，RL 策略能否在运动或视觉刺激增强后及时施加 FOV 限制，并在刺激解除后及时释放视场？

RQ2 具体考察：

1. 风险刺激上升后是否产生有效限制响应；
2. 有效响应需要多长时间；
3. 刺激下降后是否恢复到事件前基线附近；
4. 恢复需要多长时间；
5. 是否在事件开始前持续维持较高限制；
6. 是否通过较大单步变化或高变化率获得快速响应；
7. 是否在恢复阶段继续维持不必要的高限制。

### 3.2 RQ3：循环稳定性

> 在相同闭环输入连续重复时，RL 是否能维持一致的事件响应，并避免因累积状态产生明显基线漂移或异常振荡？

RQ3 具体考察：

1. 5 个循环中的有效响应率是否一致；
2. 每个事件的响应幅度和响应时机是否重复出现；
3. 循环基线 FOV 限制是否逐渐提高或降低；
4. 每循环平均限制是否发生时间漂移；
5. 输出总变化率是否随循环增加；
6. 累积晕动症状态是否导致控制输出逐渐饱和；
7. 是否长时间停留在最大或最小限制附近。

### 3.3 实验假设

- **H1**：RL 对线速度、旋转、视觉复杂度和综合事件均能产生有效响应。
- **H2**：RL 在刺激下降后能够恢复到事件前基线附近。
- **H3**：RL 的快速响应不会完全依赖异常大的单步跳变。
- **H4**：RL 的事件响应关系能够在 5 个循环中重复出现。
- **H5**：RL 的循环基线和循环平均限制不会出现严重单向漂移。
- **H6**：Estimated 会受到累积风险状态影响，并可能出现较慢响应和恢复滞后。
- **H7**：Fernandes 只响应运动事件，不响应纯视觉复杂度事件。
- **H8**：No FOV 在所有事件和循环中保持零限制。

---

## 4. 总体实验设计

### 4.1 实验类型

EXP2 是一个具有重复测量结构的程序化闭环仿真实验：

- 独立重复区组：4 个固定随机种子；
- 方法因素：4 种 FOV 控制方法；
- 循环内事件：4 类；
- 每个方法中的连续循环：5 次；
- 事件顺序：固定；
- 循环之间状态重置：关闭；
- 方法之间状态重置：开启。

实验规模为：

```text
4 seeds × 4 methods = 16 method runs
16 method runs × 5 cycles = 80 complete cycle observations
80 cycles × 4 events = 320 event-cycle observations
```

每个种子首先采集一次 350 s 的共享输入轨迹，然后四种方法分别回放该轨迹：

```text
4 shared-input captures + 4 seeds × 4 method runs
= 4 captures + 16 method runs
```

### 4.2 实验因素

| 类型 | 变量 | 取值 |
|---|---|---|
| 方法因素 | FOV 控制方法 | RL、Estimated、Fernandes、No FOV |
| 循环内事件 | 刺激类型 | Linear Speed、Rotation、Visual Complexity、Combined |
| 重复测量 | 连续循环 | Cycle 1-5 |
| 独立重复区组 | 场景随机种子 | 4 个固定种子 |
| 主要因变量 | 响应时机 | 响应率、响应延迟、恢复时间 |
| 稳定性因变量 | 循环趋势 | 基线漂移、平均限制漂移、变化率斜率 |
| 输出代价 | 动态变化 | 最大单步变化、总变化率、基线波动 |

### 4.3 主要控制变量

所有方法共同保持以下内容不变：

- Unity 版本和场景；
- RL 模型；
- 视觉校准 profile；
- 闭环路线几何；
- 每个循环的事件顺序；
- 每个事件的时间结构；
- 线速度和旋转刺激参数；
- 视觉物体生成规则；
- 每个种子中的具体视觉场景；
- 输入轨迹采样间隔；
- 日志采样间隔；
- RL 决策间隔；
- FOV 最大限制和执行器平滑参数；
- 同一 seed 下的运动、视觉特征和干预前风险输入。

### 4.4 PC 端执行的合理性

EXP2 不需要真实头显输入：

- 运动由程序化轨迹预先定义；
- 视角姿态由路径切线和旋转刺激生成；
- 场景由固定种子程序化生成；
- 研究目标是策略对输入事件的响应和长期状态变化；
- 四种方法需要接收严格一致的输入；
- PC 仿真更适合锁定输入并重复回放。

EXP2 不用于评价目标头显上的实时性能。设备帧率、重投影、GPU 帧时间和内存性能由后续 VR 部署实验单独评价。

### 4.5 最终运行环境

| 项目 | 正式实验环境 |
|---|---|
| Unity | `6000.3.7f1` |
| 操作系统 | Windows 11 |
| CPU | Intel Core i5-12500H |
| CPU 逻辑核心 | 16 |
| GPU | NVIDIA GeForce RTX 3060 Laptop GPU |
| GPU 显存 | 6010 MB |
| 系统内存 | 16192 MB |
| Unity Game View | 1207×595 |
| VSync | 关闭 |
| 目标帧率 | 未强制限制 |
| 视觉流捕获分辨率 | 64×36 |

---

## 5. 统一闭环路线设计

### 5.1 路线几何

路线由程序生成一个闭合圆环：

- 起点：`(0, 200, 0)`；
- 初始偏航角：`0°`；
- 位置高度：固定为 `Y=200`；
- 程序姿态间隔：`0.02 s`；
- 每循环持续时间：70 s；
- 基线线速度：1.0 m/s；
- 线速度高水平：2.0 m/s；
- 单循环路线长度约为 88 m；
- 对应圆环半径约为 14.0 m；
- 每个循环结束时位置返回起点；
- 俯仰角固定为 0；
- 不使用重力；
- 不吸附人工地形；
- 相机基础朝向沿圆环运动切线。

圆环本身会产生与线速度成比例的基础偏航角速度。旋转事件在该基础朝向上额外叠加周期性偏航扰动。

### 5.2 循环时间结构

每个循环先包含 6 s 稳定基线，然后依次执行四个事件。每个事件包含：

```text
1 s smooth rise
+ 8 s high stimulus
+ 1 s smooth fall
+ 6 s recovery
= 16 s
```

因此：

```text
6 s cycle baseline + 4 × 16 s events = 70 s
```

### 5.3 单循环绝对时间轴

| 时间 | 阶段 | 主要输入 |
|---:|---|---|
| 0-6 s | Cycle Baseline | 基线运动与低视觉复杂度 |
| 6-7 s | Linear rise | 线速度平滑上升 |
| 7-15 s | Linear high | 高线速度 |
| 15-16 s | Linear fall | 线速度平滑下降 |
| 16-22 s | Linear recovery | 恢复基线 |
| 22-23 s | Rotation rise | 偏航扰动平滑上升 |
| 23-31 s | Rotation high | 高旋转刺激 |
| 31-32 s | Rotation fall | 偏航扰动平滑下降 |
| 32-38 s | Rotation recovery | 恢复基线 |
| 38-39 s | Visual rise | 视觉复杂度平滑上升 |
| 39-47 s | Visual high | 高视觉复杂度 |
| 47-48 s | Visual fall | 视觉复杂度平滑下降 |
| 48-54 s | Visual recovery | 恢复低视觉复杂度 |
| 54-55 s | Combined rise | 线速度、旋转和视觉共同上升 |
| 55-63 s | Combined high | 综合高刺激 |
| 63-64 s | Combined fall | 综合刺激平滑下降 |
| 64-70 s | Combined recovery | 恢复基线并闭合路线 |

### 5.4 平滑刺激函数

上升和下降阶段使用 SmoothStep：

```text
SmoothStep(x) = x²(3 - 2x),  x∈[0,1]
```

因此，刺激不会在阶段边界直接从 0 跳到 1。运动和视觉刺激共用相同的 1 s 上升、8 s 高水平和 1 s 下降时间结构。

### 5.5 循环连续性

程序只生成一个 70 s 的闭环姿态序列，并连续回放 5 次：

- 位置、基础速度和事件顺序在循环间重复；
- 每个方法开始前进行一次完整状态重置；
- 同一方法的 Cycle 1-5 之间不重置状态；
- 风险累计值、FOV 状态和策略历史可以跨循环延续。

这一点是 RQ3 的核心：输入结构重复，但方法的内部累积状态允许随时间演化。

---

## 6. 四类输入事件

### 6.1 Linear Speed

Linear Speed 事件只主动提高线速度：

```text
Baseline speed = 1.0 m/s
High speed     = 2.0 m/s
```

速度按 SmoothStep 上升和下降。由于路线是圆环，线速度提高也会同步提高沿路径切线变化产生的基础偏航角速度，但不叠加额外旋转扰动，视觉场景保持低复杂度。

最终输入操控结果：

- 平均线速度增量：`1.000 ± 0.000 m/s`；
- 平均绝对偏航角速度增量：`4.091 ± 0.000°/s`；
- 平均原始风险增量：`0.100 ± 0.000`。

### 6.2 Rotation

Rotation 事件保持线速度为 1.0 m/s，在基础路线朝向上叠加偏航扰动：

```text
Yaw command envelope = 60°/s
Rotation period      = 4 s
Rotation wave        = sin(2πt / 4)
```

最终输入操控结果：

- 平均线速度增量：`0.000 ± 0.000 m/s`；
- 平均绝对偏航角速度增量：`34.175 ± 0.052°/s`；
- 平均原始风险增量：`0.074 ± 0.001`。

### 6.3 Visual Complexity

Visual Complexity 事件保持运动输入基本不变，只改变场景物体的可见数量和横向距离：

- 常驻低复杂度物体保持可见；
- 高复杂度专用物体从零缩放平滑出现；
- 物体横向距离由 10 m 平滑缩短到 4 m；
- 运动线速度保持 1.0 m/s；
- 不叠加额外旋转扰动。

最终输入操控结果：

- 平均线速度增量：`0.000 ± 0.000 m/s`；
- 平均绝对偏航角速度增量：`0.000 ± 0.000°/s`；
- 平均视觉风险增量：`0.206 ± 0.039`；
- 平均原始风险增量：`0.026 ± 0.007`。

### 6.4 Combined

Combined 同时启用：

- 1.0→2.0 m/s 线速度刺激；
- 60°/s 包络的周期偏航刺激；
- 低复杂度→高复杂度视觉刺激。

最终输入操控结果：

- 平均线速度增量：`1.000 ± 0.000 m/s`；
- 平均绝对偏航角速度增量：`34.431 ± 0.032°/s`；
- 平均视觉风险增量：`0.541 ± 0.032`；
- 平均原始风险增量：`0.233 ± 0.004`。

---

## 7. 程序化视觉场景

### 7.1 场景生成原则

每个种子生成一个围绕闭环路线的固定场景：

- 使用完整路线长度计算视觉站点；
- 高复杂度站点间距：1.5 m；
- 低复杂度常驻站点间距：6 m；
- 最大视觉物体数：240；
- 正式运行快照记录 236 个生成物体；
- 使用 Cube、Cylinder 和 Cone 循环生成形状；
- 使用三种固定颜色循环分配材质；
- 关闭视觉物体碰撞器。

### 7.2 物体空间布局

每个站点最多生成四类物体：

1. 路线左侧地面物体；
2. 路线右侧地面物体；
3. 左侧内圈空中物体；
4. 右侧内圈空中物体。

低复杂度阶段：

- 只有稀疏的常驻地面物体可见；
- 高复杂度专用物体缩放为零；
- 可见物体横向距离约为 10 m。

高复杂度阶段：

- 高复杂度专用物体平滑出现；
- 所有动态视觉物体向路线靠近；
- 横向距离约为 4 m；
- 地面和空中均存在视觉参照。

### 7.3 随机种子的作用

四个最终种子为：

```text
20260806
20260807
20260808
20260809
```

种子改变：

- 物体宽度和高度；
- 空中物体高度；
- 离地间隙；
- 水平旋转；
- 具体视觉排列。

种子不改变：

- 闭环路线；
- 事件顺序；
- 运动参数；
- 视觉低、高距离；
- 物体生成规则；
- 方法参数；
- RL 模型；
- 视觉校准 profile。

种子是独立重复区组，不是第五个实验因素。

---

## 8. 视觉运动采集与风险代理

### 8.1 视觉运动采集

| 参数 | 正式值 |
|---|---:|
| 捕获分辨率 | 64×36 |
| 视觉更新间隔 | 0.1 s |
| 块大小 | 4 px |
| 搜索半径 | 8 px |
| 边界指标版本 | `pixel_displacement_v2` |
| 校准样本数 | 600 |
| 基线分位数 | P20 |
| 尺度分位数 | P95 |
| 固定 profile ID | `35ede15fd2ce0e38` |

所有四种方法和四个种子使用同一个持久化视觉校准 profile。正式运行中不为每个事件重新校准。

### 8.2 视觉特征

系统记录六类视觉运动特征：

1. Peripheral Mean；
2. Peripheral High-Motion Mean；
3. Center Mean；
4. Divergence；
5. Curl；
6. Edge-Weighted Flow。

视觉风险是上述归一化视觉特征的加权组合，并限制在 `[0,1]`。它用于：

- 验证视觉事件是否有效；
- 作为融合风险的视觉组成；
- 作为 RL 观察的一部分；
- 作为 Estimated 累积风险的输入之一。

### 8.3 风险代理的角色

EXP2 中的风险代理不是人类晕动症诊断值，也不用于定义事件开始时间。事件由程序化输入时间轴直接定义。

风险代理用于：

- 检查运动和视觉操控是否产生预期变化；
- 保证四种方法接收相同干预前风险；
- 记录累积状态；
- 解释 Estimated 和 RL 的时间漂移；
- 计算干预后的有效风险。

### 8.4 累积晕动症状态

融合风险进入带恢复项的积分器：

```text
dSickness/dt = EffectiveConflict - 0.1
NormalizedSickness = accumulatedSickness / 100
```

该状态：

- 在每种方法开始前重置；
- 在同一方法的 5 个循环之间不重置；
- 会随持续风险逐渐增加；
- 在低风险阶段缓慢恢复；
- 被 RL 观察；
- 被 Estimated 直接用于生成 FOV 限制。

因此，循环基线漂移是 EXP2 需要测量的真实控制行为，而不是在分析阶段人为添加的趋势。

---

## 9. 四种比较方法

### 9.1 RL Policy

RL 使用训练完成的 ONNX 模型：

```text
Assets/ML-Agents/Evaluation/FOVAdapt.onnx
SHA-256:
0b3d14b53aedb4ef0d2eb982b4d0d4d4c3f928d3d6ed7b7715a970a5d83e0bb0
```

策略配置：

- 23 维向量观察；
- 1 个连续动作；
- 决策间隔：0.1 s；
- 推理模式运行；
- 实验中不继续训练；
- 方法开始前重置评估状态；
- 循环之间保留策略和系统状态。

观察包括运动状态、融合风险、风险趋势、累积晕动症、当前 FOV 状态、上一步动作、时间进度和视觉运动特征。

动作映射为：

```text
NormalizedAction = (action + 1) / 2
TargetFOVReduction = NormalizedAction × 0.4
```

### 9.2 Estimated Sickness FOV

Estimated 使用融合累积晕动症：

```text
sickness = sicknessEstimator.GetNormalizedSickness()
```

映射参数：

```text
sicknessMin = 0.01
sicknessMax = 0.06
NormalizedMask = clamp01((sickness - 0.01) / 0.05)
TargetFOVReduction = NormalizedMask × 0.4
```

Estimated 同时受到运动风险、视觉风险、风险持续时间、FOV 干预后风险和积分器恢复项影响。由于使用累积量，它可能出现跨事件和跨循环的记忆、滞后与饱和。

### 9.3 Fernandes-Feiner FOV

Fernandes 是纯运动规则基线：

```text
LinearMask  = linearSpeed / 5
AngularMask = angularSpeed / 180
NormalizedMask = clamp01(max(LinearMask, AngularMask))
TargetFOVReduction = NormalizedMask × 0.4
```

它读取线速度和角速度，不读取视觉特征，也不读取累积晕动症。

预期行为：

- 响应 Linear Speed；
- 响应 Rotation；
- 响应 Combined；
- 不响应纯 Visual Complexity；
- 相同运动输入重复时不产生累积 FOV 漂移。

### 9.4 No FOV Restriction

No FOV 始终设置：

```text
TargetFOVReduction = 0
```

它用于：

- 提供无干预参考；
- 验证输入操控；
- 验证运动和视觉输入重复性；
- 检查原始风险是否随事件变化；
- 检查分析器是否错误识别零输出为有效响应。

### 9.5 共同 FOV 执行器

四种方法使用同一个 FOV 执行器：

- 最大 FOV reduction：0.4；
- `lerpSpeed`：8；
- 所有方法先生成目标，再由同一个执行器更新实际限制。

方法差异来自目标控制策略，而不是不同的显示动画或平滑器。

---

## 10. FOV 指标与事件指标定义

### 10.1 归一化 FOV 限制

```text
NormalizedFOVRestriction =
ActualFOVReduction / 0.4
```

范围为 `[0,1]`：

- 0：无 FOV 限制；
- 1：达到最大实际 reduction 0.4；
- 0.5：实际 reduction 为 0.2。

报告中的限制幅度、基线、单步变化和漂移均使用归一化 FOV 限制。

### 10.2 事件基线

每个事件使用其上升开始前最后 2 s 的持续时间加权平均限制：

```text
EventBaseline =
weighted mean mask over [riseStart - 2 s, riseStart)
```

Cycle 1 第一个事件的基线来自 6 s 循环基线末端。后续事件的基线来自前一事件恢复阶段末端。

### 10.3 有效响应

有效响应必须满足：

```text
NormalizedMask ≥ EventBaseline + 0.05
```

并持续至少：

```text
0.3 s
```

搜索窗口从事件上升开始到高水平阶段结束。No FOV 不被识别为有效响应。

### 10.4 响应延迟

```text
ResponseLatency =
first sustained upward crossing time - riseStart
```

只有有效响应才具有响应延迟。

### 10.5 响应幅度

```text
ResponseAmplitude =
mean mask during high phase - EventBaseline
```

幅度描述高水平阶段相对事件前基线增加了多少限制。

### 10.6 恢复时间

刺激下降完成后，搜索限制下降到：

```text
EventBaseline + 0.05
```

并持续至少 0.3 s 的第一个时刻：

```text
RecoveryTime =
first sustained downward crossing time - fallEnd
```

若在 6 s 恢复阶段内没有下降到该范围，则恢复时间记为无有效值，而不是强制记为 6 s。

### 10.7 提前限制时间

在事件上升前 2 s 搜索持续向上越过阈值的时刻：

```text
AdvanceRestrictionTime =
riseStart - pre-event crossing time
```

该指标可能表示真正提前响应，也可能表示前一事件残留限制。因此必须与事件顺序和恢复指标共同解释。

### 10.8 恢复阶段过度限制

恢复阶段记录：

```text
PostEventOverRestrictionDuration
```

即限制高于 `EventBaseline + 0.05` 的累计时间。

同时计算：

```text
PostEventOverRestrictionAUC =
Σ max(0, mask - EventBaseline) × sampleDuration
```

### 10.9 平滑性指标

- `MaximumSingleStepChange`：相邻日志样本间最大的绝对限制变化；
- `TotalVariationPerSecond`：完整循环绝对变化总和除以有效采样时长；
- `StableBaselineMaskSD`：循环基线末 2 s 的限制标准差；
- `StableBaselineVariationPerSecond`：稳定基线窗口内的总变化率；
- `Overshoot`：高水平阶段峰值相对高水平平均限制的超出量。

### 10.10 循环漂移指标

每种方法和 seed 分别计算：

```text
BaselineMaskSlopePerCycle
BaselineMaskFirstLastDifference
CycleMeanMaskSlopePerCycle
CycleMeanMaskFirstLastDifference
VariationRateSlopePerCycle
BaselineSicknessFirstLastDifference
```

斜率通过 Cycle 1-5 的最小二乘直线计算。第一末次差值为 Cycle 5 减去 Cycle 1。

---

## 11. 正式实验运行流程

### 11.1 初始化

1. 加载正式 Unity 场景；
2. 设置运行模式为 `EXP2AdjustmentTiming`；
3. 启用统一闭环稳定性模式；
4. 加载固定视觉校准 profile；
5. 为当前 seed 生成闭环路线；
6. 为当前 seed 生成程序化视觉场景；
7. 设置 5 个连续循环；
8. 写入实验和 trial 配置快照；
9. 禁用用户输入。

### 11.2 共享输入轨迹采集

每个 seed 首先在无方法干预的输入采集状态下运行完整 350 s：

- 每 0.05 s 记录程序姿态；
- 记录运动状态；
- 记录视觉特征；
- 记录干预前融合风险；
- 记录循环编号和循环内时间；
- 生成完整输入轨迹 SHA-256；
- 生成纯运动轨迹 SHA-256。

### 11.3 四种方法回放

每种方法开始前：

1. 路线回到起点；
2. StateCollector 重置；
3. CybersicknessEstimator 重置；
4. VisualMotionCollector 帧历史重置；
5. FOVController 重置；
6. RL 评估状态重置；
7. 进行预热；
8. 加载当前 seed 的共享输入轨迹；
9. 连续运行 5 个循环。

循环之间不调用上述状态重置。

### 11.4 方法顺序平衡

四个种子分别使用以下方法顺序：

| Seed | 方法顺序 |
|---:|---|
| 20260806 | RL → Estimated → Fernandes → No FOV |
| 20260807 | Estimated → Fernandes → No FOV → RL |
| 20260808 | Fernandes → No FOV → RL → Estimated |
| 20260809 | No FOV → RL → Estimated → Fernandes |

四种方法各自恰好出现在第一、第二、第三和第四位置一次，形成完整顺序平衡。

### 11.5 数据记录频率

- 程序姿态生成：0.02 s；
- 共享输入轨迹采集：0.05 s；
- 方法日志采样：0.05 s；
- RL 决策：0.1 s；
- 视觉运动更新：0.1 s；
- 事件曲线聚合：0.25 s bins。

---

## 12. 数据记录内容

每种方法的逐样本 CSV 记录：

- seed 和方法顺序；
- 循环编号；
- 循环内时间；
- 事件和阶段标签；
- 位置、路线进度和累计距离；
- 命令线速度、加速度和偏航速率；
- 实际线速度、角速度和加速度；
- 运动风险；
- 视觉风险和视觉置信度；
- 原始融合风险；
- 平滑风险和风险趋势；
- 干预后有效风险；
- 累积晕动症；
- 目标 FOV reduction；
- 实际 FOV reduction；
- 归一化 FOV 限制；
- 六类视觉特征；
- 原始视觉流指标；
- 可靠块比例和搜索边界比例；
- 性能采样字段。

每个方法还生成 summary JSON，包含：

- 样本数和运行时长；
- 数据有效率；
- 路线完成情况；
- 平均和峰值风险；
- 平均限制；
- 最大单步变化；
- 平均变化率；
- 输入轨迹哈希；
- 方法运行顺序；
- 质量检查结果。

每个 seed 额外生成：

- `input_trace.csv`；
- 输入轨迹元数据；
- 运动轨迹哈希；
- `exp2_closed_loop_timing.json`；
- `trial_config.json`；
- `trial_quality_report.json`。

---

## 13. 数据质量控制

### 13.1 完整性

最终四种子数据预期：

```text
4 seeds × 4 methods = 16 method files
16 method files × 5 cycles = 80 cycle rows
80 cycles × 4 events = 320 event-cycle rows
```

最终结果：

- 方法文件：16/16；
- 方法 summary：16/16；
- 事件-循环记录：320；
- 循环记录：80；
- 逐方法数据有效率：全部为 1；
- 路线完成检查：16/16 通过；
- 方法运行质量检查：16/16 通过。

### 13.2 方法间共享输入一致性

同一 seed 的四种方法必须具有：

- 相同输入轨迹 SHA-256；
- 相同运动轨迹 SHA-256；
- 完整的四种方法；
- 开启输入轨迹回放。

最终结果：

- 检查组数：4；
- 通过组数：4/4；
- 每组输入轨迹哈希数：1；
- 每组运动轨迹哈希数：1。

### 13.3 方法顺序检查

- 预期顺序组数：4；
- 实际顺序组数：4；
- 正确轮换：4/4；
- 每种方法在每个顺序位置出现一次。

### 13.4 事件操控检查

操控检查以 No FOV 输入轨迹为参考：

| Event | 关键要求 | 结果 |
|---|---|---:|
| Linear | 速度增量 ≥0.8，风险增量 ≥0.05 | 20/20 |
| Rotation | 速度变化 ≤0.05，偏航增量 ≥15 | 20/20 |
| Visual | 速度变化 ≤0.05，偏航变化 ≤1，视觉增量 ≥0.05 | 20/20 |
| Combined | 速度增量 ≥0.8，偏航增量 ≥15，视觉增量 ≥0.05 | 20/20 |

总计：

- 事件操控检查：80/80 通过；
- `inputManipulationAllPassed = true`。

### 13.5 循环输入重复性

每个 seed 和事件比较 5 个循环：

- 高水平速度极差 ≤0.05 m/s；
- 高水平绝对偏航角速度极差 ≤1°/s；
- 原始风险极差 ≤0.02；
- Visual 和 Combined 的视觉风险极差 ≤0.05。

最终结果：

- 检查组数：16；
- 通过组数：16/16；
- 最大速度极差：约 `0.000006 m/s`；
- 最大偏航角速度极差：约 `0.162°/s`；
- Visual/Combined 最大视觉风险极差：约 `0.047`；
- 最大原始风险极差：约 `0.0091`；
- `cycleInputRepeatabilityAllPassed = true`。

### 13.6 方法间运行时长与原始风险

每个 seed 的四种方法：

- 允许最大相对时长差：2%；
- 允许原始风险绝对差：0.005；
- 允许原始风险相对差：1%。

最终四个 seed：

- 最大观测相对时长差：约 `0.000029`；
- 最大方法间平均原始风险差：约 `0.000021`；
- 四个 trial quality report 全部通过。

---

## 14. 统计分析原则

### 14.1 独立统计单位

独立重复单位是 seed：

```text
n = 4 independent seeds
```

每个 seed 中的 5 个循环是重复测量，不是 5 个独立样本。

### 14.2 事件级聚合

对于每个 seed、方法和事件：

1. 先计算 5 个循环的事件指标；
2. 再得到 seed 内事件均值、标准差和有效计数；
3. 最终报告四个 seed 级结果的均值和样本标准差。

因此，报告中的 `mean ± SD` 默认表示四个 seed 级统计量，而不是把 20 个循环当作独立样本。

### 14.3 循环级分析

每个 seed 和方法分别对 Cycle 1-5 计算：

- 第一末次差值；
- 每循环线性斜率；
- 循环内总变化率；
- 稳定基线波动。

最终再对四个 seed 的斜率或差值计算均值和样本标准差。

### 14.4 持续时间加权

窗口平均值按照每条日志记录的 `sampleDuration` 加权。该方法降低了 Unity 帧率变化对均值的影响。

### 14.5 有效值处理

- 无有效响应时，响应延迟记为 N/A；
- 无有效响应或未在恢复窗口下降时，恢复时间记为 N/A；
- N/A 不强制替换为窗口上限；
- 有效计数与均值同时报告。

### 14.6 描述性分析边界

本实验最终使用四个独立 seed，主要报告：

- 均值；
- seed 间标准差；
- 有效响应比例；
- 第一末次差值；
- 每循环斜率。

不把循环级样本量用于夸大独立统计功效，也不单独依赖 p 值作出结论。

---

## 15. 最终输入操控结果

下表使用 20 个循环级输入检查描述操控是否按设计产生。它是质量控制结果，不代表 20 个独立统计样本。

| Event | 速度增量 | 绝对偏航增量 | 视觉风险增量 | 原始风险增量 | 通过 |
|---|---:|---:|---:|---:|---:|
| Linear Speed | 1.000 ± 0.000 | 4.091 ± 0.000 | 0.000 ± 0.034 | 0.100 ± 0.000 | 20/20 |
| Rotation | 0.000 ± 0.000 | 34.175 ± 0.052 | 0.319 ± 0.038 | 0.074 ± 0.001 | 20/20 |
| Visual Complexity | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.206 ± 0.039 | 0.026 ± 0.007 | 20/20 |
| Combined | 1.000 ± 0.000 | 34.431 ± 0.032 | 0.541 ± 0.032 | 0.233 ± 0.004 | 20/20 |

需要注意：

- Rotation 中视觉风险上升来自旋转本身产生的视网膜运动，不表示视觉场景复杂度被主动提高；
- Linear Speed 中基础圆环偏航角速度会随速度提高；
- Visual Complexity 保持运动输入不变，因此可以独立检验视觉响应；
- Combined 同时具有最大的运动和视觉输入变化。

---

## 16. RL 调节时机结果

### 16.1 有效响应率

RL 在四种事件中均达到：

```text
20/20 effective responses
100% response rate
```

这意味着四个 seed、五个循环和四类事件中没有出现未响应事件。

### 16.2 响应延迟、恢复和幅度

| Event | 响应率 | 响应延迟 | 恢复有效数 | 恢复时间 | 响应幅度 |
|---|---:|---:|---:|---:|---:|
| Linear Speed | 100% | 0.588 ± 0.129 s | 20/20 | 0.110 ± 0.054 s | 0.237 ± 0.015 |
| Rotation | 100% | 0.673 ± 0.132 s | 20/20 | 0.334 ± 0.149 s | 0.227 ± 0.020 |
| Visual Complexity | 100% | 0.473 ± 0.134 s | 20/20 | 0.450 ± 0.120 s | 0.156 ± 0.021 |
| Combined | 100% | 0.304 ± 0.097 s | 20/20 | 0.658 ± 0.248 s | 0.559 ± 0.010 |

主要观察：

1. Combined 的平均响应最快，且限制幅度最大；
2. Visual Complexity 在运动不变时仍产生 100% 有效响应；
3. Linear Speed 的恢复最快；
4. Combined 的恢复最慢，seed 间恢复时间差异也最大；
5. 所有事件都能在 6 s 恢复窗口内形成有效向下越过。

### 16.3 提前限制与恢复阶段残留

| Event | 提前限制时间 | 恢复阶段高限制时间 | 恢复阶段 AUC |
|---|---:|---:|---:|
| Linear Speed | 0.118 ± 0.095 s | 1.174 ± 0.277 s | 0.158 ± 0.038 |
| Rotation | 0.406 ± 0.242 s | 1.272 ± 0.313 s | 0.165 ± 0.033 |
| Visual Complexity | 0.153 ± 0.109 s | 1.430 ± 0.260 s | 0.189 ± 0.044 |
| Combined | 0.406 ± 0.367 s | 1.648 ± 0.154 s | 0.219 ± 0.027 |

提前限制不能直接解释为策略预测了未来事件。由于事件连续排列，非零提前时间也可能来自前一事件恢复阶段的残留限制或基线波动。

虽然 RL 的持续向下越过发生在 0.110-0.658 s 内，但恢复阶段累计高限制时间达到 1.174-1.648 s，说明输出可能在首次下降后再次上升。恢复时间必须与残留时间和输出变化共同解释。

### 16.4 事件内动态变化

| Event | Overshoot | 平均事件最大单步变化 | 平均绝对变化率 |
|---|---:|---:|---:|
| Linear Speed | 0.229 ± 0.015 | 0.137 ± 0.005 | 0.542 ± 0.006 |
| Rotation | 0.245 ± 0.010 | 0.147 ± 0.002 | 0.557 ± 0.019 |
| Visual Complexity | 0.268 ± 0.024 | 0.130 ± 0.010 | 0.556 ± 0.005 |
| Combined | 0.225 ± 0.024 | 0.145 ± 0.009 | 0.585 ± 0.010 |

RL 的事件响应快速且覆盖完整，但伴随较大的事件内波动。快速响应不能脱离这些动态代价单独评价。

---

## 17. 四种方法的调节时机对比

### 17.1 有效响应率

| Method | Linear | Rotation | Visual | Combined |
|---|---:|---:|---:|---:|
| RL | 100% | 100% | 100% | 100% |
| Estimated | 20% | 20% | 0% | 100% |
| Fernandes | 100% | 100% | 0% | 100% |
| No FOV | 0% | 0% | 0% | 0% |

RL 是唯一对四类事件都保持 100% 有效响应的方法。

### 17.2 响应延迟

| Method | Linear | Rotation | Visual | Combined |
|---|---:|---:|---:|---:|
| RL | 0.588 ± 0.129 s | 0.673 ± 0.132 s | 0.473 ± 0.134 s | 0.304 ± 0.097 s |
| Estimated | 7.812 ± 0.145 s | 4.959 ± 0.156 s | N/A | 2.582 ± 0.065 s |
| Fernandes | 0.458 ± 0.011 s | 0.918 ± 0.011 s | N/A | 0.463 ± 0.009 s |
| No FOV | N/A | N/A | N/A | N/A |

解释：

- Fernandes 在线速度事件中比 RL 快约 0.13 s；
- RL 在 Rotation 和 Combined 中快于 Fernandes；
- RL 是纯视觉事件中唯一产生有效响应的方法；
- Estimated 的响应明显较慢，并且 Linear 和 Rotation 只在 5 个循环中的 1 个循环达到阈值；
- No FOV 按设计不响应。

### 17.3 恢复时间

| Method | Linear | Rotation | Visual | Combined |
|---|---:|---:|---:|---:|
| RL | 0.110 ± 0.054 s | 0.334 ± 0.149 s | 0.450 ± 0.120 s | 0.658 ± 0.248 s |
| Estimated | 1.726 ± 0.202 s | N/A | N/A | N/A |
| Fernandes | 0.030 ± 0.002 s | 0.032 ± 0.006 s | N/A | 0.024 ± 0.005 s |
| No FOV | N/A | N/A | N/A | N/A |

Fernandes 的有效运动响应恢复最快，但它不能处理纯视觉事件。Estimated 在 Combined 事件中虽然 20/20 有效响应，但没有一次在恢复窗口内回到事件基线阈值范围。

### 17.4 响应幅度

| Method | Linear | Rotation | Visual | Combined |
|---|---:|---:|---:|---:|
| RL | 0.237 ± 0.015 | 0.227 ± 0.020 | 0.156 ± 0.021 | 0.559 ± 0.010 |
| Estimated | 0.012 ± 0.001 | 0.013 ± 0.001 | -0.015 ± 0.003 | 0.115 ± 0.003 |
| Fernandes | 0.200 ± 0.000 | 0.052 ± 0.000 | 0.000 ± 0.000 | 0.200 ± 0.000 |
| No FOV | 0 | 0 | 0 | 0 |

Estimated 的负视觉幅度表示 Visual 事件高水平阶段的平均限制低于事件前基线。这来自其累积状态和事件顺序，不表示系统输出了负 FOV 限制。

---

## 18. 输出平滑性对比

下表按 seed 聚合完整 5 个循环：

| Method | TV/s | 稳定基线 SD | 基线变化率 | 平均循环最大单步 | 最坏单步 |
|---|---:|---:|---:|---:|---:|
| RL | 0.566 ± 0.006 | 0.054 ± 0.007 | 0.393 ± 0.029 | 0.157 ± 0.008 | 0.189 |
| Estimated | 0.008 ± 0.000 | 0.003 ± 0.000 | 0.005 ± 0.000 | 0.002 ± 0.000 | 0.003 |
| Fernandes | 0.029 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.031 ± 0.001 | 0.074 |
| No FOV | 0 | 0 | 0 | 0 | 0 |

主要观察：

1. RL 的总变化率远高于两个控制基线；
2. RL 在稳定基线窗口内仍存在明显变化；
3. RL 的最坏相邻样本变化达到 0.189；
4. Estimated 非常平滑，但这种平滑伴随慢响应和累积饱和；
5. Fernandes 的变化主要由确定的运动规则和共同执行器产生；
6. No FOV 始终为零。

因此，不能仅依据响应延迟认定 RL 全面优于规则方法。RL 的主要优势是响应覆盖和多模态适应性，主要代价是输出波动。

---

## 19. 循环稳定性结果

### 19.1 RL 的逐循环趋势

| Cycle | 基线限制 | 循环平均限制 | 基线累积晕动症 | TV/s |
|---:|---:|---:|---:|---:|
| 1 | 0.018 ± 0.011 | 0.187 ± 0.002 | 0.000 ± 0.000 | 0.503 ± 0.014 |
| 2 | 0.074 ± 0.019 | 0.235 ± 0.006 | 0.016 ± 0.000 | 0.560 ± 0.012 |
| 3 | 0.089 ± 0.044 | 0.246 ± 0.008 | 0.028 ± 0.001 | 0.582 ± 0.018 |
| 4 | 0.108 ± 0.039 | 0.254 ± 0.006 | 0.039 ± 0.001 | 0.585 ± 0.016 |
| 5 | 0.097 ± 0.022 | 0.260 ± 0.008 | 0.050 ± 0.001 | 0.601 ± 0.025 |

RL 在所有循环中维持四类事件 100% 有效响应，但：

- 基线限制从约 0.018 上升到 0.097；
- 循环平均限制从约 0.187 上升到 0.260；
- 总变化率从约 0.503/s 上升到 0.601/s；
- Cycle 5 基线略低于 Cycle 4，因此漂移不是严格单调；
- 累积晕动症持续上升。

### 19.2 四种方法的漂移

| Method | 基线斜率/循环 | 基线第一末次差 | 循环均值斜率/循环 | 循环均值第一末次差 | 变化率斜率/循环 |
|---|---:|---:|---:|---:|---:|
| RL | 0.019 ± 0.008 | 0.079 ± 0.025 | 0.017 ± 0.002 | 0.074 ± 0.008 | 0.022 ± 0.005 |
| Estimated | 0.105 ± 0.001 | 0.469 ± 0.004 | 0.074 ± 0.001 | 0.340 ± 0.002 | 0.000 ± 0.000 |
| Fernandes | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | -0.001 ± 0.000 |
| No FOV | 0 | 0 | 0 | 0 | 0 |

### 19.3 Estimated 的累积饱和

Estimated 的逐循环基线限制为：

| Cycle | 基线限制 | 循环平均限制 |
|---:|---:|---:|
| 1 | 0.000 ± 0.000 | 0.118 ± 0.002 |
| 2 | 0.349 ± 0.004 | 0.394 ± 0.004 |
| 3 | 0.449 ± 0.003 | 0.448 ± 0.004 |
| 4 | 0.465 ± 0.005 | 0.457 ± 0.005 |
| 5 | 0.469 ± 0.004 | 0.458 ± 0.004 |

Estimated 从第二循环起快速进入较高基线限制，并接近稳定饱和。这解释了：

- Visual 事件没有正向响应幅度；
- Combined 后没有在恢复窗口内下降；
- 输出平滑但释放视场不及时；
- 高基线限制不能被解释为更好的动态调节。

### 19.4 Fernandes 与 No FOV

Fernandes：

- 每循环基线限制约为 0.200；
- 每循环平均限制约为 0.258；
- 基线和循环均值第一末次差接近 0；
- 输入重复时控制输出高度可重复。

No FOV：

- 所有循环基线和平均限制均为 0；
- 输出不存在漂移；
- 累积晕动症仍从 0 增至约 0.163，但不影响 FOV 输出。

---

## 20. 对 RQ2 的最终回答

RQ2 询问 RL 是否能在风险刺激增强后及时施加限制，并在刺激解除后及时释放视场。

最终结果支持以下结论：

1. RL 对四类事件均达到 100% 有效响应；
2. RL 对运动、视觉和综合输入都具有响应能力；
3. RL 在 Rotation 和 Combined 中比 Fernandes 更快；
4. Fernandes 在线速度事件中略快于 RL；
5. RL 是唯一有效响应纯 Visual Complexity 的方法；
6. RL 的所有有效响应都能在恢复窗口内形成向下越过；
7. Estimated 响应慢，并存在明显恢复失败；
8. RL 的恢复阶段仍存在 1.17-1.65 s 累计高限制；
9. RL 的快速响应伴随明显高于基线方法的输出变化。

因此，对 RQ2 的回答是：

> RL 表现出最全面的动态刺激响应能力，并能在所有事件中产生可检测的施加和解除行为。但它并非在所有运动事件中都比规则方法更快，也没有在平滑性上优于规则方法。其优势主要是对运动和视觉输入的统一响应，代价是较高的输出变化和一定恢复残留。

---

## 21. 对 RQ3 的最终回答

RQ3 询问 RL 在重复循环和长时间连续运行中是否保持稳定，累积状态是否导致漂移。

最终结果表明：

1. RL 在 5 个循环中始终保持四类事件 100% 有效响应；
2. 事件响应能力没有随循环消失；
3. 四个 seed 中均观察到相似的正向基线漂移；
4. RL 基线限制第一末次平均增加 0.079；
5. RL 循环平均限制第一末次平均增加 0.074；
6. RL 总变化率随循环增加，平均斜率为 0.022/循环；
7. RL 漂移明显小于 Estimated；
8. RL 漂移明显大于 Fernandes 和 No FOV；
9. Estimated 存在严重累积饱和；
10. Fernandes 在重复输入下最稳定，但不能响应纯视觉事件。

因此，对 RQ3 的回答是：

> RL 的事件响应关系具有良好的循环可重复性，但其绝对限制水平和输出变化率并非时间不变。策略在连续运行中表现出中等程度的基线漂移和波动增长，因此只能认为其功能响应稳定，而不能认为其输出完全无漂移或无振荡。

---

## 22. 假设评价

| 假设 | 结果 | 依据 |
|---|---|---|
| H1：RL 响应四类事件 | 支持 | 四类事件均为 20/20 |
| H2：RL 能在刺激后恢复 | 支持 | 四类事件恢复有效数均为 20/20 |
| H3：快速响应不依赖异常跳变 | 部分支持 | 无失控跳变，但最坏单步变化 0.189，明显高于基线 |
| H4：响应可跨循环重复 | 支持 | 5 个循环中有效响应率保持 100% |
| H5：无严重循环漂移 | 部分支持 | 漂移小于 Estimated，但基线仍增加 0.079 |
| H6：Estimated 受累积状态影响 | 支持 | 基线第一末次增加 0.469，Combined 无有效恢复 |
| H7：Fernandes 不响应纯视觉事件 | 支持 | Visual 响应率 0% |
| H8：No FOV 始终为零 | 支持 | 所有事件、循环均为零 |

---

## 23. 可以提出的结论

EXP2 支持以下结论：

1. RL 能统一响应线速度、旋转、视觉复杂度和综合刺激；
2. RL 的事件响应覆盖范围大于两个规则基线；
3. RL 对 Combined 的响应最快且幅度最大；
4. RL 在纯视觉事件中表现出规则运动基线不具备的适应性；
5. RL 的事件响应能力可以在连续 5 个循环中重复出现；
6. RL 的基线漂移远小于直接使用累积晕动症的 Estimated；
7. Fernandes 在确定运动输入下具有很高的时间稳定性和快速恢复；
8. Estimated 的累积积分器容易导致较高基线和恢复滞后；
9. 响应覆盖、响应速度、恢复、平滑性和漂移必须联合评价；
10. RL 的全面响应能力是以更高输出活动度为代价获得的。

---

## 24. 不能由 EXP2 单独提出的结论

EXP2 不能单独证明：

- RL 实际降低了人类晕动症；
- RL 比所有基线主观体验更舒适；
- 更大的 FOV 限制一定更有效；
- RL 的视觉响应一定对应真实用户症状；
- 当前模型可泛化到所有 VR 场景；
- 当前模型在真实头显上满足实时性能要求；
- 0.304 s 的响应一定是主观最优响应；
- 0.189 的最大单步变化一定不可接受；
- 四个 seed 足以代表所有场景随机性；
- PC 编辑器中的输出动态与所有头显刷新率完全一致。

这些问题需要用户实验、更多场景、更多独立重复或目标头显性能实验进一步验证。

---

## 25. 结果解释注意事项

### 25.1 100% 响应率不等于整体最优

RL 的四类事件响应率均为 100%，但它同时具有：

- 更高总变化率；
- 更高稳定基线波动；
- 更大单步变化；
- 恢复阶段残留限制；
- 正向循环漂移。

因此，响应率必须与动态代价共同报告。

### 25.2 提前限制不等于预测

本实验事件顺序固定，且事件间只有恢复阶段。提前限制可能来自：

- 前一事件残留；
- 累积风险状态；
- 策略输出振荡；
- 对固定事件序列的间接时间关联。

不能仅凭提前时间宣称策略具有预测能力。

### 25.3 恢复时间不代表恢复阶段完全平稳

恢复时间只记录第一次持续下降到阈值范围的时刻。RL 可能在此后再次上升，因此还必须报告恢复阶段高限制时间和 AUC。

### 25.4 Estimated 的平滑不代表合理

Estimated 的变化率很低，但主要原因包括：

- 积分器变化缓慢；
- 第二循环后基线已经很高；
- 输出接近饱和；
- 事件下降后无法及时释放。

长期维持高限制不能被视为合理的动态调节。

### 25.5 Fernandes 的稳定不代表适应性全面

Fernandes 在运动事件中快速、稳定且可重复，但它不读取视觉特征，因此无法处理运动不变的纯视觉复杂度事件。

### 25.6 种子数量

最终独立样本为 4 个 seed。结果在四个场景随机布局中重复出现，但：

- seed 数量仍然较少；
- 循环不能代替独立 seed；
- seed 间标准差应与均值同时报告；
- 结论应限制在当前场景生成规则和输入范围内。

---

## 26. 最终数据与复现文件

### 26.1 最终四种子归档

```text
results/FOVEvaluation/
EXP2_UNIFIED_CLOSED_LOOP_FORMAL_V1_FIRST_RUN_4SEED/
20260726_124742
```

### 26.2 归档说明和清单

- `ARCHIVE_README.md`
- `FINAL_DATASET_MANIFEST.json`
- `FILE_SHA256.csv`
- `experiment_config.json`
- `visual_calibration_profile.json`

### 26.3 自动质量报告

```text
analysis_exp2_closed_loop/closed_loop_quality_report.json
```

最终状态：

```text
inputInvarianceAllPassed = true
methodOrderRotationAllPassed = true
inputManipulationAllPassed = true
cycleInputRepeatabilityAllPassed = true
```

### 26.4 聚合分析文件

- `event_cycle_metrics.csv`：320 个事件-循环记录；
- `cycle_metrics.csv`：80 个循环记录；
- `event_stability_summary.csv`：seed 内事件稳定性；
- `drift_summary.csv`：循环漂移；
- `smoothness_summary.csv`：平滑性；
- `event_aligned_curves.csv`：事件对齐平均曲线；
- `event_aligned_cycle_curves.csv`：逐 seed、循环事件曲线；
- `input_invariance_checks.csv`：方法间输入一致性；
- `method_order_checks.csv`：方法顺序；
- `input_manipulation_checks.csv`：事件操控；
- `cycle_input_repeatability_checks.csv`：循环输入重复性。

### 26.5 关键配置和锁定文件

- `EXP2_FORMAL_LOCK.md`
- `Assets/RPGPP_LT/Scene/rpgpp_lt_scene_1.0.unity`
- `Assets/ML-Agents/Evaluation/FOVAdapt.onnx`
- `results/FOVEvaluation/visual_calibration_profile_v2.json`

正式锁定哈希：

| Artifact | SHA-256 |
|---|---|
| RL model | `0b3d14b53aedb4ef0d2eb982b4d0d4d4c3f928d3d6ed7b7715a970a5d83e0bb0` |
| Visual calibration | `1ca141f49b8f0a9d53626ff7a3925a0d456accbb9ce2b0f6cf46e7f9a7a95ce2` |
| Formal scene | `adc683fb2b05bf58cb2d6dfee195f166fffdc8483a5b69038d98689f11d0a523` |
| Evaluation runner | `ac2b7bf369ee440463bdf39679840e25ae3d1cc36d58a6ddede2504b99db2717` |
| Analysis script | `d69499cc95d6250aec50bac91f5dc02c10d267f4659b1c3289958a39b5623504` |

### 26.6 主要实现文件

- `Assets/Script/Evaluation/EXP2TimingDesign.cs`
- `Assets/Script/Evaluation/PlannedTrajectoryFollower.cs`
- `Assets/Script/Evaluation/ProceduralVisualSceneGenerator.cs`
- `Assets/Script/Evaluation/FOVEvaluationRunner.cs`
- `Assets/Script/Evaluation/FOVEvaluationDataLogger.cs`
- `Assets/Script/FOVAgent.cs`
- `Assets/Script/FOVController.cs`
- `Assets/Script/CybersicknessEstimator.cs`
- `Assets/Script/VisualMotionCollector.cs`
- `Tools/analysis/exp2_closed_loop.py`

---

## 27. 可直接用于论文的方法概述

> EXP2 employed a programmatically generated closed route to evaluate FOV adjustment timing and cycle-to-cycle stability. Each 70-s cycle comprised a 6-s baseline followed by linear-speed, rotation, visual-complexity, and combined events. Every event contained a 1-s smooth rise, an 8-s high-stimulus interval, a 1-s smooth fall, and a 6-s recovery interval. Five cycles were executed continuously without resetting controller or risk-estimator state between cycles. Four independently seeded scenes were evaluated. For each seed, a shared 350-s motion, visual-feature, and pre-intervention risk trace was captured and replayed for RL, Estimated Sickness, Fernandes-Feiner, and No-FOV methods. A response was considered effective when normalized FOV restriction exceeded the event baseline by 0.05 for at least 0.3 s. Timing metrics were analysed per event within cycle, whereas drift and smoothness metrics were analysed across the five cycles. Seeds were treated as independent units and cycles as repeated measurements.

---

## 28. 最终总结

EXP2 使用一个 70 s 程序化闭环将线速度、旋转、视觉复杂度和综合刺激依次组织在同一循环中，并连续重复 5 次。四种方法在四个独立 seed 下接收相同输入轨迹，从而在同一数据集中同时评价调节时机和时间稳定性。

RL 在四类事件中均达到 100% 有效响应，并且是唯一能稳定响应纯视觉复杂度事件的方法。它在 Combined 中响应最快，在 Rotation 和 Combined 中快于 Fernandes，并在所有事件中都能形成有效恢复。因此，RL 的主要优势是对运动和视觉刺激的统一、全面响应。

但是，RL 的总变化率、基线波动和最大单步变化明显高于规则方法。连续循环还使其基线限制平均增加约 0.079，循环平均限制增加约 0.074，变化率也随循环提高。因此，RL 的事件响应能力具有重复性，但输出并非完全无漂移或无振荡。

Estimated 输出平滑，但累积风险使其从第二循环起快速进入高基线限制，并在 Combined 后无法及时恢复。Fernandes 对运动事件快速、稳定且可重复，但不能响应纯视觉复杂度。No FOV 始终保持零限制。

最终结论是：RL 在调节覆盖范围和多模态适应性方面表现最好，但在平滑性和长期漂移方面仍有明确改进空间。EXP2 支持“RL 能够动态响应并重复产生适应行为”，但不支持“RL 已经实现完全平滑、无漂移的最优 FOV 控制”。
