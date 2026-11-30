---
title: Experience-Grounded Surgical Intelligence
type: idea
status: exploring
modified: 2026-11-30
tags:
  - surgical-ai
  - agent
  - human-robot-collaboration
  - surgical-education
  - gastrectomy
aliases:
  - CRF Surgical Supervisor Research Roadmap
  - Multimodal Surgical Assistance to Adaptive Surgical Education
related:
  - "[[30 - Papers/Multimodal Surgical Agentic System/SurgVidLM|SurgVidLM]]"
  - "[[30 - Papers/Multimodal Surgical Agentic System/Surgical video workflow analysis via visual-language learning|Surgical Video Workflow Analysis]]"
  - "[[30 - Papers/Multimodal Surgical Agentic System/SurgAgents|SurgAgents]]"
  - "[[30 - Papers/Multimodal Surgical Agentic System/CSAP-Assist|CSAP-Assist]]"
  - "[[30 - Papers/Multimodal Surgical Agentic System/MedVLA|MedVLA]]"
  - "[[30 - Papers/Multimodal Surgical Agentic System/SurgVLA-Bench|SurgVLA-Bench]]"
---

# Experience-Grounded Surgical Intelligence

Research strategy note · Updated November 30, 2026

**Project:** CRF — Agentic Surgical System for Laparoscopic Gastrectomy  
**Repository:** [YuxuanZhang271/CRF](https://github.com/YuxuanZhang271/CRF)  
**Research Focus:** Surgical VLM · Agentic AI · Human–Robot Collaboration · Surgical Workflow Reasoning · Experience-Based Learning · Surgical Education

## Executive Summary

本笔记将 CRF Surgical Agentic System 的构想整理为一条可分阶段验证的研究路线：先建立统一的多模态手术状态与流程约束，再实现受监督的手术协作，最后探索经专家验证的手术经验如何支持教学。

本次整理将本地论文集作为设计参照，而不是把论文中的结果当作 CRF 已实现或已验证的能力。论文分别覆盖视频理解、手术动作语义、意图预测、多器械规划、受约束机器人执行和 VLA 评估；它们共同支持模块化、显式状态与分层验证的设计取向，但没有一篇单独覆盖本笔记设想的完整系统。

研究方向可概括为三个递进概念：

**Concept 1 — Surgical Task Planning**

基于手术图像、阶段识别与 guideline，预测下一步手术任务并指导两个机器人。

**Concept 2 — Multimodal Surgical Cognitive Supervisor**

统一管理机器人任务、医生语音意图理解，以及通过 TTS 提供主动手术指导。

**Concept 3 — Experience-Grounded Surgical Intelligence**

从真实手术中积累经过专家验证的经验，进一步支持个性化仿真训练、技能评估与临床教学。

### 核心研究假设

> A surgical agent should not only understand and assist ongoing procedures, but also accumulate validated surgical experience and transfer procedural knowledge to novice surgeons through personalized training.

**总体建议：采用分阶段研发、分等级自主性验证、分论文发表的策略。**

第一阶段建立 Multimodal Surgical Supervisor，第二阶段实现 Human–Robot Collaborative Assistance，第三阶段构建 Experience-driven Surgical Mentor，最终探索 Simulation-to-Clinical Knowledge Transfer。

## Literature Map: Papers in the Local Collection

六篇 PDF 均保留为原始来源，并各有一篇按本库 paper-note 结构整理的 Markdown 阅读笔记。下表链接到摘要笔记；每篇笔记再链接回原始 PDF。摘要是综合整理，不是全文转换或系统性文献综述；正式写作前应核对原文方法、实验与局限。

| Paper | Paper-grounded contribution | How it informs this project | Boundary to keep in mind |
|---|---|---|---|
| [[30 - Papers/Multimodal Surgical Agentic System/SurgVidLM\|SurgVidLM]] | 全局到局部的多粒度手术视频理解；利用时间线索做高频局部分析，并融合不同频率的视觉信息。 | 支持把视频上下文拆成全局阶段与局部事件，为 Unified Surgical State 提供候选表征。 | 视频理解结果本身不等于实时任务完成验证或闭环机器人控制。 |
| [[30 - Papers/Multimodal Surgical Agentic System/Surgical video workflow analysis via visual-language learning\|Surgical Video Workflow Analysis]] | 通过 `<instrument, verb, target>` triplet 及 intra-/inter-triplet 关系建模细粒度手术动作语义。 | 可借鉴为状态中的动作/交互层，而不仅存储阶段标签和器械类别。 | 动作识别不自动提供 guideline 约束、意图确认或执行授权。 |
| [[30 - Papers/Multimodal Surgical Agentic System/SurgAgents\|SurgAgents]] | 将阶段、器械、历史摘要、预测和低置信度检索拆为可检查的专门模块，用于手术意图预测。 | 支持显式时间摘要、可追溯中间结果及按不确定性触发检索。 | 论文研究的是白内障手术阶段/意图预测，不是多机器人任务协调。 |
| [[30 - Papers/Multimodal Surgical Agentic System/CSAP-Assist\|CSAP-Assist]] | 将协作手术动作规划建模为多器械协调问题，结合近期历史记忆与 central/local agent 迭代规划。 | 与异构机器人任务依赖、并行约束和上层任务编排最相关。 | 其任务和实验场景不能直接证明在 CRF 胃切除术平台上的效果。 |
| [[30 - Papers/Multimodal Surgical Agentic System/MedVLA\|MedVLA]] | 分层 VLA：高层多模态推理提出结构化函数调用，经状态规则门控后交给低层执行，并反馈更新状态。 | 支持“模型提议、确定性检查、已验证技能执行、反馈更新”的安全边界。 | 论文验证的是特定精密电极植入任务；规则门控和成功率不可直接外推到胃切除术。 |
| [[30 - Papers/Multimodal Surgical Agentic System/SurgVLA-Bench\|SurgVLA-Bench]] | 在 SurRoL 仿真中建立从原子动作到复合流程的任务层级及多维 VLA 评估。 | 可参考任务分层、语义与动作指标并行、逐级验证的 benchmark 设计。 | 仿真 benchmark 不是临床有效性或真实平台安全性的证据。 |

### Synthesis for CRF

- **State representation:** combine video-level context with fine-grained action evidence; preserve confidence, time, and provenance.
- **Reasoning and memory:** use modular temporal summaries and selective retrieval rather than sending unstructured full histories to one model.
- **Execution boundary:** let the supervisor propose typed skill calls; deterministic preconditions and safety checks decide whether a call may execute.
- **Evaluation:** progress from offline understanding to simulated planning and supervised phantom execution; do not infer clinical benefit from model or simulation scores alone.
- **Project gap (within this six-paper collection only):** none of these papers, by itself, evaluates a shared gastrectomy state that jointly grounds guideline reasoning, surgeon speech, heterogeneous robot skills, proactive guidance, and expert-validated educational memory. Treat this as a scoped research hypothesis—not a field-wide novelty claim.

# 1. Current System: CRF Baseline

## 1.1 现有系统组成

CRF 当前公开仓库提供的是 **Flexible Endoscope Robot + SCOPE camera/voice subsystem**，而不是已完成的双机器人 Surgical Agent。以下状态依据 2026-11-30 检查的公开 `main` 分支（commit [`6b5d63e`](https://github.com/YuxuanZhang271/CRF/tree/6b5d63e731fb03d8b9ce7706c42497fda5387105)）、README、development guide 和相关源文件；本地权重/硬件是否可用仍取决于部署环境。

| Component | Current repository status | Role in the proposed system |
|---|---|---|
| Flexible Endoscope Robot | 已实现 UR5 与 tendon-driven flexible endoscope 的控制、设备状态与若干操作任务。 | 作为第一条已存在的机器人技能链路。 |
| Camera and perception | Camera pipeline 默认从 Test mode 启动；Test 使用 bundled detector。Full mode 支持配对的 Gastro28 segmentation checkpoint；模型权重不随仓库发布。 | 提供相机帧、检测/分割结果及带时间戳的观测。 |
| Surgical phase recognition | Full mode 下独立 stage worker 使用配对 temporal checkpoint，以约 1 Hz 采样并输出阶段预测；不是任务完成判定。 | 提供 workflow context，须与动作证据和完成条件结合。 |
| ASR / command service | 持续语音识别，将已解析的 command slots 映射到现有 task IDs；支持任务触发开关和停止处理。 | 可作为现有语音入口；context-grounded clinical intent reasoning 仍是研究计划。 |
| Task coordinator and recorder | `src/tasks.py` 管理现有 Task 0–16、设备就绪检查、停止确认和执行反馈；record/replay 保存多模态状态与事件。 | 复用已验证技能和日志作为 supervisor 的接口/离线评估数据；不等于 workflow planner 或 Experience Bank。 |
| ScrubNurseAPI | **尚未集成**（按用户确认；当前公开仓库也未展示 Scrub Nurse 控制接口）。 | **Planned:** Phase III API adapter, capability/state contract, acknowledgements, cancellation/fault handling, and mock/phantom tests. |
| Unified supervisor, guideline graph, proactive guidance, educational memory | 尚未形成当前仓库功能。`stage_tips` 配置存在，但开发文档说明当前 Doctor tips UI 已移除。 | 分阶段研究目标，不应写成现有 CRF 能力。 |

### Repository source map

- [`src/app.py`](https://github.com/YuxuanZhang271/CRF/blob/main/src/app.py)：web/API integration and subsystem lifecycle.
- [`src/scope/camera.py`](https://github.com/YuxuanZhang271/CRF/blob/main/src/scope/camera.py)、[`yolo.py`](https://github.com/YuxuanZhang271/CRF/blob/main/src/scope/yolo.py)、[`temporal.py`](https://github.com/YuxuanZhang271/CRF/blob/main/src/scope/temporal.py)、`surgical.py`：camera, detector, Gastro28 segmentation, and phase recognition.
- [`src/tasks.py`](https://github.com/YuxuanZhang271/CRF/blob/main/src/tasks.py)：current task state, coordinator, and executor.
- [`src/llm/service.py`](https://github.com/YuxuanZhang271/CRF/blob/main/src/llm/service.py)：speech service and dispatch to existing tasks.
- [`src/status.py`](https://github.com/YuxuanZhang271/CRF/blob/main/src/status.py)、`src/recording_web.py`：status and record/replay.
- [README](https://github.com/YuxuanZhang271/CRF#readme) · [Development guide](https://github.com/YuxuanZhang271/CRF/blob/main/docs/DEVELOPMENT.md).

现有 task IDs 0–16 覆盖停止、镜头/手臂操作、tracking、清洁与喷气等控制任务；它们不是完整的胃切除术临床 workflow actions。

## 1.2 当前系统的核心不足

现有模块虽然具备独立功能，但尚未形成统一的高层认知与决策闭环。

主要缺口包括：

1. **缺少 Unified Surgical State：** 各模块输出尚未统一成可供推理的动态手术状态。
    
2. **缺少 Guideline-grounded Reasoning：** 现有阶段识别不能直接推导下一步应完成的任务。
    
3. **缺少跨模块协调：** 机器人任务、医生指令与手术流程之间需要统一调度。
    
4. **缺少主动指导：** 当前语音系统主要响应医生输入，尚未形成由手术状态触发的 TTS Guidance。
    
5. **缺少 Experience Memory：** 手术记录尚未转化为可检索、可验证、可用于教学的经验知识。
    

# 2. Research Vision and Overall Architecture

## 2.1 研究目标

构建一个统一的 **Central Surgical Cognitive Agent**，能够同时承担五类任务：

|Capability|Research Question|
|---|---|
|Situation Awareness|What is happening in the surgery?|
|Workflow Reasoning|What should happen next?|
|Intent Grounding|What does the surgeon mean?|
|Task Orchestration|Who should do what?|
|Experience Learning|What can be learned and transferred?|

其中前四项构成实时 Surgical Assistance，第五项构成长期 Surgical Education。

## 2.2 系统架构

```mermaid
flowchart LR
    V[Endoscopic video and perception] --> S[Unified Surgical State]
    P[Phase and temporal recognition] --> S
    U[ASR and surgeon intent] --> S
    R[Robot telemetry] --> S
    S --> C[Surgical Cognitive Supervisor]
    G[Guideline and workflow graph] --> C
    M[Expert-validated experience memory] --> C
    C --> Q[Deterministic precondition and safety checks]
    Q --> G{Autonomy policy and surgeon confirmation}
    G -->|approved| X[Validated robot skill APIs]
    G -->|rejected or uncertain| W[Hold, clarify, or request override]
    X --> S
    C --> GM[Guidance Manager and UI or TTS]
    S --> D[Recording and replay]
    D -->|expert review| M
```

| Layer | Main elements | Responsibility |
|---|---|---|
| Multimodal perception | Endoscopic video, segmentation, temporal recognition, ASR, robot telemetry | Produce timestamped observations with confidence and provenance. |
| Unified Surgical State | Anatomy, instruments/actions, phase, robot status, surgeon intent, history | Provide a shared, current context for reasoning and evaluation. |
| Cognitive supervisor | VLM/LLM, guideline engine, memory retrieval, hierarchical planner | Interpret state, propose next tasks, ground intent, and allocate work. |
| Collaboration and safety | Surgeon confirmation, deterministic validator, tested robot skills, guidance manager | Keep model proposals separate from authorization and execution. |
| Experience and education | Recording/replay, reviewed experience bank, assessment, adaptive training | Turn selected, reviewed cases into traceable learning resources. |

关键设计原则：模型负责提出可检查的建议；独立的确定性约束与医生确认负责限制执行。经验也不应由未经审核的单次模型输出自动写入经验库。

# 3. Development Roadmap: Phased Implementation

建议采用五个研发阶段，每个阶段有明确交付物和进入下一阶段的条件。

## Research & Development Roadmap

1. **Phase I — Surgical State & Guideline Foundation**
    
    Priority P0
    
    目标：整合已有模块，建立可推理的动态手术状态。
    
    交付：Unified State API、Workflow Graph、离线回放与决策数据集。
    
2. **Phase II — Multimodal Cognitive Supervisor**
    
    Priority P0
    
    目标：实现 VLM/LLM 手术理解、下一步任务预测、语音意图增强和医生提示。
    
    交付：Guideline-grounded Agent MVP、离线评估和消融实验。
    
3. **Phase III — Human–Robot Closed-loop Collaboration**
    
    Priority P1
    
    目标：将尚未集成的 ScrubNurseAPI 作为计划中的第二条技能链路，接入现有 endoscope robot coordinator，并验证受监督协作。
    
    交付：API/skill contract、适配器、设备状态与 acknowledgment/cancel/error handling、mock tests，以及 phantom 闭环评估。若 API 或硬件未就绪，先以 mock interface 验证调度逻辑。

    跟踪入口：[[40 - TODOs/12 - ABML]]（现有 TODO 中记录了 ScrubNurseRobo wireless communication，API contract 仍需单独定义）。
    
4. **Phase IV — Experience-driven Surgical Mentor**
    
    Priority P1
    
    目标：提取专家经验，支持实习医生技能评估和个性化反馈。
    
    交付：Experience Bank、Training Benchmark、教育试点。
    
5. **Phase V — Simulation-to-Clinical Knowledge Transfer**
    
    Priority P2
    
    目标：研究仿真训练中的决策能力能否迁移到真实临床训练。
    
    交付：纵向训练研究、迁移效度评估及教育成果。
    

优先级表示建议的研发顺序，而非各阶段研究价值的高低。

## Phase I — Surgical State and Guideline Foundation

### 3.1 Unified Surgical State

建立统一状态表示：

\[ S_t=\{A_t,I_t,P_t,R_t,U_t,H_t\} \]

|Variable|Meaning|Source|
|---|---|---|
|\(A_t\)|Anatomy state|Segmentation / VLM|
|\(I_t\)|Instrument state|Vision / Robot feedback|
|\(P_t\)|Surgical phase|Temporal model|
|\(R_t\)|Robot state|Controllers|
|\(U_t\)|Surgeon intent|ASR + LLM|
|\(H_t\)|Temporal history|Memory / Recordings|

实现要求：

- 各个模块使用统一时间戳。
    
- 记录 prediction confidence 和数据新鲜度。
    
- 区分直接观测、模型推断和 guideline 先验。
    
- 对过期、缺失或相互矛盾的信息进行标记。
    
- 保留最近的高分辨率事件和较长期的摘要记忆。
    

### 3.2 Surgical Workflow Graph

将 guideline 转换为结构化流程，而不只是作为长文本输入 VLM。

建议每个节点包含：

```
{
  "stage_id": "stage_03",
  "objectives": [],
  "preconditions": [],
  "expected_observations": [],
  "candidate_tasks": [],
  "completion_conditions": [],
  "safety_constraints": [],
  "requires_confirmation": true
}
```

流程图需要支持分支、重复、异常恢复及医生手动覆盖。

**重要原则：Surgical Phase Recognition 不等于 Task Completion Verification。**

当前模型预测处于某个阶段，并不能证明该阶段要求的临床任务已全部完成。

### 3.3 Phase I 验收条件

|Deliverable|Acceptance Criteria|
|---|---|
|State Manager|可以稳定合并视觉、阶段、语音和机器人状态|
|Guideline Engine|能够查询当前节点及其前置条件|
|Replay Pipeline|可以重建任意记录时间点的 Agent 输入|
|Evaluation Dataset|具备专家标注的关键决策点|

## Phase II — Multimodal Surgical Cognitive Supervisor

这一阶段是第一篇系统论文的主要算法和实验基础。

### 3.4 Guideline-conditioned Next-task Prediction

给定当前状态、历史和 guideline：

\[ \hat A_{t+1}=f_{\theta}(S_t,G,H_t) \]

其中 \(G\) 为手术流程知识，\(\hat A_{t+1}\) 为下一步候选任务。

Agent 需要回答：

- 当前手术进展是什么？
    
- 下一步可能需要什么任务？
    
- 判断依据来自哪些可观察证据？
    
- 当前是否满足任务前置条件？
    
- 是否需要医生确认？
    

建议输出结构化 JSON，而非自由文本机器人指令。

### 3.5 Context-aware ASR + LLM

传统系统：

`Speech → ASR → LLM → Command`

升级为：

`Speech + Surgical State + Guideline + Robot State → Context-grounded Intent`

主要研究模糊语音指令的消歧。

例如：

> Move a little closer.

Agent 可以结合此前的镜头操作、当前目标、机器人状态生成候选解释；若仍存在重要歧义，则通过 TTS 请求澄清。

上下文也可以辅助专业术语识别，例如 LGA、RGA、CHA 等，但必须保留原始转录，避免语境先验覆盖医生实际表达。

### 3.6 Proactive Surgical Guidance

Agent 根据当前手术状态生成面向医生的提示。

|Guidance Level|Purpose|Output|
|---|---|---|
|Informational|当前阶段、观察结果|UI / 可选 TTS|
|Procedural|Guideline 步骤与检查条件|UI + TTS|
|Safety-related|不确定性、异常或任务冲突|优先提示并请求确认|

需要引入 **Guidance Manager**，控制提示优先级、去重、时机和频率。

一个重要研究问题是：

> When should a surgical agent remain silent?

提示质量不仅取决于内容是否正确，也取决于是否增加医生的认知负担。

### 3.7 Phase II 核心评估

|Task|Primary Metrics|
|---|---|
|Next-task Prediction|Macro-F1、Top-k Accuracy|
|Intent Understanding|Intent Accuracy、Ambiguity Resolution|
|Guideline Reasoning|Constraint Satisfaction、Evidence Grounding|
|Proactive Guidance|Tip Relevance、Acceptance、Interruption Rate|
|Robustness|Performance under missing/noisy observations|

建议从 200–500 个专家标注的关键决策点启动 pilot，之后根据任务复杂度和统计功效要求扩充。

## Phase III — Heterogeneous Multi-Robot Collaboration

### 3.8 Hierarchical Task Orchestration

上层 Agent 不直接输出连续关节控制，而是调用已有、经过验证的机器人技能。

|Actor|High-level Skills|
|---|---|
|Flexible Endoscope Robot|Position camera、Track target、Adjust view、Withdraw|
|Scrub Nurse Robot (planned; ScrubNurseAPI not integrated)|Prepare instrument、Handoff、Take back、Wait|
|Surgeon|Confirm、Override、Request、Reject|
|Central Supervisor|Allocate、Schedule、Monitor、Replan|

任务关系可以表示为：

\[ A_i \rightarrow A_j \]

表示任务依赖；或：

\[ A_i \parallel A_j \]

表示满足约束时允许并行执行。

例如，镜头维持目标视野与器械准备可能并行，但器械交接必须考虑机器人是否空闲、医生是否准备接收以及相关确认条件。

### 3.9 Closed-loop Execution

```mermaid
flowchart LR
    O[Current surgical state] --> A[Supervisor proposes a typed task]
    A --> V[Precondition and safety validator]
    V -->|valid and confirmed| E[Execute tested robot skill]
    V -->|invalid or uncertain| H[Hold, explain, or request clarification]
    E --> F[Read execution feedback]
    F --> O
```

所有关键动作需要独立于 VLM 的确定性安全约束。VLM 负责提出计划，不应成为唯一的安全判定机制。

### 3.10 Autonomy Levels

|Level|Mode|Scope|
|---|---|---|
|L0|Passive Observation|仅记录和分析|
|L1|Decision Support|提供建议，不执行|
|L2|Supervised Execution|医生批准后执行|
|L3|Conditional Autonomy|限定非关键任务自主执行|
|L4|Advanced Autonomy|长期研究，不作为当前目标|

**第一篇系统论文建议以 L2 为主要目标。**

优先在仿真、phantom 或 ex-vivo 场景验证，不直接将实验性 Agent 用于未经验证的临床自主操作。

# 4. Experience-driven Surgical Education

这是项目的第二条重要研究主线。

## 4.1 核心研究构想

从真实专家手术中提取经过验证的经验，再将其用于实习医生训练。

可以定义 Experience Unit：

\[ E_i=(S_i,A_i,S_{i+1},O_i,F_i) \]

其中：

- \(S_i\)：操作前状态。
    
- \(A_i\)：专家执行的操作。
    
- \(S_{i+1}\)：操作后状态。
    
- \(O_i\)：多模态观测。
    
- \(F_i\)：操作结果及专家评价。
    

这类数据不仅描述动作，也描述动作发生时的上下文。

但需要明确：

**Expert Demonstration 不等于 Ground-truth Optimal Action。**

专家操作仍然需要结合临床 guideline、结果证据和多位专家评价，才能形成可靠的教学参考。

## 4.2 Surgical Experience Bank

建议建立三层经验知识。

|Level|Content|Application|
|---|---|---|
|Episodic Memory|单次手术中的事件、操作和结果|Case retrieval|
|Procedural Knowledge|经验证的流程、前置条件和操作模式|Workflow guidance|
|Educational Knowledge|常见错误、教学提示、能力评价标准|Personalized training|

经验库应该支持证据追溯、版本管理和专家审核。

初期建议采用 Retrieval-based Experience Learning，而不是实时更新模型权重。

## 4.3 Surgical Decision Quality

传统 Surgical Skill Assessment 经常关注运动质量，例如操作时间、路径长度和运动平滑度。

你们可以进一步关注高层决策能力：

|Assessment Dimension|Example|
|---|---|
|Situation Understanding|是否正确理解当前手术场景|
|Anatomical Awareness|是否识别关键结构和不确定性|
|Workflow Reasoning|是否选择符合流程的下一步|
|Decision Timing|是否在合适的时机采取行动|
|Error Recognition|是否识别错误或遗漏|
|Guideline Adherence|是否满足必要的检查条件|

核心研究问题：

> Can surgical decision quality be assessed independently of low-level motor performance?

这可能成为第二篇教育方向文章的重要方法学贡献。

## 4.4 Adaptive Surgical Tutoring

根据实习医生的训练历史建立 Skill Profile：

\[ K_u=\{k_1,k_2,\ldots,k_n\} \]

其中每个 \(k_i\) 表示一个可评估的技能维度。

Agent 根据表现：

- 识别薄弱技能；
    
- 解释错误原因；
    
- 推荐相应训练任务；
    
- 调整练习难度；
    
- 跟踪长期学习进展。
    

这一阶段可以先使用真实手术视频构建互动决策训练，再逐步扩展到高保真仿真和机器人训练平台。

# 5. Simulation-to-Clinical Knowledge Transfer

## 5.1 长期科学问题

> Does improvement in simulation-based surgical decision making transfer to real clinical competence?

这是一个比简单训练评分更有研究价值的问题。

研究应区分三个层次：

**Level A — Video-based Decision Training**

利用专家手术视频评估解剖理解、流程判断和下一步决策。

**Level B — Simulation / Phantom Training**

在可控场景中评估决策与实际操作的结合。

**Level C — Supervised Clinical Training**

在临床教育监管下研究能力迁移和真实工作流表现。

### 建议的教育试点

|Group|Training Condition|
|---|---|
|A|Guideline + Surgical Video|
|B|Guideline + Rule-based Feedback|
|C|Guideline + Experience-grounded Agent|

评价包括训练前后表现、未见案例的泛化能力、延迟测试中的知识保持，以及医生对反馈质量的评价。

临床迁移需要独立的专家评估和纵向研究，不能仅凭仿真成绩提高就宣称临床能力得到提升。

# 6. Experimental Validation Matrix

建议将实验划分为四个等级，逐步增加系统复杂度和验证强度。

|Tier|Experimental Setting|Research Goal|Priority|
|---|---|---|---|
|T1|Offline video replay|验证理解与预测|P0|
|T2|Interactive simulated workflow|验证规划和状态更新|P0|
|T3|Real robot + phantom|验证闭环协作|P1|
|T4|Surgeon / trainee study|验证实际使用价值|P1–P2|

## 6.1 Core Experiments

|ID|Experiment|Primary Comparison|
|---|---|---|
|E1|Next-task Prediction|Rule vs. LLM vs. VLM vs. Proposed Agent|
|E2|Multimodal Fusion Ablation|Visual / Temporal / Guideline / Robot / Voice|
|E3|Context-aware Intent Understanding|ASR+LLM vs. Context-grounded ASR+LLM|
|E4|Proactive Guidance|No tips vs. Fixed tips vs. Agent tips|
|E5|Multi-robot Task Allocation|Manual / Rule-based vs. Agent|
|E6|Closed-loop Execution|Open-loop vs. Feedback-driven|
|E7|Experience-grounded Assessment|Conventional scoring vs. Experience-aware scoring|
|E8|Personalized Training|Standard training vs. Adaptive tutoring|
|E9|Sim-to-Clinical Transfer|Simulation performance vs. independent clinical assessment|

### 6.2 必要的 Ablation Study

|Configuration|Visual|Temporal|Guideline|Robot State|Voice|
|---|---|---|---|---|---|
|A|✓|||||
|B|✓|✓||||
|C|✓|✓|✓|||
|D|✓|✓|✓|✓||
|E — Full|✓|✓|✓|✓|✓|

应重点验证每一种模态是否提供独立的性能增益，而不是仅仅增加输入信息量。

同时需要加入输入噪声、信息缺失、ASR 错误、阶段预测错误和机器人忙碌状态等压力测试。

# 7. Research Novelty and Positioning

## 7.1 Positioning Against the Local Paper Set

The six local papers establish useful precedents for individual parts of the pipeline: fine-grained perception, temporal intent prediction, multi-instrument planning, constrained execution, and simulation evaluation. The proposed distinction should therefore be framed around **integration and validation in the CRF gastrectomy setting**, not around a broad claim that surgical agents, multimodal reasoning, or robot planning are new.

The central hypothesis to test is whether a **shared, time-aligned Surgical State**, grounded in evidence and workflow constraints, improves task prediction and coordination across surgeon intent, guidance, and heterogeneous robot skills. The paper map above links each claim to the local PDF and records the transfer limits.

### 7.2 创新性分级

**Level 1 — Engineering Integration**

VLM + Guideline + Robot API。

可快速实现，但独立方法创新有限。适合作为 MVP，不建议作为主要论文贡献。

**Level 2 — State-grounded Surgical Reasoning**

统一多模态状态、时序记忆和 guideline 约束。

有明确的研究问题，可通过离线 benchmark 和消融实验验证。

**Level 3 — Closed-loop Human–Robot Orchestration**

同一 Agent 同时协调机器人、语音意图和医生提示。

最适合当前系统论文，尤其需要真实平台和用户实验支持。

**Level 4 — Experience-grounded Knowledge Transfer**

从专家经验中学习，并用于个性化教学和能力迁移。

长期潜力最高，但需要可靠的经验质量控制和教育效果验证。

候选系统贡献不是声称首次使用 Surgical Agent，而是检验 **一个共享的动态 Surgical State 是否能改善任务规划、语音意图理解、机器人协作和医生指导**。这必须通过预先定义的对照、消融和闭环实验来证明。

# 8. Publication Strategy

建议形成相互关联但独立可验证的研究成果。

## Paper I — Multimodal Surgical Agentic System

**Proposed Title**

_From Surgical Scene Understanding to Human–Robot Collaboration: A Multimodal Agentic Framework for Laparoscopic Gastrectomy_

核心贡献：

1. Unified Multimodal Surgical State。
    
2. Guideline-grounded Hierarchical Reasoning。
    
3. Context-aware Surgeon Interaction。
    
4. Heterogeneous Multi-robot Task Orchestration。
    
5. Real-world Supervised Closed-loop Validation。
    

**建议实验：** E1–E6。

这是当前最优先的发表目标。

## Paper II — Experience-driven Surgical Mentor

**Proposed Title**

_Learning from Experts: An Experience-Grounded Surgical Agent for Personalized Skill Assessment and Training_

核心贡献：

1. Expert-validated Surgical Experience Bank。
    
2. Surgical Decision Quality Assessment。
    
3. Personalized Feedback Generation。
    
4. Adaptive Training Curriculum。
    

**建议实验：** E7–E8，结合外科医生专家评价。

## Paper III — Simulation-to-Clinical Transfer

**Proposed Title**

_Bridging Simulation and Clinical Practice through Experience-Grounded Surgical Intelligence_

核心贡献：

1. 跨仿真与真实场景的统一技能表示。
    
2. 决策能力迁移评估。
    
3. 个性化训练对临床能力的预测效度。
    
4. 纵向教育效果验证。
    

**建议实验：** E8–E9，并进行独立临床教育研究。

# 9. Implementation Priorities and Milestones

以下是建议的研发时间规划，属于目标估算，实际取决于数据标注、Scrub Nurse API、硬件可用性和外科专家参与程度。

|Period|Priority|Milestone|Expected Output|
|---|---|---|---|
|Week 1–2|P0|Unified State + Workflow Graph|可运行的状态与知识接口|
|Week 3–4|P0|Agent MVP|下一步任务预测、结构化决策|
|Week 5–6|P0|Offline Evaluation|E1–E3 初步结果|
|Week 7–8|P1|TTS + Dual-robot Skills|受监督任务调度|
|Week 9–12|P1|Phantom Closed-loop Study|E4–E6、系统消融|
|Month 4–6|P1|Experience Bank + Training Pilot|教育原型与初步用户研究|
|Month 6+|P2|Adaptive Training / Transfer|纵向研究基础|

## 9.1 推荐的最小可发表系统范围

为了避免项目范围过大，第一篇论文建议聚焦：

- 一个完整的胃切除术 guideline。
    
- 若干具有代表性的 workflow nodes。
    
- 两个异构机器人及其经过验证的技能接口。
    
- 一个 Central Surgical Supervisor。
    
- Context-aware ASR+LLM。
    
- Proactive TTS Guidance。
    
- 离线 benchmark + phantom 实验 + 医生评价。
    

不要求初版具备完整的自主手术能力，也不要求立即实现模型权重的持续学习。

# 10. Risks, Constraints and Open Questions

|Risk|Impact|Proposed Mitigation|
|---|---|---|
|VLM hallucination|错误的手术状态或任务建议|Evidence grounding、结构化输出、专家确认|
|Segmentation errors|错误的解剖理解|Confidence、temporal memory、abstention|
|ASR ambiguity|错误理解医生指令|Context-aware reranking、确认机制|
|Workflow variability|固定流程无法覆盖真实情况|Conditional workflow graph|
|ScrubNurseAPI not integrated|Phase III dual-robot demonstration depends on an API and device that are not yet connected|Define the contract first; use a mock adapter for scheduler tests; require hardware acknowledgements before claiming integration|
|Robot task conflicts|执行冲突或不安全动作|独立 Safety Validator|
|Excessive TTS|增加医生认知负担|Guidance priority、silence policy|
|Experience bias|将个别专家习惯误认为标准|多专家审核、结果验证|
|Domain shift|仿真表现无法迁移到临床|跨场景测试、纵向验证|
|Data governance|手术视频及语音涉及隐私|去标识化、授权、访问控制|

### 尚待讨论的关键决策

**D1 — Agent 的模型架构**

选择单一多模态模型，还是 VLM + LLM + 确定性 Workflow Engine 的分层架构？

当前建议后者。

**D2 — Surgical Experience 的存储形式**

选择纯文本 RAG、结构化 Knowledge Graph，还是两者结合？

当前建议以结构化事件和可检索经验片段为基础，逐步建立图结构。

**D3 — Agent 的更新频率**

阶段识别可以低频运行，但机器人控制、语音交互和安全事件需要不同的时间尺度。

建议采用事件驱动的 Agent 调度，而不是每帧调用大模型。

**D4 — 教学经验的可信度**

如何区分专家习惯、正确操作和真正值得推广的最佳实践？

建议建立独立的专家审核与经验分级机制。

**D5 — 第一篇文章的主实验**

应优先证明整个系统的协作能力，而不是同时追求所有子模块的最高 benchmark 性能。

**D6 — ScrubNurseAPI Integration Contract**

明确 skill schema、readiness/state feedback、acknowledgement、cancellation、timeouts 和 fault semantics；目前将其作为 Phase III 计划，不作为 CRF 现有能力。

# 11. Final Research Recommendations

## Recommended Research Decisions

**Immediate — Build the Surgical Supervisor MVP**

复用 CRF 的视觉、时序、语音和任务控制模块，优先完成 Unified State、Guideline Graph 和结构化 Next-task Prediction。

**Short-term — Demonstrate Human–Robot Collaboration**

先通过 mock ScrubNurseAPI 验证调度与故障处理；待真实 API 和设备完成集成后，再评估 Agent 对两个机器人任务、医生语音意图解析及提示的协调效果。

**Medium-term — Establish Surgical Experience Memory**

将手术记录转化为经过专家验证、可追溯、可用于推理和教学的经验知识。

**Long-term — Validate Surgical Knowledge Transfer**

研究 Agent 能否改善实习医生的决策能力，并通过独立教育研究验证仿真到临床的迁移价值。

## Concluding Insight

整个项目最重要的思想演变是：

**Surgical Perception → Surgical Reasoning → Human–Robot Collaboration → Experience Accumulation → Surgical Education**

这五个环节不应被看作彼此孤立的功能，而应当共享统一的 Surgical State、Guideline Knowledge 和 Experience Memory。

第一篇论文回答：

> Can a multimodal surgical agent coordinate perception, workflow knowledge, surgeon interaction, and heterogeneous robots to provide reliable intraoperative assistance?

第二篇论文回答：

> Can an agent acquire validated procedural experience from expert demonstrations and use it to assess and improve novice surgeons' decision-making?

第三阶段回答：

> Can experience-grounded surgical intelligence support transferable learning from simulation to supervised clinical practice?

**最终研究愿景：**

> **Experience-Grounded Surgical Intelligence — A unified framework that learns from expert surgical practice, assists surgeons through context-aware human–robot collaboration, and transfers validated procedural knowledge to future surgical trainees.**

这一愿景同时具有 Surgical AI、Medical Robotics、Human–Robot Interaction 和 Surgical Education 的研究价值。

当前最重要的工作不是继续增加独立模型，而是建立能够支撑上述所有应用的 **Unified Surgical State + Guideline-grounded Cognitive Supervisor**。它将是后续机器人协作、经验学习和个性化教学的共同技术基础。
