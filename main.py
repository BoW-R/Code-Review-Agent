"""
代码审查智能体 - 主程序
"""

import os
import argparse
from pathlib import Path
from dotenv import load_dotenv
from colorama import init, Fore, Style

from agent.code_reviewer import CodeReviewerAgent

# 初始化 colorama（Windows 终端颜色支持）
init(autoreset=True)

# 加载环境变量
load_dotenv()


def print_banner():
    """打印欢迎横幅"""
    banner = f"""
{Fore.CYAN}{'=' * 60}
{Fore.CYAN}  代码审查智能体 (Code Review Agent)
{Fore.CYAN}  基于 LangChain 的智能代码审查助手
{Fore.CYAN}{'=' * 60}{Style.RESET_ALL}
"""
    print(banner)


def save_report(results: dict, output_path: str):
    """保存审查报告到文件"""
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# 代码审查报告\n\n")
        f.write("=" * 60 + "\n\n")
        
        for file_path, result in results.items():
            f.write(f"## 文件: {file_path}\n\n")
            f.write(result)
            f.write("\n\n" + "=" * 60 + "\n\n")
    
    print(f"\n{Fore.GREEN}报告已保存到: {output_path}{Style.RESET_ALL}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="代码审查智能体 - 自动分析代码质量并提供改进建议"
    )
    
    parser.add_argument(
        '--file', '-f',
        type=str,
        help='要审查的文件路径'
    )
    
    parser.add_argument(
        '--dir', '-d',
        type=str,
        help='要审查的目录路径'
    )
    
    parser.add_argument(
        '--extensions', '-e',
        nargs='+',
        default=['.py', '.js', '.java', '.cpp', '.c'],
        help='要审查的文件扩展名（默认: .py .js .java .cpp .c）'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='输出报告文件路径'
    )
    
    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='启用交互式模式'
    )
    
    parser.add_argument(
        '--model', '-m',
        type=str,
        default=os.getenv('MODEL_NAME', 'gpt-3.5-turbo'),
        help='使用的模型名称（默认: gpt-3.5-turbo）'
    )
    
    parser.add_argument(
        '--temperature', '-t',
        type=float,
        default=0.3,
        help='模型温度参数（默认: 0.3）'
    )
    
    args = parser.parse_args()
    
    print_banner()
    
    # 检查配置（Ollama 可以使用任意 API_KEY，所以只检查是否配置）
    api_key = os.getenv('OPENAI_API_KEY', '')
    api_base = os.getenv('OPENAI_API_BASE', 'https://api.openai.com/v1')
    model_name = os.getenv('MODEL_NAME', 'gpt-3.5-turbo')
    
    # 如果是 Ollama，API_KEY 可以是 "ollama" 或任意值
    if not api_key and 'localhost' not in api_base:
        print(f"{Fore.RED}错误: 未找到 OPENAI_API_KEY 环境变量{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}请在 .env 文件中配置 API 密钥，或设置环境变量{Style.RESET_ALL}")
        return
    
    # 显示配置信息
    if 'localhost' in api_base:
        print(f"{Fore.GREEN}使用本地模型 (Ollama): {model_name}{Style.RESET_ALL}")
    else:
        print(f"{Fore.GREEN}使用云端模型: {model_name}{Style.RESET_ALL}")
    
    try:
        # 创建智能体
        print(f"{Fore.YELLOW}正在初始化智能体（模型: {args.model}）...{Style.RESET_ALL}\n")
        agent = CodeReviewerAgent(
            model_name=args.model,
            temperature=args.temperature
        )
        
        # 交互式模式
        if args.interactive:
            agent.interactive_review()
            return
        
        # 审查单个文件
        if args.file:
            if not os.path.exists(args.file):
                print(f"{Fore.RED}错误: 文件不存在 - {args.file}{Style.RESET_ALL}")
                return
            
            print(f"{Fore.CYAN}开始审查文件: {args.file}{Style.RESET_ALL}\n")
            result = agent.review_file(args.file)
            
            print(f"\n{Fore.GREEN}{'=' * 60}{Style.RESET_ALL}")
            print(f"{Fore.GREEN}审查结果:{Style.RESET_ALL}")
            print(f"{Fore.GREEN}{'=' * 60}{Style.RESET_ALL}\n")
            print(result)
            
            if args.output:
                save_report({args.file: result}, args.output)
        
        # 审查目录
        elif args.dir:
            if not os.path.exists(args.dir):
                print(f"{Fore.RED}错误: 目录不存在 - {args.dir}{Style.RESET_ALL}")
                return
            
            print(f"{Fore.CYAN}开始审查目录: {args.dir}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}文件扩展名: {', '.join(args.extensions)}{Style.RESET_ALL}\n")
            
            results = agent.review_directory(args.dir, args.extensions)
            
            print(f"\n{Fore.GREEN}{'=' * 60}{Style.RESET_ALL}")
            print(f"{Fore.GREEN}审查完成！共审查 {len(results)} 个文件{Style.RESET_ALL}")
            print(f"{Fore.GREEN}{'=' * 60}{Style.RESET_ALL}\n")
            
            # 显示摘要
            for file_path, result in results.items():
                print(f"{Fore.YELLOW}文件: {file_path}{Style.RESET_ALL}")
                print(f"{result[:200]}...\n" if len(result) > 200 else f"{result}\n")
            
            if args.output:
                save_report(results, args.output)
        
        # 没有指定文件或目录，进入交互式模式
        else:
            print(f"{Fore.YELLOW}未指定文件或目录，进入交互式模式...{Style.RESET_ALL}\n")
            agent.interactive_review()
    
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}用户中断{Style.RESET_ALL}")
    except Exception as e:
        print(f"\n{Fore.RED}错误: {str(e)}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
