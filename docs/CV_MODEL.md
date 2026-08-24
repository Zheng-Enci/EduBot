# 基于轻量化双模块架构的课堂学生行为检测系统

## 摘要

针对课堂场景下学生行为检测任务中**实时性**与**多行为并发识别**的需求，本文提出一种**轻量化双模块检测架构**。第一级采用 YOLOv8s 进行人体目标检测，第二级采用自研的微型 LBR-Net（Lightweight Bottleneck Residual Network）网络组对检测到的每个人体区域进行五类课堂行为（趴桌、抬头、站立、玩手机、交头接耳）的二分类识别。与传统的端到端检测方案相比，该架构在保持高检测精度的同时，单模型参数量仅 53,858 ~ 843,362（根据行为难度动态配置），五行为平均 Macro-F1 达 82.96%，显著优于 ResNet18 baseline（68.96%）和四个轻量模型（49.06% ~ 50.67%），且支持灵活扩展新行为类别而无需重新标注全部数据。

**关键词：** 课堂行为检测；目标检测；行为分类；轻量化网络；YOLOv8；BottleneckResNet

---

## 1. 问题定义

### 1.1 研究背景

课堂教学质量评估是教育管理的重要环节。传统的课堂观察依赖人工巡视，效率低、主观性强、难以量化。随着计算机视觉技术的发展，基于监控视频的自动化课堂行为检测成为可能。

### 1.2 任务描述

给定一段课堂监控视频，系统需要完成以下任务：

1. **人体定位（Person Detection）**：在每一帧中检测出所有学生的人体边界框（bounding box）
2. **行为识别（Behavior Classification）**：对每个检测到的人体区域，判断其当前行为类别：
   - **趴桌（Head on Desk）**：学生趴在桌面上
   - **抬头（Look Up）**：学生抬头听讲
   - **站立（Stand）**：学生站立
   - **玩手机（Use Phone）**：学生使用手机
   - **交头接耳（Whispering）**：学生交头接耳

### 1.3 技术挑战

| 挑战 | 描述 |
|------|------|
| **多尺度目标** | 课堂监控视角下，学生人体大小差异显著（近大远小） |
| **密集场景** | 教室内学生排列密集，存在大量遮挡 |
| **实时性要求** | 需对视频流进行逐帧处理，推理速度需满足近实时要求 |
| **行为细粒度** | 行为类别间的视觉差异较小（如趴桌 vs 低头写字） |
| **可扩展性** | 新增行为类别时，不应要求重新标注全部已有数据 |

---

## 2. 方法

### 2.1 整体架构

本文提出的**轻量化双模块检测架构**采用级联（Cascade）策略，将复杂的课堂行为检测任务分解为两个独立的子任务：

```mermaid
flowchart LR
    A[输入帧] --> B[模块一: YOLOv8s<br/>人体检测]
    B --> C[人体 bbox 裁剪]
    C --> D1[趴桌分类器]
    C --> D2[抬头分类器]
    C --> D3[站立分类器]
    C --> D4[玩手机分类器]
    C --> D5[交头接耳分类器]
    D1 --> E[结果汇总<br/>行为时序折线图]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E

    style A fill:#4CAF50,stroke:#2E7D32,color:#fff
    style B fill:#2196F3,stroke:#1565C0,color:#fff
    style C fill:#FF9800,stroke:#E65100,color:#fff
    style D1 fill:#9C27B0,stroke:#6A1B9A,color:#fff
    style D2 fill:#9C27B0,stroke:#6A1B9A,color:#fff
    style D3 fill:#9C27B0,stroke:#6A1B9A,color:#fff
    style D4 fill:#9C27B0,stroke:#6A1B9A,color:#fff
    style D5 fill:#9C27B0,stroke:#6A1B9A,color:#fff
    style E fill:#4CAF50,stroke:#2E7D32,color:#fff
```

**设计动机：**

传统端到端方案（如直接训练 YOLO 检测所有行为类别）存在以下问题：
- 新增行为类别需重新标注全部数据并重新训练整个模型
- 行为类别间的样本不均衡问题直接影响检测性能
- 模型复杂度随类别数线性增长

双模块架构的优势：
1. **解耦检测与分类**：人体检测只需关注 "person" 单一类别，优化目标明确
2. **灵活扩展**：新增行为只需训练一个新的二分类模型，不影响已有模块
3. **多行为并发**：同一人体可同时送入多个行为分类器，检测多重行为
4. **动态选择**：可根据实际场景需求按需选择检测哪些行为类别，无需每次运行全部分类器，避免不必要的算力消耗
5. **轻量化**：每个行为分类模型参数量仅 53,858 ~ 843,362（根据行为难度动态配置），部署灵活

### 2.2 模块一：人体检测

#### 2.2.1 模型选择

选用 **YOLOv8s** 作为人体检测器，仅检测 COCO 数据集中的 "person" 类别（class_id=0）。

**选型依据：**

| 模型 | 参数量 | GFLOPs | mAP50-95 (best) | 模型大小 |
|------|--------|--------|-----------------|---------|
| YOLOv8n | 3.0M | 8.1 | 0.410 | 6.2 MB |
| **YOLOv8s** | **11.1M** | **28.4** | **0.422** | **22.5 MB** |
| YOLOv8m | 25.9M | 78.9 | 0.436 | 51.8 MB |
| YOLOv8l | 43.6M | 164.8 | 0.338 | 87.6 MB |

YOLOv8s 在精度与速度之间取得了最佳平衡：mAP50-95 仅比 v8m 低 0.014，但参数量减少超过 50%，推理速度快数倍。

#### 2.2.2 推理配置

```python
model(imgsz=512, conf=0.08, iou=0.16, classes=[0])
```

- 输入分辨率：512×512
- 置信度阈值：0.08（低阈值确保高召回，由后续分类模块过滤误检）
- IoU 阈值：0.16（密集场景下允许更多重叠检测）
- 仅检测 person 类

#### 2.2.3 训练配置

| 参数 | 值 |
|------|-----|
| 优化器 | AdamW |
| 初始学习率 | 0.01 |
| 权重衰减 | 0.0005 |
| Batch Size | 4 |
| Epochs | 200 |
| EarlyStop Patience | 1000 |
| 数据增强 | RandAugment + Random Erasing (0.4) |
| 输入尺寸 | 640×640 |
| 训练硬件 | NVIDIA RTX 4060 Ti (8GB) |

### 2.3 模块二：行为分类

#### 2.3.1 自研 BottleneckResNet 网络

针对课堂行为分类任务的特点（二分类、小尺寸输入、轻量化需求），设计了微型 BottleneckResNet 网络：

**网络结构：**

```
Stage 1: Conv(3→32, k=3, s=1) + BN + LeakyReLU(0.2) + AvgPool(k=2, s=2)

Stage 2: BottleneckResNet 堆叠
  ├── BottleneckResNet(32→32, s=1) ×2
  ├── AvgPool(k=2, s=2)
  ├── BottleneckResNet(32→64, s=2) + BottleneckResNet(64→64, s=1)
  ├── AvgPool(k=2, s=2)
  └── BottleneckResNet(64→128, s=2) + BottleneckResNet(128→128, s=1)

Stage 3: 分类头
  AdaptiveAvgPool(1) → Flatten → Dropout(0.4)
  → Linear(128→64) + LeakyReLU(0.2)
  → Linear(64→32) + LeakyReLU(0.2)
  → Linear(32→2)
```

**BottleneckResNet 单元：**

```
输入 → Conv1x1(降维至 in_channels//4) + BN + LeakyReLU(0.2)
     → Conv3x3 + BN + LeakyReLU(0.2)
     → Conv1x1(升维至 out_channels) + BN
     → (+ 残差连接: shortcut)
     → LeakyReLU(0.2)
```

残差连接策略：当 stride ≠ 1 或通道数不匹配时，使用 1×1 卷积对齐维度。

#### 2.3.2 模型规格

LBR-Net 根据行为难度动态配置残差块数量（6/8/10 块），对应不同参数量：

| 模型 | 残差块数 | 参数量 | 输入尺寸 | 验证集 Macro-F1 | 验证集 Accuracy |
|------|---------|--------|---------|----------------|----------------|
| HeadOnDeskModel（趴桌） | 8 | 212,578 | 64×64 | 71.11% | 94.96% |
| LookUpModel（抬头） | 10 | 843,362 | 64×64 | 98.44% | 98.70% |
| StandModel（站立） | 6 | 53,858 | 64×64 | 96.92% | 99.31% |
| UsePhoneModel（玩手机） | 8 | 212,578 | 64×64 | 81.89% | 94.98% |
| WhisperingModel（交头接耳） | 8 | 212,578 | 64×64 | 66.44% | 94.57% |

**五行为平均 Macro-F1：82.96%**

#### 2.3.3 数据预处理

```python
transforms.Compose([
    transforms.Resize((64, 64)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5])
])
```

### 2.4 推理流程

**视频处理流程：**

1. 加载 6 个模型（1 个 YOLOv8s + 5 个 LBR-Net 行为分类器）
2. 通过 HTTP 轮询后端 API 获取待处理视频任务
3. 对每个视频逐帧处理：
   - YOLOv8s 检测当前帧中所有人体 bbox
   - 根据 bbox 裁剪出每个人体区域（small_image）
   - 将 small_images 批量送入 5 个行为分类模型（可按需动态选择）
   - 统计每帧各类行为的发生人数
4. 处理完成后通过 API 回传结果

**图片处理流程：**

- 作为独立 Flask 服务运行，暴露 `/process_image` API
- 接收图片和待检测行为类别列表，返回检测结果

---

## 3. 实验

### 3.1 实验环境

| 类别 | 配置 |
|------|------|
| GPU | NVIDIA GeForce RTX 4060 Ti (8GB) |
| CUDA | 12.4 |
| PyTorch | 2.5.1 |
| Python | 3.13 |
| Ultralytics | 8.3.99 |
| OpenCV | 4.11.0 |

### 3.2 数据集

- **人体检测数据集**：基于厦门工学院真实课堂监控场景采集并标注，仅标注 "person" 类别
- **行为分类数据集**：从课堂视频中裁剪人体区域，按行为类别标注
- **验证集规模**：2,300 张图片，65,987 个实例（人体检测）

### 3.3 人体检测模型对比实验

#### 3.3.1 YOLO 系列对比

下表展示了 YOLOv8 四个不同规模模型在课堂场景数据集上的检测性能对比（best.pt 验证指标）：

| 模型 | 参数量 | GFLOPs | Precision | Recall | mAP@50 | mAP@50-95 | 模型大小 | 训练时间 |
|------|--------|--------|-----------|--------|--------|-----------|---------|---------|
| YOLOv8n | 3.0M | 8.1 | 0.770 | 0.586 | 0.685 | 0.410 | 6.2 MB | 5.14 h |
| **YOLOv8s** | **11.1M** | **28.4** | **0.770** | **0.606** | **0.704** | **0.422** | **22.5 MB** | **7.42 h** |
| YOLOv8m | — | — | — | — | — | 0.436 | — | 14.41 h |
| YOLOv8l | 43.6M | 164.8 | 0.831 | 0.507 | 0.533 | 0.338 | 87.6 MB | 17.85 h |

**分析：**
- YOLOv8s 在 mAP@50-95 上达到 0.422，仅比 v8m 低 0.014，但参数量仅为 v8m 的约 1/4
- YOLOv8l 因训练后期 val_loss 出现 NaN，指标严重退化（Recall 暴跌至 0.507）
- YOLOv8n 虽然最轻量，但 mAP@50-95 比 v8s 低 0.012
- **综合选择 YOLOv8s**：在精度、速度、模型大小之间取得最优平衡

#### 3.3.2 Faster R-CNN 系列对比

为验证 YOLO 架构在课堂场景下的优势，同时训练了四种 Faster R-CNN 变体作为 baseline：

| 模型 | 参数量 | GFLOPs | Val mAP | Val mAP@50 | Val mAP@75 | Val mAR@100 | 模型大小 | 训练时间 | 推理速度 |
|------|--------|--------|---------|------------|------------|-------------|---------|---------|---------|
| Faster R-CNN (MobileNetV3 Large 320 FPN) | 18.9M | 0.9 | 9.09 | 24.92 | 4.74 | 14.57 | — | 11.72 h | 36 fps |
| Faster R-CNN (MobileNetV3 Large FPN) | 18.9M | 4.5 | 22.33 | 45.93 | 19.49 | 28.62 | 72.4 MB | 11.72 h | 38 fps |
| Faster R-CNN (ResNet50 FPN) | 41.3M | 133.9 | **28.61** | **50.65** | 29.55 | **35.33** | 158 MB | 33.56 h | 17 fps |
| Faster R-CNN (ResNet50 FPN v2) | 43.3M | 280.4 | 23.17 | 41.81 | 23.68 | 28.41 | — | — | 12 fps |

**分析：**
- 所有 Faster R-CNN 变体的 Val mAP 均显著低于 YOLOv8s（最高 28.61 vs 70.4 mAP@50）
- Faster R-CNN 存在严重的 Train-Val gap（如 ResNet50 FPN: Train mAP 83.68 vs Val mAP 28.61），过拟合现象明显
- 即使是表现最好的 Faster R-CNN (ResNet50 FPN)，其 Val mAP@50 (50.65) 也远低于 YOLOv8s (70.4)
- YOLOv8s 在训练时间（7.42h vs 33.56h）和推理速度上也全面优于 Faster R-CNN

#### 3.3.3 人体检测模型综合对比

| 模型 | 架构类型 | 参数量 | mAP@50 | mAP@50-95 | 训练时间 | 推理速度 |
|------|---------|--------|--------|-----------|---------|---------|
| Faster R-CNN (MobileNetV3 320) | Two-Stage | 18.9M | 24.92 | — | 11.72 h | 36 fps |
| Faster R-CNN (MobileNetV3) | Two-Stage | 18.9M | 45.93 | — | 11.72 h | 38 fps |
| Faster R-CNN (ResNet50) | Two-Stage | 41.3M | 50.65 | 28.61 | 33.56 h | 17 fps |
| Faster R-CNN (ResNet50 v2) | Two-Stage | 43.3M | 41.81 | 23.17 | — | 12 fps |
| YOLOv8n | One-Stage | 3.0M | 68.50 | 41.00 | 5.14 h | — |
| **YOLOv8s (Ours)** | **One-Stage** | **11.1M** | **70.40** | **42.20** | **7.42 h** | **~900 fps** |
| YOLOv8m | One-Stage | 25.9M | 67.40 | 43.60 | 14.41 h | — |
| YOLOv8l | One-Stage | 43.6M | 53.30 | 33.80 | 17.85 h | — |

> 注：YOLO 指标为 best.pt EarlyStop 验证结果；Faster R-CNN 指标为独立评估结果。

### 3.4 行为分类模型对比实验

为验证 LBR-Net 的有效性，在相同数据集与训练配置下，与 ResNet18 及四种主流轻量级模型进行六模型横向对比。主指标为 **Macro-F1**（兼顾正负类平衡评估）。

#### 3.4.1 六模型平均 Macro-F1 对比

| 模型 | 参数量 | GFLOPs | 平均 Macro-F1 | 相对 LBR-Net |
|------|--------|--------|--------------|-------------|
| **LBR-Net (Ours)** | **53,858 ~ 843,362** | **—** | **82.96%** | **—** |
| ResNet18 | 11,177,538 | 0.148 | 68.96% | −14.00 pp |
| MobileNetV2-0.20 | 192,898 | 0.003 | 49.06% | −33.90 pp |
| MobileNetV3-Small-0.35 | 198,466 | 0.001 | 50.11% | −32.85 pp |
| ShuffleNetV2-Tiny | 202,306 | 0.002 | 49.88% | −33.08 pp |
| MobileNetV1-0.25 | 213,586 | 0.004 | 50.67% | −32.29 pp |

#### 3.4.2 五行为分类详细对比（Macro-F1）

| 模型 | 趴桌 | 抬头 | 站立 | 玩手机 | 交头接耳 | 平均 |
|------|------|------|------|--------|---------|------|
| **LBR-Net (Ours)** | **71.11%** | **98.44%** | **96.92%** | **81.89%** | **66.44%** | **82.96%** |
| ResNet18 | 60.57% | 80.38% | 88.58% | 65.89% | 49.37% | 68.96% |
| MobileNetV2-0.20 | 48.83% | 52.25% | 47.78% | 47.86% | 48.60% | 49.06% |
| MobileNetV3-Small-0.35 | 55.25% | 41.35% | 57.00% | 48.35% | 48.60% | 50.11% |
| ShuffleNetV2-Tiny | 48.83% | 53.06% | 47.78% | 50.87% | 48.88% | 49.88% |
| MobileNetV1-0.25 | 50.42% | 53.22% | 50.04% | 50.34% | 49.32% | 50.67% |

#### 3.4.3 五行为分类详细对比（Accuracy）

| 模型 | 趴桌 | 抬头 | 站立 | 玩手机 | 交头接耳 |
|------|------|------|------|--------|---------|
| **LBR-Net (Ours)** | 94.96% | 98.70% | 99.31% | 94.98% | 94.57% |
| ResNet18 | 86.24% | 84.14% | 96.23% | 83.68% | 72.49% |
| MobileNetV2-0.20 | 95.43% | 55.27% | 91.49% | 91.78% | 94.57% |
| MobileNetV3-Small-0.35 | 85.13% | 70.50% | 85.33% | 91.82% | 94.57% |
| ShuffleNetV2-Tiny | 95.43% | 54.85% | 91.49% | 72.62% | 83.05% |
| MobileNetV1-0.25 | 95.09% | 56.86% | 85.60% | 84.79% | 79.52% |

**分析：**
- LBR-Net 以平均 Macro-F1 **82.96%** 大幅领先，比 ResNet18 高出 **14.00 个百分点**，比最优轻量模型（MobileNetV1-0.25, 50.67%）高出 **32.29 个百分点**
- 四个轻量模型（MobileNetV2/V3、ShuffleNetV2、MobileNetV1）在多数行为上出现 **正类完全漏检**（F1=0），Macro-F1 退化至接近随机水平（~50%）
- ResNet18 虽然参数量是 LBR-Net 最大配置的 **13.2 倍**（11.18M vs 843K），但在交头接耳等难样本行为上仍落后 LBR-Net **17.07 pp**（49.37% vs 66.44%）
- LBR-Net 五个模型的总参数量为 **1,534,954**（~1.53M），仅为单个 ResNet18 的 **13.7%**，五个模型可同时运行

### 3.5 最终系统指标

| 指标 | 数值 |
|------|------|
| 人体检测模型 | YOLOv8s（mAP@50 = 0.704, mAP@50-95 = 0.422） |
| 人体检测推理速度 | ~1.1 ms/frame (inference) |
| 行为分类架构 | LBR-Net（5 个二分类器） |
| 行为分类平均 Macro-F1 | 82.96% |
| 行为分类平均 Accuracy | 96.50% |
| 行为分类单模型参数量 | 53,858 ~ 843,362 |
| 行为分类五模型总参数量 | 1,534,954（~1.53M） |
| 系统总参数量 | 11.1M + 1.53M ≈ **12.63M** |
| 支持行为类别 | 5（趴桌、抬头、站立、玩手机、交头接耳） |
| 输出指标 | 抬头率、趴桌率、站立率、玩手机率、交头接耳率（时序动态折线图） |

---

## 4. 可视化结果

### 4.1 YOLOv8s 人体检测结果

#### 4.1.1 Precision-Recall 曲线

![PR Curve](images/yolo/v8s/PR_curve.png)

#### 4.1.2 F1 曲线

![F1 Curve](images/yolo/v8s/F1_curve.png)

#### 4.1.3 Precision 曲线

![P Curve](images/yolo/v8s/P_curve.png)

#### 4.1.4 Recall 曲线

![R Curve](images/yolo/v8s/R_curve.png)

#### 4.1.5 混淆矩阵

![Confusion Matrix](images/yolo/v8s/confusion_matrix_normalized.png)

#### 4.1.6 训练结果总览

![Results](images/yolo/v8s/results.png)

#### 4.1.7 验证集预测可视化

| 预测结果 | 标签 |
|:---:|:---:|
| ![Pred batch 0](images/yolo/v8s/val_batch0_pred.jpg) | ![Labels batch 0](images/yolo/v8s/val_batch0_labels.jpg) |
| ![Pred batch 1](images/yolo/v8s/val_batch1_pred.jpg) | ![Labels batch 1](images/yolo/v8s/val_batch1_labels.jpg) |
| ![Pred batch 2](images/yolo/v8s/val_batch2_pred.jpg) | ![Labels batch 2](images/yolo/v8s/val_batch2_labels.jpg) |

### 4.2 Faster R-CNN 训练 Loss 曲线（Baseline 对比）

#### 4.2.1 Faster R-CNN (ResNet50 FPN) — 最佳 Faster R-CNN 变体

| 总 Loss | 平均 Loss |
|:---:|:---:|
| ![Total Loss](images/faster_rcnn/total_losses.png) | ![Avg Loss](images/faster_rcnn/avg_losses.png) |

### 4.3 行为分类训练曲线（BottleneckResNet）

#### 4.3.1 站立检测模型 (Stand)

| 验证集准确率 | 训练集准确率 | 最高验证准确率 | 损失曲线 |
|:---:|:---:|:---:|:---:|
| ![Val Acc](images/classification/stand_val_eval_accuracy_log.png) | ![Train Acc](images/classification/stand_train_eval_accuracy_log.png) | ![Max Val Acc](images/classification/stand_max_val_accuracy_log.png) | ![Loss](images/classification/stand_avg_loss_log.png) |

#### 4.3.2 玩手机检测模型 (Use Phone)

| 验证集准确率 | 训练集准确率 | 最高验证准确率 | 损失曲线 |
|:---:|:---:|:---:|:---:|
| ![Val Acc](images/classification/use_phone_val_eval_accuracy_log.png) | ![Train Acc](images/classification/use_phone_train_eval_accuracy_log.png) | ![Max Val Acc](images/classification/use_phone_max_val_accuracy_log.png) | ![Loss](images/classification/use_phone_avg_loss_log.png) |

#### 4.3.3 趴桌检测模型 (Head on Desk)

| 验证集准确率 | 训练集准确率 | 最高验证准确率 | 损失曲线 |
|:---:|:---:|:---:|:---:|
| ![Val Acc](images/classification/head_on_desk_val_eval_accuracy_log.png) | ![Train Acc](images/classification/head_on_desk_train_eval_accuracy_log.png) | ![Max Val Acc](images/classification/head_on_desk_max_val_accuracy_log.png) | ![Loss](images/classification/head_on_desk_avg_loss_log.png) |

#### 4.3.4 抬头检测模型 (Look Up)

| 验证集准确率 | 训练集准确率 | 最高验证准确率 | 损失曲线 |
|:---:|:---:|:---:|:---:|
| ![Val Acc](images/classification/look_up_val_eval_accuracy_log.png) | ![Train Acc](images/classification/look_up_train_eval_accuracy_log.png) | ![Max Val Acc](images/classification/look_up_max_val_accuracy_log.png) | ![Loss](images/classification/look_up_avg_loss_log.png) |

#### 4.3.5 交头接耳检测模型 (Whispering)

| 验证集准确率 | 训练集准确率 | 最高验证准确率 | 损失曲线 |
|:---:|:---:|:---:|:---:|
| ![Val Acc](images/classification/whispering_val_eval_accuracy_log.png) | ![Train Acc](images/classification/whispering_train_eval_accuracy_log.png) | ![Max Val Acc](images/classification/whispering_max_val_accuracy_log.png) | ![Loss](images/classification/whispering_avg_loss_log.png) |

---

## 5. 复现步骤

### 5.1 环境要求

```
Python >= 3.12
CUDA >= 12.4
GPU VRAM >= 8GB (推荐 NVIDIA RTX 4060 Ti 或更高)
```

### 5.2 安装依赖

```bash
# 克隆项目
git clone <repository_url>
cd EduBot

# 安装依赖
pip install ultralytics==8.3.99
pip install torch==2.5.1 torchvision==0.20.1
pip install opencv-python==4.11.0.86
pip install flask==3.1.0 flask-cors==5.0.1
pip install sqlalchemy==2.0.40 pymysql==1.1.1
pip install bcrypt==4.3.0 pyjwt==2.10.1
```

### 5.3 人体检测模型训练

```bash
# 准备数据集（YOLO 格式）
# 数据集目录结构：
# dataset/
#   train/
#     images/
#     labels/
#   val/
#     images/
#     labels/
#   data.yaml

# 训练 YOLOv8s
from ultralytics import YOLO

model = YOLO('yolov8s.pt')  # 加载预训练权重
results = model.train(
    data='dataset/data.yaml',
    epochs=200,
    batch=4,
    imgsz=640,
    optimizer='AdamW',
    lr0=0.01,
    weight_decay=0.0005,
    patience=1000,
    erasing=0.4,
    auto_augment='randaugment',
    mosaic=0.0,
    mixup=0.0,
    device=0
)
```

### 5.4 行为分类模型训练

```python
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import transforms

# 数据预处理
transform = transforms.Compose([
    transforms.Resize((64, 64)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5])
])

# 数据集
train_dataset = ImageFolder('dataset/train', transform=transform)
val_dataset = ImageFolder('dataset/val', transform=transform)
train_loader = DataLoader(train_dataset, batch_size=64, shuffle=True)
val_loader = DataLoader(val_dataset, batch_size=64, shuffle=False)

# 模型、损失函数、优化器
model = BottleneckResNetClassifier(num_classes=2)
criterion = nn.BCEWithLogitsLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.0005)

# 训练循环
for epoch in range(10):
    model.train()
    for images, labels in train_loader:
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels.float())
        loss.backward()
        optimizer.step()
    
    # 验证
    model.eval()
    correct = 0
    total = 0
    with torch.no_grad():
        for images, labels in val_loader:
            outputs = model(images)
            _, predicted = torch.max(outputs, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
    print(f'Epoch [{epoch+1}/10], Val Accuracy: {100*correct/total:.2f}%')
```

### 5.5 推理部署

```bash
# 启动后端服务
cd BackEnd
python App.py

# 启动前端服务
cd FrontEnd
python main.py

# 启动视频推理服务
cd Model
python 处理视频.py

# 启动图片推理服务
cd Model
python 处理图片.py
```

### 5.6 预训练权重

| 模型 | 权重文件 | 用途 |
|------|---------|------|
| YOLOv8s | `Model/weights/all.pt` | 人体检测 |
| HeadOnDeskModel | `Model/weights/head_on_desk.pth` | 趴桌行为分类 |
| LookUpModel | `Model/weights/look_up.pth` | 抬头行为分类 |
| StandModel | `Model/weights/stand.pth` | 站立行为分类 |
| UsePhoneModel | `Model/weights/play_phone.pth` | 玩手机行为分类 |
| WhisperingModel | `Model/weights/whispering.pth` | 交头接耳行为分类 |

---

## 6. 总结

本文提出的轻量化双模块检测架构在课堂行为检测任务中取得了以下成果：

1. **人体检测**：YOLOv8s 达到 mAP@50 = 0.704、mAP@50-95 = 0.422，全面超越 Faster R-CNN 系列 baseline（最佳 mAP@50 仅 0.5065），且训练时间仅为 Faster R-CNN 的 22%
2. **行为分类**：LBR-Net 以五模型总参数量 1.53M（仅为单个 ResNet18 的 13.7%）实现平均 Macro-F1 82.96%，大幅超越 ResNet18（68.96%）及四种主流轻量模型（49~51%）
3. **系统级优势**：双模块架构支持按需动态选择行为分类器，五模型总参数量仅 ~1.53M，可灵活扩展新行为类别，适合实际教学场景的持续迭代需求

---

## 参考文献

1. Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLOv8. https://github.com/ultralytics/ultralytics
2. He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep Residual Learning for Image Recognition. CVPR.
3. Lin, T.-Y., et al. (2017). Feature Pyramid Networks for Object Detection. CVPR.
4. Howard, A., et al. (2019). Searching for MobileNetV3. ICCV.
