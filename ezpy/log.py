# coding: utf-8
"""
一行搞定彩色日志

支持功能：
- 彩色输出（终端自动检测）
- 多级别日志
- 简洁格式

示例：
>>> from ezpy import get_logger
>>> log = get_logger("myapp")
>>> log.info("启动成功")
2025-12-11 10:30:00 | INFO | myapp | 启动成功
"""

__all__ = ['get_logger', 'ColorLogger']

import sys
import os
from datetime import datetime
from typing import Optional, TextIO

# ANSI 颜色码
_COLORS = {
    'reset': '\033[0m',
    'bold': '\033[1m',
    'black': '\033[30m',
    'red': '\033[31m',
    'green': '\033[32m',
    'yellow': '\033[33m',
    'blue': '\033[34m',
    'magenta': '\033[35m',
    'cyan': '\033[36m',
    'white': '\033[37m',
    'bright_red': '\033[91m',
    'bright_green': '\033[92m',
    'bright_yellow': '\033[93m',
    'bright_blue': '\033[94m',
}

# 日志级别
_LEVELS = {
    'DEBUG': 10,
    'INFO': 20,
    'WARNING': 30,
    'WARN': 30,
    'ERROR': 40,
    'CRITICAL': 50,
}

# 级别对应颜色
_LEVEL_COLORS = {
    'DEBUG': 'cyan',
    'INFO': 'green',
    'WARNING': 'yellow',
    'WARN': 'yellow',
    'ERROR': 'red',
    'CRITICAL': 'bright_red',
}


def _supports_color(stream: TextIO) -> bool:
    """检测是否支持彩色输出"""
    # 强制颜色
    if os.getenv('FORCE_COLOR'):
        return True
    # 禁用颜色
    if os.getenv('NO_COLOR'):
        return False
    # 检查是否是终端
    if not hasattr(stream, 'isatty'):
        return False
    if not stream.isatty():
        return False
    # Windows 特殊处理
    if sys.platform == 'win32':
        return os.getenv('ANSICON') is not None or 'WT_SESSION' in os.environ
    return True


class ColorLogger:
    """彩色日志器"""
    
    def __init__(
        self,
        name: str = 'root',
        *,
        level: str = 'DEBUG',
        stream: TextIO = None,
        color: bool = None,
        fmt: str = '{time} | {level} | {name} | {message}',
        time_fmt: str = '%Y-%m-%d %H:%M:%S',
    ):
        """
        初始化日志器
        
        Args:
            name: 日志器名称
            level: 最低日志级别
            stream: 输出流，默认 stderr
            color: 是否彩色，None 表示自动检测
            fmt: 日志格式
            time_fmt: 时间格式
        """
        self.name = name
        self.level = _LEVELS.get(level.upper(), 10)
        self.stream = stream or sys.stderr
        self.color = color if color is not None else _supports_color(self.stream)
        self.fmt = fmt
        self.time_fmt = time_fmt
    
    def _colorize(self, text: str, color: str) -> str:
        """添加颜色"""
        if not self.color:
            return text
        return f"{_COLORS.get(color, '')}{text}{_COLORS['reset']}"
    
    def _format(self, level: str, message: str) -> str:
        """格式化日志"""
        now = datetime.now().strftime(self.time_fmt)
        
        level_colored = self._colorize(f'{level:8}', _LEVEL_COLORS.get(level, 'white'))
        
        return self.fmt.format(
            time=now,
            level=level_colored if self.color else f'{level:8}',
            name=self.name,
            message=message,
        )
    
    def _log(self, level: str, message: str, *args) -> None:
        """输出日志"""
        if _LEVELS.get(level, 0) < self.level:
            return
        
        # 格式化消息
        if args:
            try:
                message = message % args
            except (TypeError, ValueError):
                message = f'{message} {args}'
        
        line = self._format(level, message)
        self.stream.write(line + '\n')
        self.stream.flush()
    
    def debug(self, message: str, *args) -> None:
        """调试日志"""
        self._log('DEBUG', message, *args)
    
    def info(self, message: str, *args) -> None:
        """信息日志"""
        self._log('INFO', message, *args)
    
    def warning(self, message: str, *args) -> None:
        """警告日志"""
        self._log('WARNING', message, *args)
    
    def warn(self, message: str, *args) -> None:
        """警告日志（别名）"""
        self._log('WARN', message, *args)
    
    def error(self, message: str, *args) -> None:
        """错误日志"""
        self._log('ERROR', message, *args)
    
    def critical(self, message: str, *args) -> None:
        """严重错误日志"""
        self._log('CRITICAL', message, *args)
    
    def set_level(self, level: str) -> None:
        """设置日志级别"""
        self.level = _LEVELS.get(level.upper(), 10)


# 全局日志器缓存
_loggers: dict = {}


def get_logger(
    name: str = 'root',
    *,
    level: str = 'DEBUG',
    color: bool = None,
) -> ColorLogger:
    """
    获取日志器（相同名称返回同一实例）
    
    Args:
        name: 日志器名称
        level: 最低日志级别
        color: 是否彩色输出
        
    Returns:
        ColorLogger 实例
        
    Examples:
        >>> log = get_logger("myapp")
        >>> log.info("启动成功")
        >>> log.error("发生错误: %s", "连接超时")
    """
    if name not in _loggers:
        _loggers[name] = ColorLogger(name, level=level, color=color)
    return _loggers[name]

