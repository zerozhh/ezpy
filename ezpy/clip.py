# coding: utf-8
"""
剪贴板读写（跨平台）

支持：
• macOS (pbcopy/pbpaste)
• Linux (xclip/xsel)
• Windows (clip)

示例：
>>> from ezpy import clipboard
>>> clipboard("hello")  # 写入
>>> clipboard()         # 读取
'hello'
"""

from __future__ import annotations

__all__ = ['clipboard', 'copy', 'paste']

import subprocess
import sys
from typing import Optional


def _get_copy_cmd() -> list:
    """获取复制命令"""
    if sys.platform == 'darwin':
        return ['pbcopy']
    elif sys.platform == 'win32':
        return ['clip']
    else:
        # Linux: 优先 xclip，其次 xsel
        return ['xclip', '-selection', 'clipboard']


def _get_paste_cmd() -> list:
    """获取粘贴命令"""
    if sys.platform == 'darwin':
        return ['pbpaste']
    elif sys.platform == 'win32':
        return ['powershell', '-command', 'Get-Clipboard']
    else:
        return ['xclip', '-selection', 'clipboard', '-o']


def copy(text: str, *, encoding: str = 'utf-8') -> bool:
    """
    复制文本到剪贴板

    参数
    ----
    text : str
        要复制的文本
    encoding : str, optional
        编码，默认 UTF-8

    返回
    ----
    bool
        是否成功
    """
    if text is None:
        text = ''
    
    if not isinstance(text, str):
        text = str(text)
    
    try:
        cmd = _get_copy_cmd()
        process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        process.communicate(input=text.encode(encoding))
        return process.returncode == 0
    except (FileNotFoundError, OSError):
        return False


def paste(*, encoding: str = 'utf-8') -> str:
    """
    从剪贴板读取文本

    参数
    ----
    encoding : str, optional
        编码，默认 UTF-8

    返回
    ----
    str
        剪贴板内容，失败返回空字符串
    """
    try:
        cmd = _get_paste_cmd()
        result = subprocess.run(
            cmd,
            capture_output=True,
            timeout=5,
        )
        if result.returncode == 0:
            return result.stdout.decode(encoding, errors='replace').strip()
        return ''
    except (FileNotFoundError, OSError, subprocess.TimeoutExpired):
        return ''


def clipboard(text: Optional[str] = None, *, encoding: str = 'utf-8') -> Optional[str]:
    """
    剪贴板读写（二合一）

    参数
    ----
    text : str, optional
        要写入的文本，None 表示读取
    encoding : str, optional
        编码，默认 UTF-8

    返回
    ----
    str or None
        读取时返回内容，写入时返回 None

    示例
    ----
    >>> clipboard("hello")  # 写入剪贴板
    >>> clipboard()         # 读取剪贴板
    'hello'
    """
    if text is None:
        return paste(encoding=encoding)
    else:
        copy(text, encoding=encoding)
        return None

