# coding: utf-8
"""
文件读写一行搞定

支持：
• 自动处理编码（UTF-8 优先）
• 自动创建父目录
• 支持追加模式
• 临时文件创建

示例：
>>> from ezpy import read, write, append
>>> write("~/test.txt", "hello")
>>> read("~/test.txt")
'hello'
>>> append("~/test.txt", "\\nworld")
"""

from __future__ import annotations

__all__ = ['read', 'write', 'append', 'temp_file', 'exists', 'remove']

import os
import tempfile as _tempfile
from typing import Optional, Union


def read(path: str, *, encoding: str = 'utf-8', default: str = None) -> str:
    """
    读取文件内容

    参数
    ----
    path : str
        文件路径，支持 ~ 展开
    encoding : str, optional
        编码格式，默认 UTF-8
    default : str, optional
        文件不存在时返回的默认值，默认 None

    返回
    ----
    str
        文件内容，或默认值
    """
    if not path or not isinstance(path, str):
        return default
    
    path = os.path.expanduser(path)
    path = os.path.expandvars(path)
    path = os.path.abspath(path)
    
    if not os.path.isfile(path):
        return default
    
    try:
        with open(path, 'r', encoding=encoding) as f:
            return f.read()
    except (IOError, OSError, UnicodeDecodeError):
        return default


def write(path: str, content: str, *, encoding: str = 'utf-8', mkdir: bool = True) -> bool:
    """
    写入文件内容（覆盖模式）

    参数
    ----
    path : str
        文件路径，支持 ~ 展开
    content : str
        要写入的内容
    encoding : str, optional
        编码格式，默认 UTF-8
    mkdir : bool, optional
        是否自动创建父目录，默认 True

    返回
    ----
    bool
        写入是否成功
    """
    if not path or not isinstance(path, str):
        return False
    
    path = os.path.expanduser(path)
    path = os.path.expandvars(path)
    path = os.path.abspath(path)
    
    if mkdir:
        parent = os.path.dirname(path)
        if parent and not os.path.exists(parent):
            try:
                os.makedirs(parent, exist_ok=True)
            except OSError:
                return False
    
    try:
        with open(path, 'w', encoding=encoding) as f:
            f.write(content if content else '')
        return True
    except (IOError, OSError):
        return False


def append(path: str, content: str, *, encoding: str = 'utf-8', mkdir: bool = True) -> bool:
    """
    追加内容到文件

    参数
    ----
    path : str
        文件路径，支持 ~ 展开
    content : str
        要追加的内容
    encoding : str, optional
        编码格式，默认 UTF-8
    mkdir : bool, optional
        是否自动创建父目录，默认 True

    返回
    ----
    bool
        写入是否成功
    """
    if not path or not isinstance(path, str):
        return False
    
    path = os.path.expanduser(path)
    path = os.path.expandvars(path)
    path = os.path.abspath(path)
    
    if mkdir:
        parent = os.path.dirname(path)
        if parent and not os.path.exists(parent):
            try:
                os.makedirs(parent, exist_ok=True)
            except OSError:
                return False
    
    try:
        with open(path, 'a', encoding=encoding) as f:
            f.write(content if content else '')
        return True
    except (IOError, OSError):
        return False


def temp_file(
    content: str = '',
    *,
    suffix: str = '.txt',
    prefix: str = 'ezpy_',
    encoding: str = 'utf-8',
    delete: bool = False,
) -> str:
    """
    创建临时文件并返回路径

    参数
    ----
    content : str, optional
        初始内容
    suffix : str, optional
        文件后缀，默认 .txt
    prefix : str, optional
        文件前缀，默认 ezpy_
    encoding : str, optional
        编码格式，默认 UTF-8
    delete : bool, optional
        关闭后是否删除，默认 False

    返回
    ----
    str
        临时文件的绝对路径
    """
    try:
        fd, path = _tempfile.mkstemp(suffix=suffix, prefix=prefix)
        if content:
            os.write(fd, content.encode(encoding))
        os.close(fd)
        return path
    except OSError:
        return ''


def exists(path: str) -> bool:
    """
    检查文件或目录是否存在

    参数
    ----
    path : str
        路径

    返回
    ----
    bool
        是否存在
    """
    if not path or not isinstance(path, str):
        return False
    
    path = os.path.expanduser(path)
    return os.path.exists(path)


def remove(path: str) -> bool:
    """
    删除文件

    参数
    ----
    path : str
        文件路径

    返回
    ----
    bool
        删除是否成功
    """
    if not path or not isinstance(path, str):
        return False
    
    path = os.path.expanduser(path)
    path = os.path.abspath(path)
    
    try:
        if os.path.isfile(path):
            os.remove(path)
            return True
        return False
    except OSError:
        return False

