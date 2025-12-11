# coding: utf-8
"""
手机号脱敏、校验、生成

支持格式：
- 11位中国大陆手机号
- 支持带国际区号 +86

示例：
>>> from ezpy import mask_phone, is_phone, fake_phone
>>> mask_phone("13812345678")
'138****5678'
>>> is_phone("13812345678")
True
>>> fake_phone()
'138xxxxxxxx'  # 随机生成
"""

__all__ = ['mask_phone', 'is_phone', 'is_valid_phone', 'fake_phone', 'extract_phones']

import re
import random

# 手机号正则（中国大陆）
# 1[3-9] 开头的11位数字
_PHONE_PATTERN = re.compile(r'^(?:\+?86)?1[3-9]\d{9}$')

# 提取手机号正则
_PHONE_EXTRACT = re.compile(r'(?:\+?86)?1[3-9]\d{9}')

# 运营商号段
_CARRIER_PREFIXES = {
    'mobile': ['134', '135', '136', '137', '138', '139', '147', '150', '151', 
               '152', '157', '158', '159', '178', '182', '183', '184', '187', 
               '188', '198'],
    'unicom': ['130', '131', '132', '145', '155', '156', '166', '175', '176', 
               '185', '186'],
    'telecom': ['133', '149', '153', '173', '177', '180', '181', '189', '199'],
}

# 所有号段
_ALL_PREFIXES = (
    _CARRIER_PREFIXES['mobile'] + 
    _CARRIER_PREFIXES['unicom'] + 
    _CARRIER_PREFIXES['telecom']
)


def is_phone(text: str) -> bool:
    """
    校验是否为有效的中国大陆手机号
    
    Args:
        text: 待校验的字符串
        
    Returns:
        True 表示有效，False 表示无效
        
    Examples:
        >>> is_phone("13812345678")
        True
        >>> is_phone("+8613812345678")
        True
        >>> is_phone("12345678901")
        False
    """
    if not text or not isinstance(text, str):
        return False
    
    text = text.strip().replace(' ', '').replace('-', '')
    return bool(_PHONE_PATTERN.match(text))


def mask_phone(text: str, *, mask_char: str = '*', keep_head: int = 3, keep_tail: int = 4) -> str:
    """
    手机号脱敏
    
    Args:
        text: 包含手机号的文本
        mask_char: 脱敏字符，默认 *
        keep_head: 保留前几位，默认 3
        keep_tail: 保留后几位，默认 4
        
    Returns:
        脱敏后的文本
        
    Examples:
        >>> mask_phone("13812345678")
        '138****5678'
        >>> mask_phone("我的电话是13812345678")
        '我的电话是138****5678'
    """
    if not text or not isinstance(text, str):
        return text
    
    def _mask(match: re.Match) -> str:
        phone = match.group()
        # 处理可能的 +86 前缀
        prefix = ''
        pure_phone = phone
        if phone.startswith('+86'):
            prefix = '+86'
            pure_phone = phone[3:]
        elif phone.startswith('86') and len(phone) == 13:
            prefix = '86'
            pure_phone = phone[2:]
        
        mask_len = len(pure_phone) - keep_head - keep_tail
        if mask_len <= 0:
            return phone
        
        masked = pure_phone[:keep_head] + mask_char * mask_len + pure_phone[-keep_tail:]
        return prefix + masked
    
    return _PHONE_EXTRACT.sub(_mask, text)


def fake_phone(*, carrier: str = None) -> str:
    """
    生成随机手机号（仅用于测试）
    
    Args:
        carrier: 指定运营商，可选 'mobile'(移动)、'unicom'(联通)、'telecom'(电信)
        
    Returns:
        随机生成的11位手机号
        
    Examples:
        >>> fake_phone()
        '13812345678'  # 随机
        >>> fake_phone(carrier='mobile')
        '138xxxxxxxx'  # 移动号段
    """
    if carrier and carrier in _CARRIER_PREFIXES:
        prefix = random.choice(_CARRIER_PREFIXES[carrier])
    else:
        prefix = random.choice(_ALL_PREFIXES)
    
    suffix = ''.join([str(random.randint(0, 9)) for _ in range(8)])
    return prefix + suffix


# 别名：兼容设计文档
is_valid_phone = is_phone


def extract_phones(text: str) -> list:
    """
    从文本中提取所有手机号
    
    Args:
        text: 待提取的文本
        
    Returns:
        提取出的手机号列表
        
    Examples:
        >>> extract_phones("联系电话：13812345678 或 13987654321")
        ['13812345678', '13987654321']
    """
    if not text or not isinstance(text, str):
        return []
    
    matches = _PHONE_EXTRACT.findall(text)
    # 去除可能的 +86 前缀
    result = []
    for m in matches:
        if m.startswith('+86'):
            result.append(m[3:])
        elif m.startswith('86') and len(m) == 13:
            result.append(m[2:])
        else:
            result.append(m)
    
    return result

