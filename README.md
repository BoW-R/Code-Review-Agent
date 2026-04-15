# 代码审查智能体 (Code Review Agent)

一个基于 LangChain 的智能代码审查助手，可以自动分析代码质量、发现潜在问题并提供改进建议。

## 功能特性

- 📝 **自动代码审查**：分析代码文件，识别潜在问题
- 🔍 **多文件支持**：可以审查整个项目目录
- 💡 **智能建议**：提供代码优化和改进建议
- 🎯 **问题分类**：按严重程度分类问题（错误、警告、建议）
- 🔧 **工具集成**：支持多种代码分析工具

## 技术栈

- **LangChain**: 智能体框架
- **OpenAI API** (或兼容的本地模型): LLM 推理
- **Python 3.8+**: 运行环境

## 安装

1. 克隆或下载项目到本地

2. 安装依赖：
```bash
pip install -r requirements.txt
```

3. 配置环境变量：
```bash
# 复制示例文件
cp env.example .env

# 编辑 .env 文件，填入你的 API 密钥
# OPENAI_API_KEY=your_api_key_here
# 或者使用本地模型（如 Ollama）
# OPENAI_API_BASE=http://localhost:11434/v1
# OPENAI_API_KEY=ollama
# MODEL_NAME=qwen2.5:7b-instruct-q4_K_M
```

## 使用方法

### 基本用法

审查单个文件：
```bash
python main.py --file path/to/your/code.py
```

审查整个目录：
```bash
python main.py --dir path/to/your/project
```

交互式模式：
```bash
python main.py --interactive
```

### 示例

```bash
# 审查当前目录下的 Python 文件
python main.py --dir . --extensions py

# 审查特定文件并保存报告
python main.py --file train.py --output report.md
```

## 项目结构

```
agent/
├── main.py                 # 主程序入口
├── agent/
│   ├── __init__.py
│   ├── code_reviewer.py   # 代码审查智能体
│   └── tools.py           # 工具定义
├── requirements.txt       # 依赖包
├── env.example           # 环境变量示例（不含真实密钥）
└── README.md             # 说明文档
```

## 配置选项

- `--file`: 指定要审查的文件路径
- `--dir`: 指定要审查的目录路径
- `--extensions`: 指定文件扩展名（默认：py, js, java, cpp）
- `--output`: 指定输出报告文件路径
- `--interactive`: 启用交互式模式
- `--model`: 指定使用的模型（默认：gpt-3.5-turbo）

## 使用本地模型（Ollama）

如果你想使用本地模型（如 Llama、Qwen 等），可以：

1. 安装 Ollama: https://ollama.ai
2. 下载模型（示例）: `ollama pull qwen2.5:7b-instruct-q4_K_M`
3. 在 `.env` 中配置：
```
OPENAI_API_BASE=http://localhost:11434/v1
OPENAI_API_KEY=ollama
MODEL_NAME=qwen2.5:7b-instruct-q4_K_M
```

## 许可证

MIT License
