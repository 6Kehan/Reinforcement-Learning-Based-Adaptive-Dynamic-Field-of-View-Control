# EXP3：PICO 4 固定随机运动轨迹下的实时性能与长期运行稳定性实验

## 1. 文档状态

- 实验编号：`EXP3`
- 正式实验名称：`EXP3_PICO4_FIXED_TRACE_V2`
- 实验状态：已完成
- 实验平台：PICO 4 独立式 VR 头显
- 正式实验日期：2026-07-27
- 正式会话开始时间：2026-07-27 15:37:32（北京时间）
- 正式会话完成时间：2026-07-27 16:36:37（北京时间）
- 正式测量时长：4 种方法 × 10 min = 40 min
- 包含预热与冷却的总流程时长：约 59 min
- 正式结果目录：  
  `PulledResults/Run_20260727_153717/EXP3_PICO4_FIXED_TRACE_V2_20260727_073732`
- 固定随机种子：`20260726`
- 正式轨迹 SHA-256：  
  `680bca67bb1ec74f597182bd220c8d807846812028cfe99eacf46731eb65194f`
- 四种方法：`NoFOVRestriction`、`FernandesFeinerFOV`、`EstimatedSicknessFOV`、`RLPolicy`
- 正式 APK 版本：`1.0.1`

本文档记录 EXP3 的研究问题、实验设计、固定运动轨迹、方法定义、PICO 4 部署环境、采集流程、指标定义、数据质量检查、完整结果、最终判断、局限性以及复现文件。

---

## 2. 实验背景

前序实验已经在受控仿真条件下比较了不同 FOV 控制方法的行为。EXP3 不再考察多场景、多负载等级或额外长时间运行，而是回答一个更具体的部署问题：

> 在目标 PICO 4 头显、最初的 RPGPP 训练场景和完全相同的 10 分钟随机运动输入下，RL FOV 控制方法能否持续实时运行，并且不会相较规则方法引入明显的长期性能或内存稳定性问题？

本实验最重要的公平性约束是：四种方法不能分别生成随机运动。程序必须先使用固定种子生成一条完整的 10 分钟运动轨迹，然后由四种方法从同一个起点完整回放同一个内存轨迹对象。否则，方法间性能差异可能来自视角、运动或画面内容差异，而不是控制方法本身。

EXP3 因此采用以下收敛后的结构：

```text
1 个固定 RPGPP 场景
1 条固定 10 分钟随机运动轨迹
4 种 FOV 方法
每种方法正式测量 10 分钟
总正式采集时间 40 分钟
```

---

## 3. 研究问题与判定标准

### 3.1 核心研究问题 RQ3

> RLPolicy 在 PICO 4 上回放相同 10 分钟运动输入时，是否能够维持目标刷新率、控制 CPU/GPU 开销、避免额外晚帧或合成帧、保持内存稳定，并且在后半段不出现持续性能下降？

### 3.2 子问题

1. 四种方法是否均能基本维持 90 Hz？
2. RL 是否显著增加主线程、GPU 或帧时间开销？
3. RL 是否显著增加晚帧、丢帧或重投影/合成帧代理量？
4. 10 分钟内是否存在持续内存增长或逐帧 GC 分配？
5. RL 在后 5 分钟是否出现帧时间恶化？
6. RL 单次推理耗时是否足够低，能够嵌入 90 Hz 运行预算？
7. 四种方法记录的 FOV reduction 是否证明各控制器在正式回放中确实介入？

### 3.3 预注册式最终判断条件

如果 RL 在相同 10 分钟运动输入下满足以下条件，则认为它能够在该型号头显和当前配置下实时运行：

1. 基本满足目标刷新率对应的帧时间预算；
2. 相较规则方法没有明显增加超时帧、晚帧或重投影代理；
3. 没有持续内存增长；
4. 后半段没有明显性能下降；
5. 推理时间相对 90 Hz 的 11.111 ms 帧预算足够小。

本实验只有每种方法一次 10 分钟正式运行，因此结果用于部署可行性与稳定性判断，不用于总体推断统计或显著性检验。

---

## 4. 总体实验设计

### 4.1 实验类型

EXP3 是一个固定输入、方法内连续测量、方法间配对比较的设备部署实验。

| 类型 | 内容 |
|---|---|
| 固定场景 | RPGPP 原始训练场景的 EXP3 部署版本 |
| 固定输入 | 10 分钟程序化随机运动轨迹 |
| 方法因素 | 4 种 FOV 控制方法 |
| 正式运行 | 每种方法 600 s |
| 预热 | 每种方法正式测量前 60 s |
| 冷却 | 相邻方法之间 300 s 低负载等待 |
| 目标刷新率 | 90 Hz |
| 帧预算 | 11.111 ms |

### 4.2 方法顺序

正式实验使用固定顺序：

1. `NoFOVRestriction`
2. `FernandesFeinerFOV`
3. `EstimatedSicknessFOV`
4. `RLPolicy`

固定顺序的缺点是顺序和方法不能完全分离，因此实验通过每种方法相同的 60 s 预热和方法间 300 s 低负载冷却降低设备温升带来的偏差。正式结果仍同时报告每段开始、结束、平均和峰值 GPU 温度，以便检查残余顺序效应。

### 4.3 自动时间线

```text
NoFOV 预热 60 s → 正式 600 s
→ 冷却 300 s
Fernandes 预热 60 s → 正式 600 s
→ 冷却 300 s
Estimated 预热 60 s → 正式 600 s
→ 冷却 300 s
RL 预热 60 s → 正式 600 s
```

总时间为：

```text
4 × 60 s 预热
+ 4 × 600 s 正式测量
+ 3 × 300 s 冷却
= 3540 s
= 59 min
```

---

## 5. 运行环境

### 5.1 目标头显

| 项目 | 信息 |
|---|---|
| Device | PICO 4 |
| Unity 自动识别型号 | `Pico A8210` |
| RAM | 8 GB |
| 面板分辨率 | 4320 × 2160 |
| Android | Android 10 / API 29 |
| 正式运行时系统标识 | `5.13.7/smartcm.1761755159` |
| CPU | Qualcomm XR2 平台 |
| 目标刷新率 | 90 Hz |
| PICO VR app version | 1.1.9 |

项目最初记录的系统版本为 `5.11.2.S`。正式实验前已选择升级 PICO 系统；因此正式会话 `protocol.json` 中自动记录的 Android 10 / API 29 与 `5.13.7/smartcm.1761755159` 是本次正式运行应采用的设备环境记录。

### 5.2 Unity 与运行时

| 项目 | 正式值 |
|---|---|
| Unity | `6000.3.7f1` |
| 构建平台 | Android |
| APK | Release |
| 应用包名 | `com.fovresearch.exp3.pico4` |
| 正式应用版本 | `1.0.1` |
| 渲染管线 | URP |
| XR | Unity XR Management + OpenXR |
| ML-Agents | `4.0.3` |
| OpenXR package | `1.16.1` |
| URP package | `17.3.0` |
| Application target FPS | 90 |
| Unity VSync | 关闭，由 XR runtime 控制呈现 |

### 5.3 永不息屏

正式采集期间使用多层机制避免设备休眠：

- Unity `Screen.sleepTimeout = SleepTimeout.NeverSleep`；
- Android Activity 设置 `KEEP_SCREEN_ON`；
- 正式 PC 脚本临时启用 PICO USB 常亮和最大休眠时间；
- 脚本每 30 s 检查一次 `Wakefulness=Awake`；
- 正常结束或异常退出后恢复实验前的设备设置。

正式会话没有因息屏、暂停或失焦生成 `INVALID.txt`。

---

## 6. 场景与输入控制

### 6.1 固定训练场景

正式场景为：

```text
Assets/RPGPP_LT/Scene/rpgpp_lt_scene_EXP3.unity
```

该场景来自最初的 RPGPP 训练场景。实验中：

- 不生成新地形；
- 不生成新的程序化视觉物体；
- 不切换其他场景；
- 不改变场景负载等级；
- 不启用前序实验的程序化场景生成器；
- Build Settings 只包含正式 EXP3 场景。

### 6.2 禁用真实输入

程序启动时禁用可能改变实验轨迹的旧组件和输入组件，包括：

- `FirstPersonController`
- `StarterAssetsInputs`
- `PlayerInput`
- `DecisionRequester`
- 前序 evaluation runner 和 trajectory follower

因此头显姿态、手柄、键盘或用户动作不会作为运动命令。头显只负责显示程序化相机轨迹和执行 XR 渲染。

### 6.3 相同画面内容

四种方法的相机根节点均按同一轨迹样本设置位置和旋转。正式测量前，程序会重置：

- 相机位置与姿态；
- FOV controller；
- state collector；
- sickness estimator；
- visual motion collector 历史；
- RL evaluation state。

每种方法正式阶段均从轨迹第 0 个样本重新开始，因此相同 `trace_s` 对应相同位置、朝向、线速度、转向和俯仰。

---

## 7. 固定随机运动轨迹

### 7.1 生成参数

| 参数 | 正式值 |
|---|---:|
| 随机种子 | `20260726` |
| 持续时间 | 600 s |
| 轨迹采样间隔 | 0.02 s |
| 轨迹采样频率 | 50 Hz |
| 样本数 | 30,001 |
| 正式 SHA-256 | `680bca67...65194f` |

随机生成器为固定种子的 `XorShift32`。每隔随机的 2–6 s 更新一次目标线速度、目标观察偏航和目标俯仰；当前值通过有限变化率平滑逼近目标值。

### 7.2 运动组成

随机序列组合：

- 线速度；
- 线性加速与减速；
- 路径转向；
- 观察偏航；
- 俯仰；
- 角速度变化。

相机沿 RPGPP 场景中的闭合 Catmull–Rom 路径按弧长运动。路线本身、随机目标和全部轨迹样本在四种方法之间不变。

### 7.3 正式轨迹实测范围

| 指标 | 最小值 | 最大值 | 平均值或平均绝对值 |
|---|---:|---:|---:|
| 线速度 | 0.6548 m/s | 1.8478 m/s | 1.2856 m/s |
| 线加速度 | -0.8000 m/s² | 0.8000 m/s² | 平均绝对值 0.1025 m/s² |
| 偏航角速度 | -60.0006°/s | 60.0037°/s | 平均绝对值 10.9558°/s |
| 俯仰角 | -7.9300° | 7.9816° | 平均绝对值 3.7752° |
| 总角速度 | 0°/s | 61.2298°/s | 11.2996°/s |

### 7.4 一致性证据

以下文件中的四种方法均记录相同轨迹哈希：

```text
680bca67bb1ec74f597182bd220c8d807846812028cfe99eacf46731eb65194f
```

`COMPLETE.json` 同样保存该哈希和 `methodCount = 4`。这证明四种方法没有分别随机生成运动，而是完整回放同一条固定输入轨迹。

---

## 8. 四种方法

### 8.1 NoFOVRestriction

```text
targetFOVReduction = 0
```

该方法完全不限制视野，作为无干预性能参考。

### 8.2 FernandesFeinerFOV

Fernandes–Feiner 规则同时读取线速度和角速度：

```text
motionFraction =
    max(clamp01(linearSpeed / 1.85),
        clamp01(angularSpeed / 60))

targetFOVReduction = motionFraction × 0.4
```

它是确定性运动规则，不执行神经网络推理。

### 8.3 EstimatedSicknessFOV

Estimated 方法把累计 sickness estimator 输出映射为 FOV reduction：

```text
targetFOVReduction =
    InverseLerp(0.01, 0.06, normalizedSickness) × 0.4
```

它使用规则化风险估计，不执行神经网络推理。

### 8.4 RLPolicy

RL 方法使用训练完成的 ML-Agents 模型，以推理模式运行。决策间隔为：

```text
0.1 s = 10 Hz
```

每次决策输出新的 FOV 控制目标，实际遮罩变化仍通过所有方法共用的 `FOVController` 执行。

### 8.5 公共控制约束

四种方法共用：

- 同一个最大 FOV reduction：`0.4`；
- 同一个 FOV 平滑执行器；
- 同一个场景、相机和渲染配置；
- 同一个固定运动轨迹；
- 同样的预热和正式运行时长；
- 同一套逐帧性能记录器。

因此，除控制逻辑和由此产生的 FOV reduction 外，方法间没有人为改变场景负载。

---

## 9. 指标与统计口径

### 9.1 Unity 逐帧指标

Unity 在正式 600 s 内逐帧记录：

- 帧间隔与 FPS；
- CPU 主线程耗时；
- 可用时的渲染线程耗时；
- 可用时的 Unity GPU 帧耗时；
- XR App CPU/GPU 与 compositor GPU；
- dropped-frame 与 frame-present 计数；
- Unity allocated、reserved 和 Mono memory；
- 每帧 GC allocation；
- Android PSS 与 thermal status；
- 当前实际 FOV reduction；
- RL 推理耗时。

### 9.2 PICO 系统指标

PC 端通过 ADB 持续保存 PICO `PxrMetric` 日志，约每秒一条，包含：

- FPS 与目标 FPS；
- App CPU；
- App GPU；
- App frame work；
- ATW GPU；
- `FrmLate`；
- SpaceWarp 状态；
- VSync delay；
- GPU 利用率、时钟和温度。

### 9.3 统计定义

- 平均 FPS：`1000 / 平均帧间隔(ms)`；
- 1% low FPS：最慢 1% 帧的平均帧间隔取倒数；
- P95/P99 帧时间：帧间隔的第 95/99 百分位；
- 超预算比例：`frame_ms > 11.111111 ms` 的帧比例；
- 内存趋势：对完整 10 分钟逐帧内存作线性回归，换算为 MB/min；
- 前后半段：前 5 分钟和后 5 分钟分别求平均；
- PICO late frame：PICO `FrmLate` 计数；
- 合成/重投影代理：由 FPS 缺口或重复 present 构造的代理，不等同于精确 compositor 帧计数。

### 9.4 重要解释边界

PICO `FrmTime` / App frame work 是 CPU 与 GPU 工作量的组合指标，而 CPU 和 GPU 可以并行。因此其大于 11.111 ms 的比例不能单独解释为真实错过显示帧。

同样，Unity 帧间隔在 90 Hz VSync 附近围绕 11.111 ms 轻微波动。使用无容差的严格 `>` 判断，会使约一半样本被标记为“超预算”，即使 PICO 实际持续报告 90 FPS。因此超预算比例只能用于四种方法之间的相对比较，不能直接当作丢帧率。

---

## 10. 数据完整性与质量控制

### 10.1 完成状态

`COMPLETE.json` 记录：

```json
{
  "status": "COMPLETE",
  "experimentId": "EXP3_PICO4_FIXED_TRACE_V2",
  "methodCount": 4
}
```

正式目录中不存在 `INVALID.txt`。四个方法的 `completionStatus` 均为 `COMPLETE`。

### 10.2 样本数

| 方法 | Unity 帧记录 | PICO 系统样本 | 正式时长 |
|---|---:|---:|---:|
| NoFOVRestriction | 54,000 | 597 | 600 s |
| FernandesFeinerFOV | 54,001 | 596 | 600 s |
| EstimatedSicknessFOV | 54,001 | 596 | 600 s |
| RLPolicy | 54,000 | 596 | 600 s |

合计：

```text
216,002 条 Unity 逐帧记录
2,385 条 PICO 系统记录
30,001 个固定运动轨迹样本
```

### 10.3 能力可用性

| 指标 | 状态 |
|---|---|
| Unity 帧间隔 | 可用 |
| Unity 主线程 | 可用 |
| Unity render thread | 不可用 |
| Unity GPU frame timing | 不可用 |
| PICO App CPU | 可用 |
| PICO App GPU | 可用 |
| Unity dropped-frame 精确计数 | 不可用 |
| Unity repeated-present 精确计数 | 不可用 |
| PICO `FrmLate` | 可用 |
| FPS 缺口合成代理 | 可用 |
| Unity allocated memory | 可用 |
| Android PSS | 可用 |
| 每帧 GC allocation | 可用 |
| RL inference timing | 可用 |

所有 `-1` 均代表运行时/API 没有暴露指标，不代表数值为 0。

---

## 11. 帧率与帧时间结果

### 11.1 Unity 逐帧汇总

| 方法 | 平均 FPS | 1% low FPS | 平均帧时间 ms | P95 ms | P99 ms | 严格超预算比例 |
|---|---:|---:|---:|---:|---:|---:|
| NoFOVRestriction | 89.9983 | 78.8412 | 11.1113 | 11.9246 | 12.3319 | 52.3815% |
| FernandesFeinerFOV | 89.9983 | 79.1763 | 11.1113 | 11.9027 | 12.2836 | 52.3731% |
| EstimatedSicknessFOV | 89.9981 | 79.3547 | 11.1114 | 11.8848 | 12.2880 | 52.2638% |
| RLPolicy | 89.9965 | 78.7090 | 11.1115 | 11.9416 | 12.3455 | 51.8815% |

四种方法的平均 FPS 差异小于 `0.002 FPS`。RL 相对 NoFOV：

```text
平均 FPS 差异       = -0.0018 FPS
平均帧时间差异     = +0.000224 ms
P95 帧时间差异     = +0.0169 ms
P99 帧时间差异     = +0.0135 ms
超预算比例差异     = -0.5000 个百分点
```

这些差异都远小于一帧预算，且没有表现出 RL 特有的帧率下降。

### 11.2 PICO FPS

| 方法 | PICO 平均 FPS | 最低 FPS | P5 FPS | 前半段 FPS | 后半段 FPS |
|---|---:|---:|---:|---:|---:|
| NoFOVRestriction | 90.0000 | 90 | 90 | 90.0000 | 90.0000 |
| FernandesFeinerFOV | 90.0000 | 90 | 90 | 90.0000 | 90.0000 |
| EstimatedSicknessFOV | 90.0017 | 90 | 90 | 90.0000 | 90.0034 |
| RLPolicy | 90.0000 | 89 | 90 | 89.9966 | 90.0034 |

PICO 系统层面四种方法均稳定维持 90 Hz。RL 只有个别系统采样点出现 89 FPS，P5 仍为 90 FPS，后半段没有下降。

---

## 12. CPU 与 GPU 结果

### 12.1 CPU

| 方法 | Unity 主线程 ms | PICO App CPU 平均 ms | P95 ms | P99 ms |
|---|---:|---:|---:|---:|
| NoFOVRestriction | 4.0187 | 3.5896 | 4.3300 | 4.4800 |
| FernandesFeinerFOV | 3.9247 | 3.4902 | 4.2000 | 4.3400 |
| EstimatedSicknessFOV | 3.9204 | 3.4999 | 4.2400 | 4.3710 |
| RLPolicy | 4.0357 | 3.5600 | 4.2600 | 4.3605 |

RL 相对两种规则方法平均值：

```text
Unity 主线程增加约 0.1132 ms
PICO App CPU 增加约 0.0650 ms
```

但 RL 的主线程和 PICO App CPU 均未超过 NoFOV 的相应尾部值，四种方法整体仍处于相近范围。

### 12.2 GPU

| 方法 | PICO App GPU 平均 ms | P95 ms | P99 ms | 平均利用率 | 峰值利用率 |
|---|---:|---:|---:|---:|---:|
| NoFOVRestriction | 7.0818 | 9.4900 | 9.7100 | 69.93% | 99% |
| FernandesFeinerFOV | 7.1562 | 9.5100 | 9.7005 | 69.98% | 99% |
| EstimatedSicknessFOV | 7.1154 | 9.4825 | 9.6610 | 69.84% | 99% |
| RLPolicy | 7.1308 | 9.4925 | 9.6915 | 69.44% | 99% |

RL 的平均 App GPU 比 NoFOV 高 `0.0490 ms`，但比两种规则方法的平均值低约 `0.0050 ms`。四种方法的 P99 App GPU 均低于 90 Hz 的 11.111 ms 帧预算。

Unity 运行时没有提供独立 render-thread 与 GPU frame timing，因此报告不伪造这两项为 0；GPU 判断使用 PICO App GPU 作为正式替代指标。

---

## 13. 晚帧、丢帧与重投影代理

| 方法 | PICO `FrmLate` | Late 比例 | FPS 缺口合成代理 | SpaceWarp 开启比例 |
|---|---:|---:|---:|---:|
| NoFOVRestriction | 8 | 1.3400% | 0 | 0 |
| FernandesFeinerFOV | 17 | 2.3490% | 0 | 0 |
| EstimatedSicknessFOV | 9 | 1.5101% | 0 | 0 |
| RLPolicy | 15 | 2.0134% | 0.001864% | 0 |

RL 的 `FrmLate = 15`，处于其他方法的 `8–17` 范围内，并未超过 Fernandes。RL 的 FPS 缺口合成代理为 `0.001864%`，约为十万分之 1.86；其他方法为 0。该差异极小，没有伴随平均 FPS、P5 FPS或后半段性能下降。

需要严格区分：

- PICO `FrmLate` 是运行时晚帧指标；
- FPS 缺口合成代理不是精确的重投影帧数；
- Unity XR API 没有暴露精确 dropped-frame 和 repeated-present 计数；
- 因此本实验可以得出“未观察到 RL 明显增加晚帧或合成代理”的结论；
- 但不能声称“精确丢帧数为 0”或“精确重投影率为 0”。

---

## 14. 内存与 GC 结果

### 14.1 Unity allocated memory

| 方法 | 平均 MB | 峰值 MB | 趋势 MB/min | 前 5 min MB | 后 5 min MB |
|---|---:|---:|---:|---:|---:|
| NoFOVRestriction | 160.7327 | 160.9409 | +0.00637 | 160.7191 | 160.7462 |
| FernandesFeinerFOV | 160.8091 | 161.0114 | +0.00404 | 160.7996 | 160.8186 |
| EstimatedSicknessFOV | 160.8191 | 161.0261 | -0.00034 | 160.8202 | 160.8179 |
| RLPolicy | 160.9126 | 161.1177 | +0.00498 | 160.9026 | 160.9226 |

RL 的线性趋势为：

```text
+0.00498 MB/min
```

按 10 分钟外推仅约 `+0.050 MB`。后 5 分钟比前 5 分钟高约 `0.0199 MB`，没有形成持续、具有工程意义的内存增长。

### 14.2 Android PSS

| 方法 | 平均 PSS MB | 峰值 PSS MB | 趋势 MB/min |
|---|---:|---:|---:|
| NoFOVRestriction | 340.6996 | 341.7178 | +0.24077 |
| FernandesFeinerFOV | 339.0160 | 339.5645 | +0.02574 |
| EstimatedSicknessFOV | 339.5318 | 340.6553 | -0.12761 |
| RLPolicy | 339.7334 | 340.7246 | -0.01858 |

RL 的 Android PSS 趋势为负，未出现系统进程内存持续增长。NoFOV 的 PSS 回归趋势相对较高，但 10 分钟尺度仍只有约 2.4 MB，且没有对应的 Unity allocated memory 增长或性能下降。

### 14.3 每帧 GC

四种方法：

```text
平均 GC allocated = 0.0 KB/frame
```

正式运行中没有观察到持续逐帧托管分配。该指标由 Unity 主线程 allocated-bytes 计数器提供。

---

## 15. 10 分钟内的变化趋势

### 15.1 前后半段帧时间

| 方法 | 前 5 min ms | 后 5 min ms | 后半段变化 ms |
|---|---:|---:|---:|
| NoFOVRestriction | 11.111368 | 11.111264 | -0.000104 |
| FernandesFeinerFOV | 11.111378 | 11.111255 | -0.000123 |
| EstimatedSicknessFOV | 11.111445 | 11.111255 | -0.000191 |
| RLPolicy | 11.111588 | 11.111494 | -0.000093 |

四种方法后半段帧时间均没有增加。RL 后半段反而比前半段低约 `0.000093 ms`。

### 15.2 PICO GPU 前后半段

| 方法 | 前 5 min App GPU ms | 后 5 min App GPU ms | 变化 ms |
|---|---:|---:|---:|
| NoFOVRestriction | 7.5138 | 6.6512 | -0.8626 |
| FernandesFeinerFOV | 7.5972 | 6.7151 | -0.8821 |
| EstimatedSicknessFOV | 7.5157 | 6.7151 | -0.8006 |
| RLPolicy | 7.5318 | 6.7297 | -0.8021 |

所有方法后半段的 App GPU 时间均下降，而不是随温度升高持续恶化。

### 15.3 分钟级稳定性

逐分钟平均帧时间始终约为 11.11 ms。RL 第 1 分钟和第 10 分钟分别为：

```text
第 1 分钟：11.11156 ms
第 10 分钟：11.11015 ms
```

RL 的 Unity allocated memory：

```text
第 1 分钟：160.8794 MB
第 10 分钟：160.9251 MB
```

该变化约 `0.0457 MB`，与全段回归趋势一致，不构成持续泄漏证据。

---

## 16. 温度与顺序影响

| 方法 | 开始 GPU 温度 | 结束 GPU 温度 | 平均温度 | 峰值温度 |
|---|---:|---:|---:|---:|
| NoFOVRestriction | 62.1°C | 65.2°C | 63.54°C | 68.7°C |
| FernandesFeinerFOV | 61.4°C | 65.2°C | 64.02°C | 79.9°C |
| EstimatedSicknessFOV | 62.1°C | 64.5°C | 64.18°C | 70.6°C |
| RLPolicy | 63.3°C | 66.8°C | 65.52°C | 72.2°C |

RL 作为最后一种方法，其开始和平均温度略高，说明固定 5 分钟冷却减弱但没有完全消除顺序影响。尽管如此：

- RL 仍维持 90 FPS；
- RL 后半段帧时间没有上升；
- RL 后半段 App GPU 时间下降；
- RL 的 P99 GPU 时间与其他方法相当；
- 没有出现热积累导致的明显降频或持续性能下降。

Fernandes 的 `79.9°C` 峰值明显高于其平均值和结束值，更像单点瞬态或遥测尖峰；报告保留该值，不将其删除，也不据此单独判断该方法更差。

---

## 17. RL 推理时间

| 指标 | RLPolicy |
|---|---:|
| 决策频率 | 10 Hz |
| 推理次数 | 6,001 |
| 平均推理时间 | 0.4631 ms |
| P95 推理时间 | 0.5920 ms |
| P99 推理时间 | 0.6789 ms |

相对 90 Hz 帧预算：

```text
平均推理 / 11.111 ms = 4.17%
P99 推理 / 11.111 ms = 6.11%
```

RL 推理本身没有接近单帧预算上限。结合 RL 的主线程、PICO App CPU、平均 FPS 和 P99 GPU 结果，推理可以在当前模型、当前决策频率和 PICO 4 配置下实时执行。

---

## 18. FOV 控制实际介入情况

逐帧 CSV 保存的是平滑执行后的 `currentActualFOVReduction`，而不是只保存目标值。

| 方法 | 平均 reduction | P95 | 最大值 | reduction > 0 的帧比例 |
|---|---:|---:|---:|---:|
| NoFOVRestriction | 0.0000 | 0.0000 | 0.0000 | 0% |
| FernandesFeinerFOV | 0.2899 | 0.3992 | 0.4000 | 99.996% |
| EstimatedSicknessFOV | 0.3275 | 0.3886 | 0.3990 | 99.404% |
| RLPolicy | 0.1005 | 0.2847 | 0.3976 | 97.978% |

该结果证明：

- NoFOV 按设计保持零限制；
- 三种 FOV 方法在正式 10 分钟测量中确实输出了非零限制；
- RL 不仅执行了推理，而且控制输出实际到达共享 FOV 执行器；
- 四种方法性能接近不能解释为“FOV 控制完全没有介入”。

不同方法的平均 reduction 不同，因此本实验比较的是各方法在真实控制行为下的端到端运行性能，而不是强行设置相同遮罩半径的纯 shader 微基准。

---

## 19. 四种方法的综合比较

### 19.1 核心结果

| 方法 | 平均 FPS | 主线程 ms | PICO GPU ms | Late | 内存趋势 MB/min | 平均 FOV reduction |
|---|---:|---:|---:|---:|---:|---:|
| NoFOVRestriction | 89.9983 | 4.0187 | 7.0818 | 8 | +0.00637 | 0.0000 |
| FernandesFeinerFOV | 89.9983 | 3.9247 | 7.1562 | 17 | +0.00404 | 0.2899 |
| EstimatedSicknessFOV | 89.9981 | 3.9204 | 7.1154 | 9 | -0.00034 | 0.3275 |
| RLPolicy | 89.9965 | 4.0357 | 7.1308 | 15 | +0.00498 | 0.1005 |

### 19.2 如何理解“几乎一样”

四种方法性能接近不是实验失败，而是一个有意义的部署结果：

- 三种 FOV 控制方法的遮罩和控制逻辑没有给 GPU 增加明显额外负载；
- RL 推理没有把主线程推到预算边界；
- PICO 的 GPU 成本主要由固定 RPGPP 场景和 XR 渲染承担；
- 方法间控制计算差异相对整个渲染管线很小；
- 因此最合理的性能结论不是“某种方法显著更快”，而是“RL 的额外成本在当前配置下可忽略，且没有破坏长期稳定性”。

本实验不评价哪种方法能更有效降低晕动症。FOV 行为有效性、舒适度和视觉质量需要由前序控制实验或用户实验回答；EXP3 只回答部署性能和稳定性。

---

## 20. 自动判定文件的边界误报

自动分析生成的 `EXP3_judgement.txt` 包含：

```text
FAIL: RL average frame time exceeds the 90 Hz budget.
```

触发该行的数值为：

```text
90 Hz 理论预算       = 11.111111 ms
RL 平均帧时间        = 11.111541 ms
差值                 = 0.000430 ms
相对差               = 0.0039%
```

自动脚本使用无容差的严格数值比较，因此把 VSync 周期周围的浮点与采样误差判为失败。该判定与同一会话的以下事实冲突：

- RL `refreshRateStatus = PASS`；
- PICO 平均 FPS = 90.0；
- PICO P5 FPS = 90；
- PICO 后半段 FPS 没有下降；
- RL P99 App GPU = 9.6915 ms，低于 11.111 ms；
- RL 严格超预算比例并未高于其他方法；
- RL late-frame 数处于其他方法范围内；
- RL 后半段帧时间没有恶化。

因此，该自动 `FAIL` 应解释为“零容差边界检查的数值误报”，而不是实际运行失败。报告保留原始判定文件并说明原因，不篡改原始输出。

---

## 21. 对 RQ3 的最终回答

RQ3 问：

> RLPolicy 在 PICO 4 上回放相同 10 分钟运动输入时，是否能够持续实时运行，并且不会相较规则方法引入明显的长期性能或内存稳定性问题？

最终回答为：

> 可以。在正式 PICO 4 会话中，RLPolicy 完整运行 600 s，平均 FPS 为 89.9965，PICO 系统平均和 P5 FPS 均为 90。其 P99 App GPU 为 9.6915 ms，主线程平均为 4.0357 ms；6,001 次推理的平均、P95 和 P99 耗时分别为 0.4631、0.5920 和 0.6789 ms。RL 的 PICO late-frame 数为 15，处于其他方法 8–17 的范围内；FPS 缺口合成代理仅为 0.001864%，没有 SpaceWarp。Unity allocated memory 趋势为 +0.00498 MB/min，Android PSS 趋势为负，每帧 GC 分配为 0。后 5 分钟帧时间没有增加，PICO App GPU 时间反而下降。因此，在当前 PICO 4、RPGPP 场景、90 Hz、10 Hz 决策频率和当前模型配置下，RL 系统满足实时运行与 10 分钟稳定性要求。

逐项判定：

| 判定条件 | 结果 | 证据 |
|---|---|---|
| 基本满足目标帧预算 | 通过 | 90 FPS；P99 GPU 9.6915 ms |
| 无明显额外超时/晚帧 | 通过 | 超预算比例未增加；Late 位于基线范围 |
| 无明显重投影增加 | 通过但有代理限制 | 代理 0.001864%；SpaceWarp 0 |
| 无持续内存增长 | 通过 | Unity +0.00498 MB/min；PSS 为负趋势 |
| 后半段无性能下降 | 通过 | 帧时间不升；GPU 时间下降 |
| 推理足够实时 | 通过 | 平均 0.4631 ms；P99 0.6789 ms |

---

## 22. 可以提出的结论

基于本次正式实验，可以合理声称：

1. 四种方法完整回放了相同的 10 分钟固定随机运动轨迹；
2. 四种方法均在 PICO 4 上基本维持 90 Hz；
3. RL 相较 NoFOV 和两种规则方法没有产生具有工程意义的平均 FPS 或帧时间下降；
4. RL 的主线程和 PICO App CPU 开销与其他方法处于同一量级；
5. RL 的 P99 PICO App GPU 时间低于 90 Hz 帧预算；
6. RL 的晚帧指标处于基线方法范围内；
7. RL 没有出现持续 Unity 内存或 Android PSS 增长；
8. RL 没有逐帧 GC 分配；
9. RL 后半段没有出现热积累导致的性能下降；
10. RL 平均推理时间约 0.46 ms，能够支持当前 10 Hz 决策频率；
11. 三种 FOV 方法在正式运行中均实际产生了非零 FOV reduction；
12. 当前 RL 系统可以在该 PICO 4 和当前场景配置下进行 10 分钟实时运行。

---

## 23. 不能由 EXP3 单独提出的结论

本实验不能单独证明：

1. RL 能降低真实用户的晕动症；
2. RL 的舒适度或视觉质量优于所有规则方法；
3. RL 在所有 PICO 型号、系统版本和刷新率下都能达到相同结果；
4. RL 在比 RPGPP 更复杂的场景或更高渲染分辨率下仍有相同余量；
5. 10 分钟稳定性等同于数小时稳定性；
6. 精确丢帧数或精确 compositor 重投影率为 0；
7. 方法顺序对温度完全没有影响；
8. 单次正式运行可以提供总体统计显著性；
9. FOV reduction 更大就代表方法更有效；
10. 后续修改过的任何渲染实现都自动继承本次正式会话的全部性能数值。

---

## 24. 正式实验后的遮罩视觉修复验证

### 24.1 修复背景

正式性能会话使用 APK `1.0.1`。会话结束后发现旧遮罩在头显中更像位于眼前的有限黑色平面，边界没有完全贴合镜片视野。

随后项目升级为：

```text
EXP3_PICO4_FIXED_TRACE_V3
APK 1.0.2
```

V3 将遮罩改为每眼 XR render target 上的全屏 URP 遮罩，使黑色区域延伸到镜片可见边界，并保留中心渐变孔径。

### 24.2 独立视觉检查

V3 使用独立 ADB visual-check 模式循环显示：

```text
20 s No restriction
20 s Light
20 s Medium
20 s Maximum
```

该模式不创建正式实验 session，也不记录正式性能数据。检查结果表明：

- 旧的有限矩形“黑幕”边界已经消失；
- 左右眼遮罩对齐；
- 遮罩边界平滑；
- 轻度、中度和最大遮罩孔径按预期逐步减小。

视觉证据：

- `PulledResults/PaperScreenshots_V3_20260727_183920/EXP3_V3_01_NO_RESTRICTION.png`
- `PulledResults/PaperScreenshots_V3_20260727_183920/EXP3_V3_06_LIGHT.png`
- `PulledResults/PaperScreenshots_V3_20260727_183920/EXP3_V3_07_MEDIUM.png`
- `PulledResults/PaperScreenshots_V3_20260727_183920/EXP3_V3_11_MAXIMUM.png`

### 24.3 与正式性能结论的关系

正式四方法性能数值严格对应 V2 APK `1.0.1`，不能伪装成 V3 的重新测量结果。V3 视觉检查只验证遮罩形状，不产生新的 40 分钟性能数据。

控制器、RL 模型、决策频率、固定场景和数据采集结构没有因视觉修复而改变；V2 和 V3 也都只为每眼增加一次轻量遮罩绘制，但具体遮罩渲染路径发生了改变。因此本文的核心结论应表述为：

> 正式 V2 实现证明 RL 控制和共享 FOV 渲染在 PICO 4 上具有实时性与 10 分钟稳定性；V3 额外证明修复后的遮罩视觉形状正确。视觉修复没有改变 RL 推理、控制器或实验逻辑，因此不改变本实验关于 RL 计算开销与长期稳定性的核心判断；但表中的精确性能数值仍应注明来自 V2 正式会话，而不能写成 V3 的重新测量值。

---

## 25. 局限性与解释注意事项

### 25.1 单次运行

每种方法只有一次 10 分钟正式运行。数万帧不能被当作数万个独立实验重复，因此报告只做描述性、工程性比较。

### 25.2 固定方法顺序

RL 总是最后运行。尽管使用固定冷却，其开始温度仍略高于前三种方法。结果显示 RL 没有后半段降速，但顺序效应不能被完全排除。

### 25.3 不可用指标

PICO OpenXR runtime 没有通过 Unity API 暴露：

- render-thread timing；
- Unity GPU frame timing；
- exact dropped-frame count；
- exact repeated-present count。

报告使用 PICO App GPU 和 `FrmLate` 补充，但不把代理误写为精确计数。

### 25.4 严格超预算比例

约 52% 的帧间隔略高于理论 11.111 ms，主要反映 VSync 周期附近的采样抖动和严格无容差比较。该值不能解释为一半帧都真实丢失，因为 PICO 同时持续报告 90 FPS。

### 25.5 面板分辨率与实际 eye buffer

设备面板标称分辨率为 4320×2160，但应用实际 XR swapchain/eye buffer 由 PICO runtime 和渲染缩放决定。面板分辨率不应直接等同于应用每眼内部渲染分辨率。

---

## 26. 最终数据与复现文件

### 26.1 正式结果目录

```text
PulledResults/
└── Run_20260727_153717/
    └── EXP3_PICO4_FIXED_TRACE_V2_20260727_073732/
```

### 26.2 协议与完整性

```text
protocol.json
COMPLETE.json
fixed_motion_trace.csv
EXP3_comparison.csv
EXP3_judgement.txt
```

### 26.3 Unity 逐帧与汇总

```text
NoFOVRestriction_frames.csv
NoFOVRestriction_summary.json
FernandesFeinerFOV_frames.csv
FernandesFeinerFOV_summary.json
EstimatedSicknessFOV_frames.csv
EstimatedSicknessFOV_summary.json
RLPolicy_frames.csv
RLPolicy_summary.json
```

### 26.4 PICO 系统性能

```text
PICO_system_metrics.csv
NoFOVRestriction_pico_summary.json
FernandesFeinerFOV_pico_summary.json
EstimatedSicknessFOV_pico_summary.json
RLPolicy_pico_summary.json
```

### 26.5 关键实现文件

```text
Assets/Script/EXP3/EXP3Config.cs
Assets/Script/EXP3/EXP3MotionTrace.cs
Assets/Script/EXP3/EXP3Runner.cs
Assets/Script/EXP3/EXP3PerformanceRecorder.cs
Assets/Script/FOVController.cs
Assets/Script/FOVAgent.cs
Assets/Script/CybersicknessEstimator.cs
Assets/Script/VisualMotionCollector.cs
Tools/Run_EXP3_With_Pico_Metrics.ps1
Tools/analysis/exp3_performance.py
Tools/analysis/pico_metrics.py
```

---

## 27. 可直接用于论文的方法概述

EXP3 在 PICO 4 独立式 VR 头显上评估四种 FOV 控制方法的实时性能与 10 分钟运行稳定性。实验固定使用原始 RPGPP 训练场景，不生成额外地形或视觉物体，也不读取头显或控制器运动作为运动命令。程序使用固定随机种子 `20260726` 预先生成一条 600 s 运动轨迹，轨迹以 0.02 s 间隔包含线速度、加减速、转向、观察偏航和俯仰，共 30,001 个样本。四种方法在内存中完整回放同一个轨迹对象，正式轨迹 SHA-256 为 `680bca67bb1ec74f597182bd220c8d807846812028cfe99eacf46731eb65194f`。

四种方法依次为 NoFOVRestriction、FernandesFeinerFOV、EstimatedSicknessFOV 和 RLPolicy。每种方法在正式测量前执行 60 s 相同轨迹预热，随后从轨迹起点正式采集 600 s；相邻方法之间进行 300 s 低负载冷却。因此正式测量总时长为 40 min，包含预热和冷却的完整流程约为 59 min。目标刷新率设置为 90 Hz，对应理论帧预算 11.111 ms。RLPolicy 以 10 Hz 频率执行 ML-Agents 模型推理。

Unity 逐帧记录 FPS、帧间隔、主线程、可用的 XR timing、Unity 内存、Android PSS、GC allocation、FOV reduction 和 RL 推理时间。PC 端同时通过 ADB 保存 PICO `PxrMetric`，获得 App CPU、App GPU、ATW GPU、`FrmLate`、FPS、SpaceWarp、GPU 利用率和温度。每次方法运行作为一个工程观测单元；帧数据仅用于计算该次运行的持续时间汇总与趋势，不把每帧视为独立重复。

---

## 28. 可直接用于论文的结果概述

四种方法均完整运行 600 s，并共享相同轨迹哈希。NoFOV、Fernandes、Estimated 和 RL 的 Unity 平均 FPS 分别为 89.9983、89.9983、89.9981 和 89.9965；PICO 系统平均 FPS 均约为 90。RL 的平均、P95 和 P99 帧时间分别为 11.1115、11.9416 和 12.3455 ms；PICO App GPU 的平均和 P99 分别为 7.1308 和 9.6915 ms。RL 主线程平均耗时为 4.0357 ms，与三种对照方法的 3.9204–4.0187 ms 接近。

RL 共执行 6,001 次推理，平均、P95 和 P99 推理耗时分别为 0.4631、0.5920 和 0.6789 ms。RL 的 PICO `FrmLate` 为 15，处于其他方法 8–17 的范围内；FPS 缺口合成代理为 0.001864%，SpaceWarp 开启比例为 0。RL 的 Unity allocated memory 趋势为 +0.00498 MB/min，Android PSS 趋势为 -0.01858 MB/min，每帧 GC allocation 为 0。RL 后 5 分钟平均帧时间没有增加，PICO App GPU 时间由前半段 7.5318 ms 降至后半段 6.7297 ms。

这些结果表明，在 PICO 4、90 Hz、固定 RPGPP 场景和当前 RL 模型配置下，RL 推理与 FOV 控制没有相较规则方法引入明显的实时性能或长期稳定性负担。该结论限于本次 10 分钟固定轨迹部署实验，不代表用户舒适度或晕动症缓解效果。

---

## 29. 最终总结

EXP3 按预定结构完成了目标 PICO 4 上的固定输入性能实验：一个 RPGPP 训练场景、一条固定 10 分钟随机运动轨迹、四种方法、每种方法 10 分钟正式采集，共 40 分钟有效测量。包含统一预热和固定 5 分钟冷却的完整流程约 59 分钟。

四种方法的正式数据均完整，轨迹哈希一致，未出现暂停、失焦、息屏或中途终止。RLPolicy 在 10 分钟内维持约 90 FPS，CPU/GPU 开销与规则方法接近，晚帧处于基线范围，没有持续内存增长，没有逐帧 GC 分配，后半段没有性能下降。RL 单次推理平均约 0.46 ms，P99 约 0.68 ms。

因此，EXP3 支持以下最终结论：

```text
在当前 PICO 4、RPGPP 场景、90 Hz 和当前模型配置下，
RL FOV 控制系统能够持续实时运行 10 分钟，
且相较规则方法没有表现出明显的性能或长期稳定性劣化。
```
