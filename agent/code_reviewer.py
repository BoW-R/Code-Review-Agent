"""
代码审查智能体
使用 LangChain 构建的代码审查助手
"""

import os
from typing import List, Dict, Optional
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.tools import Tool
from langchain_core.messages import HumanMessage, AIMessage

from .tools import CodeAnalysisTools


class CodeReviewerAgent:
    """代码审查智能体"""
    
    def __init__(self, model_name: str = None, temperature: float = None):
        """
        初始化代码审查智能体
        
        Args:
            model_name: 使用的模型名称（默认从环境变量读取）
            temperature: 模型温度参数（默认从环境变量读取或使用0.3）
        """
        # 从环境变量读取配置
        api_base = os.getenv('OPENAI_API_BASE', 'https://api.openai.com/v1')
        api_key = os.getenv('OPENAI_API_KEY', '')
        model = model_name or os.getenv('MODEL_NAME', 'gpt-3.5-turbo')
        temp = temperature if temperature is not None else float(os.getenv('TEMPERATURE', '0.3'))
        max_tokens = int(os.getenv('MAX_TOKENS', '2000'))
        
        # 创建 LLM 实例
        self.llm = ChatOpenAI(
            model=model,
            temperature=temp,
            base_url=api_base,
            api_key=api_key,
            model_kwargs={"max_tokens": max_tokens}
        )
        self.tools = self._create_tools()
        self.agent = self._create_agent()
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            max_iterations=5
        )
    
    def _create_tools(self) -> List[Tool]:
        """创建工具列表"""
        tools = [
            Tool(
                name="read_file",
                func=CodeAnalysisTools.read_file,
                description="读取文件内容。输入：文件路径（字符串）。返回：文件内容。"
            ),
            Tool(
                name="get_file_info",
                func=CodeAnalysisTools.get_file_info,
                description="获取文件基本信息（路径、大小、行数等）。输入：文件路径（字符串）。返回：文件信息字典。"
            ),
            Tool(
                name="parse_python_code",
                func=CodeAnalysisTools.parse_python_code,
                description="解析Python代码结构，提取函数、类、导入等信息。输入：Python代码字符串。返回：代码结构字典。"
            ),
            Tool(
                name="count_code_metrics",
                func=CodeAnalysisTools.count_code_metrics,
                description="统计代码指标（行数、注释率、平均行长度等）。输入：代码字符串。返回：代码指标字典。"
            ),
        ]
        return tools
    
    def _create_agent(self):
        """创建智能体"""
        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一个专业的代码审查助手。你的任务是：

1. 仔细分析代码，识别以下问题：
   - 语法错误和潜在的运行时错误
   - 代码风格问题（命名、格式、注释）
   - 性能问题（低效算法、不必要的循环）
   - 安全问题（SQL注入、XSS、硬编码密钥等）
   - 代码重复和可维护性问题
   - 缺少错误处理
   - 文档和注释不足

2. 对每个问题，提供：
   - 问题描述
   - 严重程度（错误/警告/建议）
   - 具体位置（行号）
   - 改进建议和示例代码

3. 给出整体评价和改进建议

4. 使用提供的工具来读取和分析代码文件

请用中文回复，结构清晰，易于理解。"""),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        agent = create_openai_tools_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        return agent
    
    def review_file(self, file_path: str) -> str:
        """
        审查单个文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            审查结果字符串
        """
        if not os.path.exists(file_path):
            return f"错误：文件不存在 - {file_path}"
        
        # 获取文件信息
        file_info = CodeAnalysisTools.get_file_info(file_path)
        file_content = CodeAnalysisTools.read_file(file_path)
        
        # 构建审查提示
        prompt = f"""请审查以下代码文件：

文件信息：
- 路径：{file_info.get('path', file_path)}
- 文件名：{file_info.get('name', '')}
- 行数：{file_info.get('lines', 0)}
- 大小：{file_info.get('size', 0)} 字节

代码内容：
```{file_info.get('extension', '')}
{file_content}
```

请进行全面的代码审查，包括：
1. 代码质量和风格
2. 潜在的错误和bug
3. 性能优化建议
4. 安全性问题
5. 可维护性改进

请使用工具获取更详细的代码分析信息。"""
        
        try:
            result = self.agent_executor.invoke({
                "input": prompt,
                "chat_history": []
            })
            return result.get("output", "审查完成，但未返回结果")
        except Exception as e:
            return f"审查过程中出现错误：{str(e)}"
    
    def review_directory(self, directory: str, extensions: List[str] = None) -> Dict[str, str]:
        """
        审查目录中的所有文件
        
        Args:
            directory: 目录路径
            extensions: 文件扩展名列表
            
        Returns:
            每个文件的审查结果字典
        """
        if extensions is None:
            extensions = ['.py', '.js', '.java', '.cpp', '.c']
        
        files = CodeAnalysisTools.find_files(directory, extensions)
        results = {}
        
        print(f"找到 {len(files)} 个文件，开始审查...")
        
        for i, file_path in enumerate(files, 1):
            print(f"\n[{i}/{len(files)}] 正在审查: {file_path}")
            results[file_path] = self.review_file(file_path)
        
        return results
    
    def interactive_review(self):
        """交互式审查模式"""
        print("=" * 60)
        print("代码审查智能体 - 交互式模式")
        print("=" * 60)
        print("输入文件路径或目录路径进行审查")
        print("输入 'quit' 或 'exit' 退出")
        print("=" * 60)
        
        while True:
            try:
                user_input = input("\n> ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("再见！")
                    break
                
                if not user_input:
                    continue
                
                if os.path.isfile(user_input):
                    print("\n开始审查文件...")
                    result = self.review_file(user_input)
                    print("\n" + "=" * 60)
                    print("审查结果：")
                    print("=" * 60)
                    print(result)
                elif os.path.isdir(user_input):
                    print("\n开始审查目录...")
                    results = self.review_directory(user_input)
                    print("\n" + "=" * 60)
                    print("审查完成！")
                    print("=" * 60)
                    for file_path, result in results.items():
                        print(f"\n文件: {file_path}")
                        print("-" * 60)
                        print(result[:500] + "..." if len(result) > 500 else result)
                else:
                    print(f"错误：路径不存在 - {user_input}")
            
            except KeyboardInterrupt:
                print("\n\n再见！")
                break
            except Exception as e:
                print(f"错误：{str(e)}")
