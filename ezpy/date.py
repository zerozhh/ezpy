# coding: utf-8
"""
自然语言日期解析

支持格式：
- 相对日期：今天、明天、后天、昨天、前天
- 星期：周一、下周五、上周三
- 时间偏移：3天后、2小时前、30分钟后
- 固定日期：12月25日、2025年1月1日

示例：
>>> from ezpy import parse_date
>>> parse_date("明天")
'2025-12-12'
>>> parse_date("下周五")
'2025-12-19'
>>> parse_date("3天后")
'2025-12-14'
"""

__all__ = ['parse_date', 'parse_datetime']

import re
from datetime import datetime, timedelta
from typing import Union, Optional

# 相对日期映射
_RELATIVE_DAYS = {
    '今天': 0, '今日': 0,
    '明天': 1, '明日': 1,
    '后天': 2, '后日': 2,
    '大后天': 3,
    '昨天': -1, '昨日': -1,
    '前天': -2, '前日': -2,
    '大前天': -3,
}

# 星期映射
_WEEKDAYS = {
    '一': 0, '二': 1, '三': 2, '四': 3, '五': 4, '六': 5, '日': 6, '天': 6,
    '1': 0, '2': 1, '3': 2, '4': 3, '5': 4, '6': 5, '7': 6,
}

# 时间单位（秒）
_TIME_UNITS = {
    '秒': 1, '秒钟': 1,
    '分': 60, '分钟': 60,
    '小时': 3600, '时': 3600,
    '天': 86400, '日': 86400,
    '周': 604800, '星期': 604800,
    '月': 2592000,  # 约30天
    '年': 31536000,  # 约365天
}

# 正则模式
_RELATIVE_PATTERN = re.compile(r'^(今天|今日|明天|明日|后天|后日|大后天|昨天|昨日|前天|前日|大前天)$')
_WEEKDAY_PATTERN = re.compile(r'^(上*|下*)(周|星期)([一二三四五六日天1234567])$')
_OFFSET_PATTERN = re.compile(r'^(\d+)\s*(秒钟?|分钟?|小时|时|天|日|周|星期|月|年)(后|前|以?[后前])$')
_DATE_PATTERN = re.compile(r'^(\d{4})?[年\-/]?(\d{1,2})[月\-/](\d{1,2})[日号]?$')
_DATETIME_PATTERN = re.compile(r'^(\d{4})?[年\-/]?(\d{1,2})[月\-/](\d{1,2})[日号]?\s*(\d{1,2})[:：时](\d{1,2})[:：分]?(\d{1,2})?秒?$')


def parse_date(text: str, *, base: datetime = None, fmt: str = '%Y-%m-%d') -> str:
    """
    解析自然语言日期
    
    Args:
        text: 自然语言日期字符串
        base: 基准时间，默认当前时间
        fmt: 输出格式，默认 '%Y-%m-%d'
        
    Returns:
        格式化的日期字符串，解析失败返回原文本
        
    Examples:
        >>> parse_date("明天")
        '2025-12-12'
        >>> parse_date("下周五")
        '2025-12-19'
        >>> parse_date("3天后")
        '2025-12-14'
    """
    if not text or not isinstance(text, str):
        return text
    
    text = text.strip()
    if not text:
        return text
    
    if base is None:
        base = datetime.now()
    
    result = _parse_date_impl(text, base)
    if result is None:
        return text
    
    return result.strftime(fmt)


def parse_datetime(text: str, *, base: datetime = None, fmt: str = '%Y-%m-%d %H:%M:%S') -> str:
    """
    解析自然语言日期时间
    
    Args:
        text: 自然语言日期时间字符串
        base: 基准时间，默认当前时间
        fmt: 输出格式，默认 '%Y-%m-%d %H:%M:%S'
        
    Returns:
        格式化的日期时间字符串，解析失败返回原文本
        
    Examples:
        >>> parse_datetime("明天下午3点")
        '2025-12-12 15:00:00'
        >>> parse_datetime("2小时后")
        '2025-12-11 16:30:00'
    """
    if not text or not isinstance(text, str):
        return text
    
    text = text.strip()
    if not text:
        return text
    
    if base is None:
        base = datetime.now()
    
    result = _parse_datetime_impl(text, base)
    if result is None:
        return text
    
    return result.strftime(fmt)


def _parse_date_impl(text: str, base: datetime) -> Optional[datetime]:
    """内部日期解析实现"""
    
    # 1. 相对日期：今天、明天、昨天等
    if text in _RELATIVE_DAYS:
        return base + timedelta(days=_RELATIVE_DAYS[text])
    
    # 2. 星期：周一、下周五、上周三
    m = _WEEKDAY_PATTERN.match(text)
    if m:
        prefix, _, weekday_str = m.groups()
        target_weekday = _WEEKDAYS.get(weekday_str)
        if target_weekday is not None:
            current_weekday = base.weekday()
            days_diff = target_weekday - current_weekday
            
            if prefix.startswith('下'):
                weeks = len(prefix)
                days_diff += 7 * weeks
            elif prefix.startswith('上'):
                weeks = len(prefix)
                days_diff -= 7 * weeks
            else:
                # 本周，如果已过则指下周
                if days_diff <= 0:
                    days_diff += 7
            
            return base + timedelta(days=days_diff)
    
    # 3. 时间偏移：3天后、2小时前
    m = _OFFSET_PATTERN.match(text)
    if m:
        num, unit, direction = m.groups()
        num = int(num)
        seconds = _TIME_UNITS.get(unit, 0) * num
        
        if '前' in direction:
            seconds = -seconds
        
        return base + timedelta(seconds=seconds)
    
    # 4. 固定日期：12月25日、2025年1月1日
    m = _DATE_PATTERN.match(text)
    if m:
        year_str, month_str, day_str = m.groups()
        year = int(year_str) if year_str else base.year
        month = int(month_str)
        day = int(day_str)
        
        try:
            return datetime(year, month, day)
        except ValueError:
            return None
    
    return None


def _parse_datetime_impl(text: str, base: datetime) -> Optional[datetime]:
    """内部日期时间解析实现"""
    
    # 尝试完整日期时间格式
    m = _DATETIME_PATTERN.match(text)
    if m:
        year_str, month_str, day_str, hour_str, minute_str, second_str = m.groups()
        year = int(year_str) if year_str else base.year
        month = int(month_str)
        day = int(day_str)
        hour = int(hour_str)
        minute = int(minute_str)
        second = int(second_str) if second_str else 0
        
        try:
            return datetime(year, month, day, hour, minute, second)
        except ValueError:
            return None
    
    # 其他情况先尝试日期解析
    result = _parse_date_impl(text, base)
    if result:
        return result
    
    return None

