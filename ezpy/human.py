# coding: utf-8
"""
人性化显示与解析

支持：
• 字节大小人性化（1024 → 1KB）
• 时间间隔人性化（3600 → 1小时）
• 数字格式化（1234567 → 1,234,567）
• 反向解析

示例：
>>> from ezpy import human_bytes, human_time, human_number
>>> human_bytes(1536)
'1.5 KB'
>>> human_time(3665)
'1小时1分钟'
>>> human_number(1234567)
'1,234,567'
"""

from __future__ import annotations

__all__ = [
    'human_bytes', 'parse_bytes',
    'human_time', 'parse_time',
    'human_number', 'parse_number',
]

import re
from typing import Union, Optional

# 字节单位
_BYTE_UNITS = ['B', 'KB', 'MB', 'GB', 'TB', 'PB', 'EB']
_BYTE_UNITS_LOWER = ['b', 'kb', 'mb', 'gb', 'tb', 'pb', 'eb']

# 时间单位（秒）
_TIME_UNITS = [
    ('年', 365 * 24 * 3600),
    ('个月', 30 * 24 * 3600),
    ('周', 7 * 24 * 3600),
    ('天', 24 * 3600),
    ('小时', 3600),
    ('分钟', 60),
    ('秒', 1),
]

# 时间解析正则
_TIME_PATTERN = re.compile(
    r'(\d+)\s*(年|个?月|周|天|日|小时|时|分钟?|秒钟?|h|m|s|d|w)',
    re.IGNORECASE
)

# 字节解析正则
_BYTES_PATTERN = re.compile(
    r'^([\d.]+)\s*([KMGTPE]?B?)$',
    re.IGNORECASE
)


def human_bytes(size: Union[int, float], *, precision: int = 1, binary: bool = True) -> str:
    """
    字节数转人性化字符串

    参数
    ----
    size : int or float
        字节数
    precision : int
        小数位数
    binary : bool
        使用二进制（1024）还是十进制（1000）

    返回
    ----
    str
        人性化字符串，如 "1.5 KB"
    """
    if size is None:
        return ''
    
    try:
        size = float(size)
    except (ValueError, TypeError):
        return str(size)
    
    if size < 0:
        return '-' + human_bytes(-size, precision=precision, binary=binary)
    
    base = 1024 if binary else 1000
    
    for unit in _BYTE_UNITS[:-1]:
        if abs(size) < base:
            if unit == 'B':
                return f'{int(size)} {unit}'
            return f'{size:.{precision}f} {unit}'
        size /= base
    
    return f'{size:.{precision}f} {_BYTE_UNITS[-1]}'


def parse_bytes(text: str, *, binary: bool = True) -> int:
    """
    人性化字符串转字节数

    参数
    ----
    text : str
        如 "1.5 KB"、"2GB"
    binary : bool
        使用二进制（1024）还是十进制（1000）

    返回
    ----
    int
        字节数，解析失败返回 0
    """
    if not text or not isinstance(text, str):
        return 0
    
    text = text.strip().upper()
    match = _BYTES_PATTERN.match(text)
    
    if not match:
        return 0
    
    value_str, unit = match.groups()
    
    try:
        value = float(value_str)
    except ValueError:
        return 0
    
    base = 1024 if binary else 1000
    
    # 确定单位
    if not unit or unit == 'B':
        multiplier = 1
    elif unit in ('K', 'KB'):
        multiplier = base
    elif unit in ('M', 'MB'):
        multiplier = base ** 2
    elif unit in ('G', 'GB'):
        multiplier = base ** 3
    elif unit in ('T', 'TB'):
        multiplier = base ** 4
    elif unit in ('P', 'PB'):
        multiplier = base ** 5
    elif unit in ('E', 'EB'):
        multiplier = base ** 6
    else:
        multiplier = 1
    
    return int(value * multiplier)


def human_time(seconds: Union[int, float], *, precision: int = 2, short: bool = False) -> str:
    """
    秒数转人性化时间字符串

    参数
    ----
    seconds : int or float
        秒数
    precision : int
        显示几个时间单位
    short : bool
        使用短格式（1h 2m 而不是 1小时2分钟）

    返回
    ----
    str
        人性化字符串，如 "1小时30分钟"
    """
    if seconds is None:
        return ''
    
    try:
        seconds = float(seconds)
    except (ValueError, TypeError):
        return str(seconds)
    
    if seconds < 0:
        return '-' + human_time(-seconds, precision=precision, short=short)
    
    if seconds < 1:
        return '不到1秒' if not short else '<1s'
    
    seconds = int(seconds)
    parts = []
    
    for name, unit_seconds in _TIME_UNITS:
        if seconds >= unit_seconds:
            count = seconds // unit_seconds
            seconds %= unit_seconds
            
            if short:
                # 短格式
                short_name = {'年': 'y', '个月': 'mo', '周': 'w', '天': 'd', 
                             '小时': 'h', '分钟': 'm', '秒': 's'}.get(name, name)
                parts.append(f'{count}{short_name}')
            else:
                parts.append(f'{count}{name}')
            
            if len(parts) >= precision:
                break
    
    return ' '.join(parts) if short else ''.join(parts)


def parse_time(text: str) -> int:
    """
    人性化时间字符串转秒数

    参数
    ----
    text : str
        如 "1小时30分钟"、"2h 30m"、"1天"

    返回
    ----
    int
        秒数，解析失败返回 0
    """
    if not text or not isinstance(text, str):
        return 0
    
    text = text.strip()
    total = 0
    
    # 单位映射
    unit_map = {
        '年': 365 * 24 * 3600,
        '月': 30 * 24 * 3600,
        '个月': 30 * 24 * 3600,
        '周': 7 * 24 * 3600,
        '天': 24 * 3600,
        '日': 24 * 3600,
        '小时': 3600,
        '时': 3600,
        'h': 3600,
        '分钟': 60,
        '分': 60,
        'm': 60,
        '秒钟': 1,
        '秒': 1,
        's': 1,
        'd': 24 * 3600,
        'w': 7 * 24 * 3600,
    }
    
    for match in _TIME_PATTERN.finditer(text):
        value = int(match.group(1))
        unit = match.group(2).lower()
        
        multiplier = unit_map.get(unit, 1)
        total += value * multiplier
    
    return total


def human_number(number: Union[int, float], *, sep: str = ',', precision: int = None) -> str:
    """
    数字格式化（添加千位分隔符）

    参数
    ----
    number : int or float
        数字
    sep : str
        分隔符，默认逗号
    precision : int, optional
        小数位数，默认保持原样

    返回
    ----
    str
        格式化后的数字，如 "1,234,567"
    """
    if number is None:
        return ''
    
    try:
        number = float(number)
    except (ValueError, TypeError):
        return str(number)
    
    # 处理小数部分
    if precision is not None:
        number = round(number, precision)
    
    # 分离整数和小数
    if number == int(number):
        int_part = int(number)
        dec_part = ''
    else:
        str_num = str(number)
        if '.' in str_num:
            int_str, dec_part = str_num.split('.')
            int_part = int(int_str)
            dec_part = '.' + dec_part
        else:
            int_part = int(number)
            dec_part = ''
    
    # 处理负数
    negative = int_part < 0
    int_part = abs(int_part)
    
    # 添加分隔符
    result = ''
    str_int = str(int_part)
    for i, digit in enumerate(reversed(str_int)):
        if i > 0 and i % 3 == 0:
            result = sep + result
        result = digit + result
    
    if negative:
        result = '-' + result
    
    return result + dec_part


def parse_number(text: str) -> Union[int, float]:
    """
    解析带格式的数字

    参数
    ----
    text : str
        如 "1,234,567" 或 "1.5K"

    返回
    ----
    int or float
        数字，解析失败返回 0
    """
    if not text or not isinstance(text, str):
        return 0
    
    text = text.strip().replace(',', '').replace(' ', '')
    
    # 检查是否有单位后缀
    multiplier = 1
    if text.endswith(('k', 'K')):
        multiplier = 1000
        text = text[:-1]
    elif text.endswith(('m', 'M')):
        multiplier = 1000000
        text = text[:-1]
    elif text.endswith(('b', 'B')):
        multiplier = 1000000000
        text = text[:-1]
    elif text.endswith(('w', 'W', '万')):
        multiplier = 10000
        text = text[:-1]
    elif text.endswith('亿'):
        multiplier = 100000000
        text = text[:-1]
    
    try:
        if '.' in text:
            return float(text) * multiplier
        return int(text) * multiplier
    except ValueError:
        return 0

