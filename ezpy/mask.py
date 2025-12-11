# coding: utf-8
"""
通用数据脱敏

支持：
• 手机号脱敏
• 身份证脱敏
• 银行卡脱敏
• 邮箱脱敏
• 姓名脱敏
• 自定义脱敏

示例：
>>> from ezpy import mask
>>> mask("13812345678", type="phone")
'138****5678'
>>> mask("zerozhh@gmail.com", type="email")
'zer***@gmail.com'
"""

from __future__ import annotations

__all__ = ['mask', 'mask_phone', 'mask_idcard', 'mask_bankcard', 'mask_email', 'mask_name']

import re
from typing import Optional

# 正则模式
_PHONE_PATTERN = re.compile(r'(?:\+?86)?1[3-9]\d{9}')
_IDCARD_PATTERN = re.compile(r'[1-9]\d{5}(?:18|19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]')
_BANKCARD_PATTERN = re.compile(r'\d{16,19}')
_EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')


def mask_phone(text: str, *, char: str = '*', keep_head: int = 3, keep_tail: int = 4) -> str:
    """
    手机号脱敏

    参数
    ----
    text : str
        包含手机号的文本
    char : str
        脱敏字符
    keep_head : int
        保留前几位
    keep_tail : int
        保留后几位

    返回
    ----
    str
        脱敏后的文本
    """
    if not text or not isinstance(text, str):
        return text
    
    def _mask(m: re.Match) -> str:
        phone = m.group()
        prefix = ''
        pure = phone
        if phone.startswith('+86'):
            prefix = '+86'
            pure = phone[3:]
        elif phone.startswith('86') and len(phone) == 13:
            prefix = '86'
            pure = phone[2:]
        
        mask_len = len(pure) - keep_head - keep_tail
        if mask_len <= 0:
            return phone
        return prefix + pure[:keep_head] + char * mask_len + pure[-keep_tail:]
    
    return _PHONE_PATTERN.sub(_mask, text)


def mask_idcard(text: str, *, char: str = '*', keep_head: int = 6, keep_tail: int = 4) -> str:
    """
    身份证号脱敏

    参数
    ----
    text : str
        包含身份证号的文本
    char : str
        脱敏字符
    keep_head : int
        保留前几位
    keep_tail : int
        保留后几位

    返回
    ----
    str
        脱敏后的文本
    """
    if not text or not isinstance(text, str):
        return text
    
    def _mask(m: re.Match) -> str:
        idcard = m.group()
        mask_len = len(idcard) - keep_head - keep_tail
        if mask_len <= 0:
            return idcard
        return idcard[:keep_head] + char * mask_len + idcard[-keep_tail:]
    
    return _IDCARD_PATTERN.sub(_mask, text)


def mask_bankcard(text: str, *, char: str = '*', keep_head: int = 4, keep_tail: int = 4) -> str:
    """
    银行卡号脱敏

    参数
    ----
    text : str
        包含银行卡号的文本
    char : str
        脱敏字符
    keep_head : int
        保留前几位
    keep_tail : int
        保留后几位

    返回
    ----
    str
        脱敏后的文本
    """
    if not text or not isinstance(text, str):
        return text
    
    def _mask(m: re.Match) -> str:
        card = m.group()
        mask_len = len(card) - keep_head - keep_tail
        if mask_len <= 0:
            return card
        return card[:keep_head] + char * mask_len + card[-keep_tail:]
    
    return _BANKCARD_PATTERN.sub(_mask, text)


def mask_email(text: str, *, char: str = '*', keep_head: int = 3) -> str:
    """
    邮箱脱敏

    参数
    ----
    text : str
        包含邮箱的文本
    char : str
        脱敏字符
    keep_head : int
        用户名保留前几位

    返回
    ----
    str
        脱敏后的文本
    """
    if not text or not isinstance(text, str):
        return text
    
    def _mask(m: re.Match) -> str:
        email = m.group()
        parts = email.split('@')
        if len(parts) != 2:
            return email
        
        username, domain = parts
        if len(username) <= keep_head:
            masked_user = username
        else:
            masked_user = username[:keep_head] + char * 3
        
        return masked_user + '@' + domain
    
    return _EMAIL_PATTERN.sub(_mask, text)


def mask_name(name: str, *, char: str = '*') -> str:
    """
    姓名脱敏

    参数
    ----
    name : str
        姓名
    char : str
        脱敏字符

    返回
    ----
    str
        脱敏后的姓名（保留姓氏）
    """
    if not name or not isinstance(name, str):
        return name
    
    name = name.strip()
    if len(name) <= 1:
        return name
    elif len(name) == 2:
        return name[0] + char
    else:
        return name[0] + char * (len(name) - 2) + name[-1]


def mask(
    text: str,
    *,
    type: str = 'auto',
    char: str = '*',
    keep_head: int = None,
    keep_tail: int = None,
) -> str:
    """
    通用脱敏函数

    参数
    ----
    text : str
        要脱敏的文本
    type : str
        类型：phone/idcard/bankcard/email/name/auto
    char : str
        脱敏字符
    keep_head : int, optional
        保留前几位
    keep_tail : int, optional
        保留后几位

    返回
    ----
    str
        脱敏后的文本
    """
    if not text or not isinstance(text, str):
        return text
    
    if type == 'phone':
        kh = keep_head if keep_head is not None else 3
        kt = keep_tail if keep_tail is not None else 4
        return mask_phone(text, char=char, keep_head=kh, keep_tail=kt)
    
    elif type == 'idcard':
        kh = keep_head if keep_head is not None else 6
        kt = keep_tail if keep_tail is not None else 4
        return mask_idcard(text, char=char, keep_head=kh, keep_tail=kt)
    
    elif type == 'bankcard':
        kh = keep_head if keep_head is not None else 4
        kt = keep_tail if keep_tail is not None else 4
        return mask_bankcard(text, char=char, keep_head=kh, keep_tail=kt)
    
    elif type == 'email':
        kh = keep_head if keep_head is not None else 3
        return mask_email(text, char=char, keep_head=kh)
    
    elif type == 'name':
        return mask_name(text, char=char)
    
    elif type == 'auto':
        # 自动检测类型
        if _PHONE_PATTERN.search(text):
            return mask_phone(text, char=char)
        elif _IDCARD_PATTERN.search(text):
            return mask_idcard(text, char=char)
        elif _EMAIL_PATTERN.search(text):
            return mask_email(text, char=char)
        elif _BANKCARD_PATTERN.search(text):
            return mask_bankcard(text, char=char)
        else:
            return text
    
    return text

