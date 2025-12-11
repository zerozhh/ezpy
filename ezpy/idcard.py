# coding: utf-8
"""
身份证号校验、解析

支持格式：
- 18位二代身份证号
- 校验位计算与验证

示例：
>>> from ezpy import is_idcard, parse_idcard, mask_idcard
>>> is_idcard("110101199003077758")
True
>>> parse_idcard("110101199003077758")
{'province': '北京市', 'birthday': '1990-03-07', 'gender': '男', 'age': 35}
>>> mask_idcard("110101199003077758")
'110101********7758'
"""

__all__ = ['is_idcard', 'parse_idcard', 'mask_idcard', 'fake_idcard']

import re
import random
from datetime import datetime, date

# 18位身份证正则
_IDCARD_PATTERN = re.compile(r'^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$')

# 提取身份证正则
_IDCARD_EXTRACT = re.compile(r'[1-9]\d{5}(?:18|19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx]')

# 校验码权重
_WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
_CHECK_CODES = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']

# 省份代码映射
_PROVINCES = {
    '11': '北京市', '12': '天津市', '13': '河北省', '14': '山西省', '15': '内蒙古自治区',
    '21': '辽宁省', '22': '吉林省', '23': '黑龙江省',
    '31': '上海市', '32': '江苏省', '33': '浙江省', '34': '安徽省', '35': '福建省', '36': '江西省', '37': '山东省',
    '41': '河南省', '42': '湖北省', '43': '湖南省', '44': '广东省', '45': '广西壮族自治区', '46': '海南省',
    '50': '重庆市', '51': '四川省', '52': '贵州省', '53': '云南省', '54': '西藏自治区',
    '61': '陕西省', '62': '甘肃省', '63': '青海省', '64': '宁夏回族自治区', '65': '新疆维吾尔自治区',
    '71': '台湾省', '81': '香港特别行政区', '82': '澳门特别行政区',
}


def _calc_check_code(id17: str) -> str:
    """计算校验码"""
    total = sum(int(id17[i]) * _WEIGHTS[i] for i in range(17))
    return _CHECK_CODES[total % 11]


def is_idcard(text: str) -> bool:
    """
    校验是否为有效的18位身份证号
    
    Args:
        text: 待校验的字符串
        
    Returns:
        True 表示有效，False 表示无效
        
    Examples:
        >>> is_idcard("110101199003077758")
        True
        >>> is_idcard("123456789012345678")
        False
    """
    if not text or not isinstance(text, str):
        return False
    
    text = text.strip().upper()
    
    # 格式校验
    if not _IDCARD_PATTERN.match(text):
        return False
    
    # 校验码验证
    check_code = _calc_check_code(text[:17])
    return text[17] == check_code


def parse_idcard(text: str) -> dict:
    """
    解析身份证号信息
    
    Args:
        text: 18位身份证号
        
    Returns:
        包含 province、birthday、gender、age 的字典，解析失败返回空字典
        
    Examples:
        >>> parse_idcard("110101199003077758")
        {'province': '北京市', 'birthday': '1990-03-07', 'gender': '男', 'age': 35}
    """
    if not is_idcard(text):
        return {}
    
    text = text.strip().upper()
    
    # 省份
    province_code = text[:2]
    province = _PROVINCES.get(province_code, '未知')
    
    # 生日
    year = int(text[6:10])
    month = int(text[10:12])
    day = int(text[12:14])
    birthday = f'{year:04d}-{month:02d}-{day:02d}'
    
    # 性别：第17位奇数为男，偶数为女
    gender = '男' if int(text[16]) % 2 == 1 else '女'
    
    # 年龄
    today = date.today()
    age = today.year - year
    if (today.month, today.day) < (month, day):
        age -= 1
    
    return {
        'province': province,
        'birthday': birthday,
        'gender': gender,
        'age': age,
    }


def mask_idcard(text: str, *, mask_char: str = '*', keep_head: int = 6, keep_tail: int = 4) -> str:
    """
    身份证号脱敏
    
    Args:
        text: 包含身份证号的文本
        mask_char: 脱敏字符，默认 *
        keep_head: 保留前几位，默认 6
        keep_tail: 保留后几位，默认 4
        
    Returns:
        脱敏后的文本
        
    Examples:
        >>> mask_idcard("110101199003077758")
        '110101********7758'
    """
    if not text or not isinstance(text, str):
        return text
    
    def _mask(match: re.Match) -> str:
        idcard = match.group()
        mask_len = len(idcard) - keep_head - keep_tail
        if mask_len <= 0:
            return idcard
        return idcard[:keep_head] + mask_char * mask_len + idcard[-keep_tail:]
    
    return _IDCARD_EXTRACT.sub(_mask, text)


def fake_idcard(*, province: str = None, birthday: str = None, gender: str = None) -> str:
    """
    生成随机身份证号（仅用于测试，不是真实有效的身份证）
    
    Args:
        province: 省份代码，如 '11' 表示北京
        birthday: 生日，格式 'YYYYMMDD' 或 'YYYY-MM-DD'
        gender: 性别，'男' 或 '女'
        
    Returns:
        随机生成的18位身份证号
        
    Examples:
        >>> fake_idcard()
        '110101199003077758'  # 随机
        >>> fake_idcard(province='44', gender='女')
        '440xxx...'  # 广东省女性
    """
    # 省份代码
    if province and province in _PROVINCES:
        area_code = province
    else:
        area_code = random.choice(list(_PROVINCES.keys()))
    
    # 添加市县代码（随机）
    area_code += f'{random.randint(1, 99):02d}{random.randint(1, 99):02d}'
    
    # 生日
    if birthday:
        birthday = birthday.replace('-', '')
        if len(birthday) != 8:
            # 随机生日
            year = random.randint(1950, 2005)
            month = random.randint(1, 12)
            day = random.randint(1, 28)
            birthday = f'{year:04d}{month:02d}{day:02d}'
    else:
        year = random.randint(1950, 2005)
        month = random.randint(1, 12)
        day = random.randint(1, 28)
        birthday = f'{year:04d}{month:02d}{day:02d}'
    
    # 顺序码
    if gender == '男':
        seq = random.randrange(1, 999, 2)  # 奇数
    elif gender == '女':
        seq = random.randrange(0, 998, 2)  # 偶数
    else:
        seq = random.randint(0, 999)
    
    id17 = area_code + birthday + f'{seq:03d}'
    
    # 计算校验码
    check_code = _calc_check_code(id17)
    
    return id17 + check_code

