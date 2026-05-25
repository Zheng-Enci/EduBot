# EduBot - AI课堂教学评测系统

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1.0-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

EduBot 是一个基于 AI 的智能教育评估系统，提供专业的课堂教学评测服务。系统通过深度学习技术实现课堂行为分析、视频处理、图像识别等功能，助力教育工作者提升教学质量。

## ✨ 主要功能

### 🎥 视频分析
- **实时行为检测**：使用手机、站立、趴桌、抬头等行为识别
- **人群密度统计**：AI 驱动的人群密度动态监测与计数
- **视频处理报告**：自动生成详细的行为分析报告和数据可视化

### 📊 图像处理
- **行为识别**：支持多种课堂行为检测
- **实时统计**：实时统计人数和行为分布

### 📝 PPTX 智能生成
- **思维导图生成**：从 PPTX 文件自动生成结构化思维导图
- **题目生成**：智能生成高质量题目与配套解析
- **教案生成**：自动生成结构清晰的教学设计方案

### 🤖 AI 智能助手
- **小智助手**：智能对话服务，涵盖教育相关问题
- **多平台支持**：支持 DeepSeek、文心一言、通义千问、ChatGPT、Claude 等主流大语言模型

### 📈 英语重难点分析
- **知识点分析**：智能分析英语教学重难点
- **专业评估**：提供专业的学术支持

## 🚀 快速开始

### 环境要求

- Python 3.13
- pip 包管理器

### 安装步骤

1. **克隆项目**
```bash
git clone https://gitee.com/zheng-enci050704/AiKeTangJiaoXuePingCeXiTong_QianDuan.git
cd AiKeTangJiaoXuePingCeXiTong_QianDuan
```

2. **安装依赖**
```bash
# 方法一：使用 requirements.txt（推荐）
pip install -r requirements.txt

# 方法二：使用安装脚本
python install_dependencies.py
```

3. **配置环境**
```bash
# 直接编辑 config.py，设置你的域名和端口
# 根据实际情况修改 front_end_domain_name 和 backend_domain_name
```

4. **运行项目**
```bash
python main.py
```

5. **访问系统**
```
打开浏览器访问：http://localhost:8080
```

## 📁 项目结构

```
AiKeTangJiaoXuePingCeXiTong_QianDuan/
├── main.py                      # Flask 主应用入口
├── config.py                    # 配置文件
├── requirements.txt             # Python 依赖列表
├── install_dependencies.py      # 依赖安装脚本
├── templates/                   # HTML 模板目录
│   ├── IndexPage.html          # 首页
│   ├── LoginRegisterPage.htm   # 登录注册页
│   ├── NavigationPage.htm      # 导航页
│   ├── VideoProcessingPage.htm # 视频处理页
│   ├── ShowVideoProcessedResultPage.htm # 视频结果展示页
│   ├── ImageProcessingPage.htm # 图像处理页
│   ├── PersonalCenterPage.htm  # 个人中心
│   ├── AiChatPage.htm          # AI 对话页
│   ├── PptxGeneratesMindMapsPage.htm    # 思维导图生成页
│   ├── PptxGeneratesQuestionsPage.htm   # 题目生成页
│   ├── PptxGeneratesLessonPlansPage.htm # 教案生成页
│   └── AnalysisOfKeyEnglishDifficultiesAndPointsPage.htm # 英语分析页
└── static/                      # 静态资源目录
    ├── icons/                   # 图标文件
    └── javascripts/             # JavaScript 文件
        ├── VideoProcessing.js
        ├── ShowVideoProcessedResult.js
        ├── ImageProcessing.js
        ├── AiChat.js
        └── ...
```

## ⚙️ 配置说明

在 `config.py` 中配置以下参数：

```python
class Config:
    def __init__(self) -> None:
        self.config_dict = {
            'debug': False,                    # 调试模式
            'host': '0.0.0.0',                 # 监听地址
            'port': 8080,                      # 监听端口
            'front_end_domain_name': 'http://your-domain:9004',  # 前端域名（请根据实际情况修改）
            'backend_domain_name': 'http://your-backend:9004/zheng_en_ci',  # 后端API域名（请根据实际情况修改）
        }
```

**注意**：请根据你的实际部署环境修改 `front_end_domain_name` 和 `backend_domain_name` 的值。

## 🛠️ 技术栈

### 后端
- **Flask 3.1.0** - Web 框架
- **Flask-CORS 5.0.1** - 跨域支持

### 前端
- **ECharts 5.4.3** - 数据可视化
- **Font Awesome 6.4.2** - 图标库
- **jQuery 3.6.4** - JavaScript 库
- **Bootstrap 5.2.3** - CSS 框架
- **Marked.js** - Markdown 解析
- **Highlight.js 11.7.0** - 代码高亮

## 📖 使用说明

### 视频处理
1. 进入视频处理页面
2. 选择要检测的行为类型（使用手机、站立、趴桌、抬头）
3. 上传视频文件
4. 等待处理完成
5. 查看详细的分析报告和可视化数据

### PPTX 生成
- **思维导图**：上传 PPTX 文件，系统自动提取内容并生成思维导图
- **题目生成**：上传 PPTX 或输入需求，生成题目和解析
- **教案生成**：上传 PPTX 或输入教学信息，生成教案

### AI 助手
- 在 AI 对话页面与智能助手交流
- 支持教育相关问题咨询
- 可切换到其他大语言模型平台

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📝 许可证

本项目采用 [MIT License](LICENSE) 开源许可证。

## 👥 作者

**郑恩赐**

## 🙏 致谢

感谢所有为本项目做出贡献的开发者和使用者！

## 📧 联系方式

如有问题或建议，请通过以下方式联系：
- 提交 [Issue](https://gitee.com/zheng-enci050704/AiKeTangJiaoXuePingCeXiTong_QianDuan/issues)
- 发送邮件至：zheng_enci@qq.com

---

**注意**：本项目为前端展示系统，需要配合后端 API 服务使用。请确保后端服务正常运行并正确配置。

**后端项目地址**：[AiKeTangJiaoXuePingCeXiTong_HouDuan](https://gitee.com/zheng-enci050704/AiKeTangJiaoXuePingCeXiTong_HouDuan)

