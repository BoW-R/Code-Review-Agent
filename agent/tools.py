"""
代码分析工具模块
提供文件读取、代码解析等工具
"""

import os
import ast
from typing import List, Dict, Optional
from pathlib import Path


class CodeAnalysisTools:
    """代码分析工具集合"""
    
    @staticmethod
    def read_file(file_path: str) -> str:
        """
        读取文件内容
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件内容字符串
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"Error reading file: {str(e)}"
    
    @staticmethod
    def get_file_info(file_path: str) -> Dict:
        """
        获取文件基本信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            包含文件信息的字典
        """
        path = Path(file_path)
        try:
            stat = path.stat()
            return {
                "path": str(path.absolute()),
                "name": path.name,
                "size": stat.st_size,
                "extension": path.suffix,
                "lines": len(CodeAnalysisTools.read_file(file_path).split('\n'))
            }
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def find_files(directory: str, extensions: List[str] = None) -> List[str]:
        """
        在目录中查找指定扩展名的文件
        
        Args:
            directory: 目录路径
            extensions: 文件扩展名列表（如 ['.py', '.js']）
            
        Returns:
            文件路径列表
        """
        if extensions is None:
            extensions = ['.py', '.js', '.java', '.cpp', '.c']
        
        files = []
        directory_path = Path(directory)
        
        if not directory_path.exists():
            return files
        
        for ext in extensions:
            files.extend(directory_path.rglob(f'*{ext}'))
        
        return [str(f) for f in files]
    
    @staticmethod
    def parse_python_code(code: str) -> Dict:
        """
        解析 Python 代码，提取结构信息
        
        Args:
            code: Python 代码字符串
            
        Returns:
            包含代码结构的字典
        """
        try:
            tree = ast.parse(code)
            functions = []
            classes = []
            imports = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append({
                        "name": node.name,
                        "line": node.lineno,
                        "args": len(node.args.args)
                    })
                elif isinstance(node, ast.ClassDef):
                    classes.append({
                        "name": node.name,
                        "line": node.lineno
                    })
                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    if isinstance(node, ast.Import):
                        imports.extend([alias.name for alias in node.names])
                    else:
                        imports.append(node.module or "")
            
            return {
                "functions": functions,
                "classes": classes,
                "imports": imports,
                "valid": True
            }
        except SyntaxError as e:
            return {
                "valid": False,
                "error": f"Syntax error at line {e.lineno}: {e.msg}"
            }
        except Exception as e:
            return {
                "valid": False,
                "error": str(e)
            }
    
    @staticmethod
    def count_code_metrics(code: str) -> Dict:
        """
        统计代码指标
        
        Args:
            code: 代码字符串
            
        Returns:
            包含代码指标的字典
        """
        lines = code.split('\n')
        total_lines = len(lines)
        empty_lines = sum(1 for line in lines if not line.strip())
        comment_lines = sum(1 for line in lines if line.strip().startswith('#'))
        code_lines = total_lines - empty_lines - comment_lines
        
        # 计算平均行长度
        non_empty_lines = [len(line) for line in lines if line.strip()]
        avg_line_length = sum(non_empty_lines) / len(non_empty_lines) if non_empty_lines else 0
        
        return {
            "total_lines": total_lines,
            "code_lines": code_lines,
            "empty_lines": empty_lines,
            "comment_lines": comment_lines,
            "avg_line_length": round(avg_line_length, 2),
            "comment_ratio": round(comment_lines / total_lines * 100, 2) if total_lines > 0 else 0
        }
