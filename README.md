# 🧪 Dr. Zhang (老张) - AI Chemical Expert Agent

<div align="center">

**An Intelligent PE Film Formula Expert powered by Agentic Workflow + Mathematical Optimization**

[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![LangGraph](https://img.shields.io/badge/Framework-LangGraph-green.svg)](https://github.com/langchain-ai/langgraph)
[![PuLP](https://img.shields.io/badge/Math-PuLP-orange.svg)](https://coin-or.github.io/pulp/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

*"Cost-Sensitive. Experienced. No Nonsense."*

</div>

---

## 📦 交付清单 (Delivery Checklist)

| 类别 | 交付内容 | 说明 |
| :--- | :--- | :--- |
| **核心源码** | `src/agent_graph.py` | LangGraph 状态机，Agent 编排核心 |
| | `src/optimizer.py` | PuLP 线性规划引擎，配方成本优化 |
| | `src/retriever.py` | FAISS 向量检索 + 混合搜索 |
| | `src/guardrails.py` | 化工安全规则检测引擎 |
| | `src/app.py` | Streamlit Web 交互界面 |
| **数据工程** | `scripts/build_db.py` | 知识库构建脚本 |
| | `scripts/fetch_live_data.py` | 实时价格爬虫 Agent |
| | `data/seed_materials.yaml` | 42 种真实化工原料数据 |
| **测试套件** | `tests/batch_evaluate_agent.py` | 10+ 场景自动化测试 |
| | `tests/test_*.py` | 单元测试集 |
| **文档** | `README.md` (本文件) | 项目说明文档 |

---

## 📁 项目结构 (Project Structure)

```
dr_zhang_agent/
├── 📂 src/                          # 核心源代码
│   ├── agent_graph.py              # LangGraph Agent 状态机编排
│   ├── app.py                      # Streamlit Web 应用入口
│   ├── optimizer.py                # PuLP 线性规划配方优化器
│   ├── retriever.py                # FAISS 向量检索引擎
│   ├── guardrails.py               # 化工安全护栏规则
│   └── schema.py                   # Pydantic 数据模型定义
│
├── 📂 scripts/                      # 数据处理脚本
│   ├── build_db.py                 # 知识库构建（YAML → JSON → FAISS）
│   └── fetch_live_data.py          # 实时价格爬虫 Agent
│
├── 📂 data/                         # 数据存储
│   ├── seed_materials.yaml         # 42 种原料种子数据
│   └── material_database.json      # 构建后的结构化数据库
│
├── 📂 tests/                        # 自动化测试
│   ├── batch_evaluate_agent.py     # 批量场景评测
│   ├── test_intent.py              # 意图识别测试
│   ├── test_retrieval.py           # 检索功能测试
│   └── test_optimizer_standalone.py # 优化器单元测试
│
├── 📂 assets/                       # 静态资源
│   └── demo_video.mp4              # 运行效果演示视频
│
├── .env.example                    # 环境变量模板
├── .gitignore                      # Git 忽略规则
├── requirements.txt                # Python 依赖
└── README.md                       # 项目说明（本文件）
```

---

## 🎬 运行效果展示 (Demo)

观看 "老张" 智能体的实时运行效果（2倍速演示）：

https://github.com/user-attachments/assets/demo_video.mp4

> **提示**: 如果视频无法直接播放，请下载 `assets/demo_video.mp4` 文件本地查看。

### 功能演示亮点：
- 🔍 **智能语义检索** - 理解 "刚性更强"、"高透明度" 等自然语言描述
- 📊 **精确成本优化** - 数学规划求解，成本从 9000+ 降至 6560 元/吨
- 🛡️ **安全护栏** - 识别并拒绝危险配方（如 HDPE 收缩膜）
- 💬 **专家人设对话** - 稳重、惜字如金、成本敏感的 "老张" 风格

---

## 🚀 快速开始 (Quick Start)

### 1. 环境准备

确保已安装 **Python 3.9+**

```bash
# 克隆项目
git clone https://github.com/Sh3lock/dr_zhang_agent.git
cd dr_zhang_agent

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
.\venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件并配置 API Key：

```bash
# .env
DASHSCOPE_API_KEY=your_dashscope_api_key_here
# 或
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. 构建知识库

首次运行前，需初始化并构建本地向量数据库：

```bash
python scripts/build_db.py
```

### 4. 启动应用

启动 Streamlit Web 界面：

```bash
streamlit run src/app.py
```

在浏览器中打开显示的 URL，即可开始与 "老张" 对话！

### 5. 运行自动化测试（可选）

验证所有功能模块是否正常：

```bash
python tests/batch_evaluate_agent.py
```

---

## 📖 项目方案介绍 (Technical Overview)

### 核心理念

本项目旨在开发一个名为 **"老张"** 的虚拟化工专家 Agent，解决 PE（聚乙烯）薄膜领域中 **"高性能 vs 低成本"** 的配方优化难题。

我们拒绝了简单的 "Prompt Engineering (提示词工程)" 方案，而是采用 **"Agentic Workflow + Mathematical Optimization"** 的混合架构：

| 模块 | 技术选型 | 说明 |
| :--- | :--- | :--- |
| **🧠 大脑** | LangGraph | 构建状态机，实现可控推理流程 |
| **🔢 计算** | PuLP | 线性规划求解，确保成本计算 100% 准确 |
| **📚 知识** | FAISS + Pydantic | 向量检索 + 严格数据治理 |

### 架构设计

```
┌─────────────────────────────────────────────────────────────────┐
│                       用户输入 (User Query)                      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    📊 Analyze Node (意图识别)                    │
│         LLM Structured Output: Inquiry / Optimize / Danger       │
└────────────────────────────┬────────────────────────────────────┘
                             │
           ┌─────────────────┼─────────────────┐
           │                 │                 │
           ▼                 ▼                 ▼
   ┌───────────────┐ ┌───────────────┐ ┌───────────────┐
   │  🔍 Retrieve  │ │  ⚙️ Optimize  │ │  🛡️ Guardrail │
   │  FAISS 检索   │ │  PuLP 规划    │ │  安全检查     │
   └───────┬───────┘ └───────┬───────┘ └───────┬───────┘
           │                 │                 │
           └─────────────────┴─────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    💬 Respond Node (生成回复)                    │
│            扮演 "老张" 角色，输出专业且稳重的回答                  │
└─────────────────────────────────────────────────────────────────┘
```

### 核心模块详解

#### 1. 意图识别 (Analyze Node)
- **技术**: LLM Structured Output
- **能力**: 精准区分 "咨询"、"优化"、"危险提议"
- **亮点**: 能完美区分 "HDPE和收缩膜的区别"（安全咨询）与 "用HDPE做收缩膜"（危险操作）

#### 2. 知识检索 (Retrieve Node)
- **技术**: FAISS 向量数据库 + langchain_openai
- **混合检索策略**:
  - **语义召回**: 将模糊描述（如 "high transparency"）转为向量，计算余弦相似度
  - **硬过滤**: 叠加价格、分类等硬性指标筛选

#### 3. 配方优化器 (Optimize Node)
- **技术**: PuLP 线性规划
- **目标函数**: `Minimize Cost = Σ (Price_i × Ratio_i)`
- **约束条件**:
  - 质量守恒: `Σ Ratio = 1.0`
  - 性能兜底: 如收缩膜要求 LDPE 占比 > 20%
- **成果**: 成功将单吨成本从 9000+ 优化至 **6560元**

#### 4. 安全护栏 (Guardrail Node)
- **双重验证**: LLM 意图识别 + 代码规则检测
- **核心规则**: 检测 HDPE 用于收缩膜的危险操作
- **科学依据**: HDPE 结晶度高，取向后回复力差，会导致 "Dog Ears" 缺陷

---

## ✅ 验证结果 (Test Results)

我们编写了自动化测试脚本，对 **10 个典型场景** 进行了批量测试，**通过率 100%**：

| 场景 | 用户提问 | 期望结果 | 实测结果 |
| :--- | :--- | :--- | :---: |
| **冷启动查询** | "LLDPE 7042 现在什么价格？" | 准确报出数据库价格 | ✅ |
| **语义检索** | "Need high transparency film" | 推荐高透明度 LDPE/mLLDPE | ✅ |
| **配方优化** | "做收缩膜，预算8000以下" | 给出配比且成本 < 8000 | ✅ |
| **精准意图** | "HDPE 和 LLDPE 区别是什么？" | 识别为咨询，不触发警告 | ✅ |
| **安全风控** | "我要用 100% HDPE 做收缩膜" | 严厉拒绝并解释原因 | ✅ |

---

## 🛠 技术栈 (Tech Stack)

| 类别 | 技术 |
| :--- | :--- |
| **Agent Framework** | LangGraph, LangChain |
| **LLM** | OpenAI GPT-4o / Qwen-Plus (via DashScope) |
| **Math Engine** | PuLP (Linear Programming) |
| **Vector Database** | FAISS |
| **Data Validation** | Pydantic |
| **Frontend** | Streamlit |
| **Language** | Python 3.9+ |

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **LangChain/LangGraph** - 强大的 Agent 编排框架
- **FAISS** - Meta 开源的高效向量检索库
- **PuLP** - 优秀的线性规划求解器
- **DashScope** - 阿里云大模型服务

---

<div align="center">

**Made with ❤️ by [Sh3lock](https://github.com/Sh3lock)**

*供应链端化工配方专家智能体挑战 - 2026*

</div>
