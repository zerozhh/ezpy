# coding: utf-8
"""
阿拉伯数字 → 中文大写金额转换

支持格式：
- 整数：123 → 壹佰贰拾叁元整
- 小数：123.45 → 壹佰贰拾叁元肆角伍分
- 负数：-123 → 负壹佰贰拾叁元整
- 大数：支持到万亿级别

示例：
>>> from ezpy import num, rmb
>>> num(123.45)
'壹佰贰拾叁点肆伍'
>>> rmb(123.45)
'壹佰贰拾叁元肆角伍分'
"""

__all__ = ['num', 'rmb']

from typing import Union

# 中文大写数字
_DIGITS = ['零', '壹', '贰', '叁', '肆', '伍', '陆', '柒', '捌', '玖']

# 整数部分单位
_INT_UNITS = ['', '拾', '佰', '仟']

# 大单位
_BIG_UNITS = ['', '万', '亿', '万亿']


def _int_to_chinese(n: int) -> str:
    """整数转中文大写（不含单位）"""
    if n == 0:
        return '零'
    
    negative = n < 0
    n = abs(n)
    
    # 把数字拆成万级分组
    groups = []
    while n > 0:
        groups.append(n % 10000)
        n //= 10000
    
    # 从高位到低位处理
    result = []
    for i in range(len(groups) - 1, -1, -1):
        group = groups[i]
        
        if group == 0:
            # 整组为零，需要在后续加零（如果后面还有非零组）
            if result and not result[-1].endswith('零'):
                result.append('零')
        else:
            group_str = _convert_group(group)
            # 如果不是最高位组，且组值小于1000，前面需要补零
            if result and group < 1000:
                if not result[-1].endswith('零'):
                    result.append('零')
            result.append(group_str)
            if i > 0:
                result.append(_BIG_UNITS[i])
    
    final = ''.join(result)
    # 清理多余的零
    while '零零' in final:
        final = final.replace('零零', '零')
    final = final.rstrip('零') or '零'
    
    if negative:
        final = '负' + final
    
    return final


def _convert_group(n: int) -> str:
    """转换 0-9999 的数字组"""
    if n == 0:
        return ''
    
    result = []
    pos = 0
    need_zero = False
    
    while n > 0:
        digit = n % 10
        n //= 10
        
        if digit == 0:
            need_zero = True
        else:
            if need_zero and result:
                result.insert(0, '零')
                need_zero = False
            result.insert(0, _DIGITS[digit] + _INT_UNITS[pos])
        
        pos += 1
    
    return ''.join(result)


def num(value: Union[int, float, str]) -> str:
    """
    阿拉伯数字转中文大写
    
    Args:
        value: 数字，可以是 int、float 或数字字符串
        
    Returns:
        中文大写数字字符串
        
    Examples:
        >>> num(123)
        '壹佰贰拾叁'
        >>> num(10.5)
        '壹拾点伍'
        >>> num(-50)
        '负伍拾'
    """
    # 输入校验
    if value is None:
        return ''
    
    try:
        if isinstance(value, str):
            value = value.strip()
            if not value:
                return ''
            value = float(value)
    except (ValueError, TypeError):
        return str(value)
    
    # 处理负数
    negative = value < 0
    value = abs(value)
    
    # 分离整数和小数部分
    int_part = int(value)
    decimal_part = value - int_part
    
    # 转换整数部分
    result = _int_to_chinese(int_part)
    if negative and result != '零':
        result = '负' + result.lstrip('负')
    
    # 转换小数部分
    if decimal_part > 0.0000001:  # 避免浮点误差
        decimal_str = f'{decimal_part:.10f}'.split('.')[1].rstrip('0')
        if decimal_str:
            result += '点'
            for d in decimal_str:
                result += _DIGITS[int(d)]
    
    return result


def rmb(value: Union[int, float, str]) -> str:
    """
    阿拉伯数字转人民币大写金额
    
    Args:
        value: 金额数字，可以是 int、float 或数字字符串
        
    Returns:
        人民币大写金额字符串
        
    Examples:
        >>> rmb(123.45)
        '壹佰贰拾叁元肆角伍分'
        >>> rmb(100)
        '壹佰元整'
        >>> rmb(0.5)
        '伍角'
    """
    # 输入校验
    if value is None:
        return ''
    
    try:
        if isinstance(value, str):
            value = value.strip()
            if not value:
                return ''
            value = float(value)
    except (ValueError, TypeError):
        return str(value)
    
    # 处理负数
    negative = value < 0
    value = abs(value)
    
    # 四舍五入到分
    value = round(value, 2)
    
    # 分离整数和小数部分
    int_part = int(value)
    decimal_part = round((value - int_part) * 100)
    
    jiao = decimal_part // 10
    fen = decimal_part % 10
    
    result = ''
    
    # 处理负数
    if negative:
        result = '负'
    
    # 整数部分
    if int_part > 0:
        result += _int_to_chinese(int_part) + '元'
        if jiao == 0 and fen == 0:
            result += '整'
        elif jiao == 0:
            result += '零' + _DIGITS[fen] + '分'
        elif fen == 0:
            result += _DIGITS[jiao] + '角'
        else:
            result += _DIGITS[jiao] + '角' + _DIGITS[fen] + '分'
    else:
        # 没有整数部分
        if jiao > 0 and fen > 0:
            result += _DIGITS[jiao] + '角' + _DIGITS[fen] + '分'
        elif jiao > 0:
            result += _DIGITS[jiao] + '角'
        elif fen > 0:
            result += _DIGITS[fen] + '分'
        else:
            result = '零元整'
    
    return result

