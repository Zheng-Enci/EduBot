# EduBot — AI 课堂教学评测系统

> **作者：** 郑恩赐 | **指导教师：** 王飞帆、谢智新 | **单位：** 厦门工学院 人工智能创作坊

EduBot 是一套面向高校课堂场景的 **AI 教学评测系统**，通过计算机视觉技术自动分析课堂监控视频，量化学生行为表现（抬头率、趴桌率、站立率、玩手机率、交头接耳率），并集成 AI 辅助教学工具（思维导图生成、智能出题、教案生成、英语重难点分析），为教学质量评估提供数据支撑。

---

## 系统架构

```
┌─────────────┐    HTTP/AJAX    ┌─────────────┐    HTTP/API     ┌─────────────┐
│  FrontEnd   │ ──────────────→ │  BackEnd    │ ──────────────→ │  Model 层   │
│  (Flask)    │ ←────────────── │  (Flask)    │ ←────────────── │  (PyTorch)  │
│  Port 8080  │                 │  Port 5000  │                 │             │
└─────────────┘                 └──────┬──────┘                 └─────────────┘
                                       │
                                 ┌─────┴─────┐
                                 │   MySQL   │
                                 │  数据库    │
                                 └───────────┘
```

### 三层架构

| 层级 | 技术栈 | 职责 |
|------|--------|------|
| **FrontEnd** | Flask + Bootstrap 5 + jQuery + ECharts | 页面渲染、数据可视化、用户交互 |
| **BackEnd** | Flask + SQLAlchemy + JWT + bcrypt | API 服务、用户管理、任务调度、数据持久化 |
| **Model** | PyTorch + Ultralytics YOLOv8 + OpenCV | 目标检测、行为分类、LLM 推理 |

---

## 核心功能

### 1. 课堂行为检测（CV 代表作）

系统采用**轻量化双模块检测架构**实现课堂行为自动识别：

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

- **模块一**：YOLOv8s 人体检测 → mAP@50 = 0.704, mAP@50-95 = 0.422
- **模块二**：自研 LBR-Net 行为分类 → 平均 Macro-F1 82.96%，五模型总参数仅 ~1.53M

支持五类课堂行为的实时检测：趴桌、抬头、站立、玩手机、交头接耳。检测结果以时序动态折线图展示（抬头率、趴桌率等）。

> **详细算法说明、对比实验、可视化结果及复现步骤，请参阅 [CV 代表作文档](docs/CV_MODEL.md)**

### 2. AI 辅助教学工具

| 功能 | 底层模型 | 说明 |
|------|---------|------|
| AI 对话（小智助手） | 通义千问 (Qwen-turbo) | 基于 LangChain 的智能问答 |
| 思维导图生成 | 通义千问 + Pydantic | PPT 内容结构化，自动生成思维导图 |
| 智能出题 | 通义千问 | 根据教学内容自动生成测试题 |
| 教案生成 | 通义千问 | 辅助教师编写教案 |
| 英语重难点分析 | 通义千问 | 英语教学内容重难点解析 |

### 3. 视频/图片处理

- **视频处理**：上传课堂视频 → 逐帧检测 → 生成行为时序分析报告
- **图片处理**：上传课堂截图 → 实时行为检测 → 返回标注结果

---

## 项目结构

```
EduBot/
├── BackEnd/                    # 后端服务 (Flask API)
│   ├── App.py                  # 主入口
│   ├── Tools/                  # 工具模块（配置、日志、密码、Token）
│   ├── blueprint/              # API 蓝图（14 个模块）
│   └── blueprint_dao/          # 数据访问层（SQLAlchemy ORM）
│
├── FrontEnd/                   # 前端服务 (Flask 模板渲染)
│   ├── main.py                 # 主入口
│   ├── templates/              # 13 个 HTML 页面
│   └── static/                 # 静态资源（JS、图标）
│
├── Model/                      # AI 模型层
│   ├── models/                 # 模型定义
│   │   ├── yolo_model.py       # YOLOv8s 人体检测
│   │   ├── head_on_desk_model.py
│   │   ├── look_up_model.py
│   │   ├── stand_model.py
│   │   └── use_phone_model.py
│   ├── weights/                # 预训练权重
│   ├── 处理视频.py              # 视频推理服务
│   ├── 处理图片.py              # 图片推理服务
│   └── 通义千问.py              # LLM 服务
│
└── docs/                       # 文档
    └── CV_MODEL.md             # CV 代表作（算法详解与实验）
```

---

## 快速开始

### 环境要求

- Python >= 3.12
- CUDA >= 12.4
- MySQL 数据库
- GPU VRAM >= 8GB（推理）

### 安装与运行

```bash
# 1. 安装依赖
python install_dependencies.py

# 2. 配置数据库（修改 BackEnd/Tools/config.py）

# 3. 启动后端
cd BackEnd && python App.py

# 4. 启动前端
cd FrontEnd && python main.py

# 5. 启动模型推理服务
cd Model && python 处理视频.py
```

---

## 技术栈

| 层面 | 技术 |
|------|------|
| 深度学习 | PyTorch 2.5.1, Ultralytics YOLOv8 8.3.99, OpenCV 4.11.0 |
| LLM | LangChain 0.3.24, OpenAI 兼容接口 (通义千问) |
| 后端 | Flask 3.1.0, SQLAlchemy 2.0.40, JWT (HS512), bcrypt |
| 前端 | Bootstrap 5.2.3, jQuery 3.6.4, ECharts 5.4.3 |
| 数据库 | MySQL + PyMySQL 1.1.1 |
| 部署 | PyInstaller 6.14.2 |

---

## 许可证

MIT License
