# coding: utf-8
"""
超宽容 JSON 加载

支持格式：
- 单引号字符串
- 尾随逗号
- 注释（// 和 /* */）
- 无引号键名
- Python 风格布尔值（True/False）
- None → null

示例：
>>> from ezpy import loads_json
>>> loads_json("{'name': 'test', 'value': 123,}")
{'name': 'test', 'value': 123}
>>> loads_json("// comment\n{key: 'value'}")
{'key': 'value'}
"""

__all__ = ['loads_json', 'dumps_json']

import re
import json
from typing import Any

# 移除单行注释
_LINE_COMMENT = re.compile(r'//[^\n]*')
# 移除多行注释
_BLOCK_COMMENT = re.compile(r'/\*.*?\*/', re.DOTALL)
# 尾随逗号（在 ] 或 } 之前）
_TRAILING_COMMA = re.compile(r',\s*([}\]])')
# 无引号键名
_UNQUOTED_KEY = re.compile(r'([{,]\s*)([a-zA-Z_][a-zA-Z0-9_]*)\s*:')
# 单引号字符串
_SINGLE_QUOTE = re.compile(r"'([^'\\]*(?:\\.[^'\\]*)*)'")


def loads_json(text: str, *, strict: bool = False) -> Any:
    """
    宽容模式加载 JSON
    
    Args:
        text: JSON 字符串（支持宽松格式）
        strict: 严格模式，True 时使用标准 json.loads
        
    Returns:
        解析后的 Python 对象
        
    Examples:
        >>> loads_json("{'name': 'test'}")
        {'name': 'test'}
        >>> loads_json("{name: 'test', value: 123,}")
        {'name': 'test', 'value': 123}
    """
    if not text or not isinstance(text, str):
        return text
    
    text = text.strip()
    if not text:
        return text
    
    # 严格模式直接使用标准库
    if strict:
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return text
    
    # 宽容模式预处理
    try:
        processed = _preprocess_json(text)
        return json.loads(processed)
    except (json.JSONDecodeError, ValueError):
        # 尝试 eval（安全限制）
        try:
            return _safe_eval(text)
        except Exception:
            return text


def _preprocess_json(text: str) -> str:
    """预处理 JSON 文本"""
    # 1. 移除注释
    text = _LINE_COMMENT.sub('', text)
    text = _BLOCK_COMMENT.sub('', text)
    
    # 2. Python 布尔值转换
    text = text.replace('True', 'true').replace('False', 'false')
    text = text.replace('None', 'null')
    
    # 3. 单引号转双引号（简单处理）
    def _replace_single_quote(match: re.Match) -> str:
        content = match.group(1)
        # 处理内部的双引号
        content = content.replace('\\"', '__ESCAPED_DOUBLE__')
        content = content.replace('"', '\\"')
        content = content.replace('__ESCAPED_DOUBLE__', '\\"')
        # 处理单引号转义
        content = content.replace("\\'", "'")
        return f'"{content}"'
    
    text = _SINGLE_QUOTE.sub(_replace_single_quote, text)
    
    # 4. 无引号键名加引号
    def _quote_key(match: re.Match) -> str:
        prefix = match.group(1)
        key = match.group(2)
        return f'{prefix}"{key}":'
    
    text = _UNQUOTED_KEY.sub(_quote_key, text)
    
    # 5. 移除尾随逗号
    text = _TRAILING_COMMA.sub(r'\1', text)
    
    return text


def _safe_eval(text: str) -> Any:
    """安全的 eval（仅允许字面量）"""
    import ast
    
    # 只允许安全的字面量
    try:
        node = ast.parse(text, mode='eval')
        # 检查是否只包含字面量
        for child in ast.walk(node):
            if isinstance(child, (ast.Call, ast.Name, ast.Attribute)):
                # Name 只允许 True, False, None
                if isinstance(child, ast.Name) and child.id not in ('True', 'False', 'None'):
                    raise ValueError("Unsafe expression")
                elif isinstance(child, (ast.Call, ast.Attribute)):
                    raise ValueError("Unsafe expression")
        
        return ast.literal_eval(text)
    except (ValueError, SyntaxError):
        raise


def dumps_json(obj: Any, *, indent: int = None, ensure_ascii: bool = False) -> str:
    """
    对象转 JSON 字符串
    
    Args:
        obj: Python 对象
        indent: 缩进空格数，None 表示紧凑格式
        ensure_ascii: 是否转义非 ASCII 字符
        
    Returns:
        JSON 字符串
        
    Examples:
        >>> dumps_json({'name': '测试'})
        '{"name": "测试"}'
    """
    try:
        return json.dumps(obj, indent=indent, ensure_ascii=ensure_ascii)
    except (TypeError, ValueError):
        return str(obj)

