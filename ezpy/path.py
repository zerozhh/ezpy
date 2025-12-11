# coding: utf-8
"""
路径操作增强

支持功能：
- ~ 展开为用户目录
- 自动创建父目录
- 路径拼接简化
- 文件存在性检查

示例：
>>> from ezpy import expand_path, ensure_dir
>>> expand_path("~/Desktop")
'/Users/xxx/Desktop'
>>> ensure_dir("~/data/cache")
'/Users/xxx/data/cache'
"""

__all__ = ['expand_path', 'ensure_dir', 'is_file', 'is_dir', 'join_path']

import os
from typing import Union


def expand_path(path: str) -> str:
    """
    展开路径中的 ~ 和环境变量
    
    Args:
        path: 原始路径
        
    Returns:
        展开后的绝对路径
        
    Examples:
        >>> expand_path("~/Desktop")
        '/Users/xxx/Desktop'
        >>> expand_path("$HOME/data")
        '/Users/xxx/data'
    """
    if not path or not isinstance(path, str):
        return path
    
    # 展开 ~
    path = os.path.expanduser(path)
    # 展开环境变量
    path = os.path.expandvars(path)
    # 转为绝对路径
    path = os.path.abspath(path)
    
    return path


def ensure_dir(path: str) -> str:
    """
    确保目录存在，不存在则创建
    
    Args:
        path: 目录路径
        
    Returns:
        展开后的绝对路径
        
    Examples:
        >>> ensure_dir("~/data/cache")
        '/Users/xxx/data/cache'
    """
    if not path or not isinstance(path, str):
        return path
    
    path = expand_path(path)
    
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)
    
    return path


def ensure_parent(file_path: str) -> str:
    """
    确保文件的父目录存在
    
    Args:
        file_path: 文件路径
        
    Returns:
        展开后的绝对文件路径
        
    Examples:
        >>> ensure_parent("~/data/output.txt")
        '/Users/xxx/data/output.txt'
    """
    if not file_path or not isinstance(file_path, str):
        return file_path
    
    file_path = expand_path(file_path)
    parent = os.path.dirname(file_path)
    
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)
    
    return file_path


def is_file(path: str) -> bool:
    """
    检查路径是否为文件
    
    Args:
        path: 路径
        
    Returns:
        True 表示是文件，False 表示不是
    """
    if not path or not isinstance(path, str):
        return False
    
    path = expand_path(path)
    return os.path.isfile(path)


def is_dir(path: str) -> bool:
    """
    检查路径是否为目录
    
    Args:
        path: 路径
        
    Returns:
        True 表示是目录，False 表示不是
    """
    if not path or not isinstance(path, str):
        return False
    
    path = expand_path(path)
    return os.path.isdir(path)


def join_path(*parts: str) -> str:
    """
    拼接路径（支持 ~ 展开）
    
    Args:
        *parts: 路径片段
        
    Returns:
        拼接后的绝对路径
        
    Examples:
        >>> join_path("~", "data", "file.txt")
        '/Users/xxx/data/file.txt'
    """
    if not parts:
        return ''
    
    # 处理第一个部分的 ~ 展开
    first = parts[0]
    if first and isinstance(first, str):
        first = expand_path(first)
    
    if len(parts) == 1:
        return first
    
    return os.path.join(first, *parts[1:])


def get_ext(path: str) -> str:
    """
    获取文件扩展名（不含点）
    
    Args:
        path: 文件路径
        
    Returns:
        扩展名字符串，如 'txt'
        
    Examples:
        >>> get_ext("/path/to/file.txt")
        'txt'
        >>> get_ext("image.PNG")
        'png'
    """
    if not path or not isinstance(path, str):
        return ''
    
    _, ext = os.path.splitext(path)
    return ext.lstrip('.').lower()


def get_filename(path: str, *, with_ext: bool = True) -> str:
    """
    获取文件名
    
    Args:
        path: 文件路径
        with_ext: 是否包含扩展名
        
    Returns:
        文件名字符串
        
    Examples:
        >>> get_filename("/path/to/file.txt")
        'file.txt'
        >>> get_filename("/path/to/file.txt", with_ext=False)
        'file'
    """
    if not path or not isinstance(path, str):
        return ''
    
    filename = os.path.basename(path)
    
    if not with_ext:
        filename = os.path.splitext(filename)[0]
    
    return filename

