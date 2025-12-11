# coding: utf-8
"""
随机数据生成（测试用）

支持生成：
- 中文姓名
- 手机号
- 银行卡号
- 身份证号
- 邮箱
- 地址

示例：
>>> from ezpy import rand_name, rand_phone, rand_bankcard
>>> rand_name()
'张三'
>>> rand_phone()
'13812345678'
>>> rand_bankcard()
'6222021234567890123'
"""

__all__ = ['rand_name', 'rand_phone', 'rand_bankcard', 'rand_email', 'rand_address']

import random
from typing import Optional

# 常见姓氏
_SURNAMES = [
    '赵', '钱', '孙', '李', '周', '吴', '郑', '王', '冯', '陈',
    '褚', '卫', '蒋', '沈', '韩', '杨', '朱', '秦', '尤', '许',
    '何', '吕', '施', '张', '孔', '曹', '严', '华', '金', '魏',
    '陶', '姜', '戚', '谢', '邹', '喻', '柏', '水', '窦', '章',
    '云', '苏', '潘', '葛', '奚', '范', '彭', '郎', '鲁', '韦',
    '昌', '马', '苗', '凤', '花', '方', '俞', '任', '袁', '柳',
    '邓', '鲍', '史', '唐', '费', '廉', '岑', '薛', '雷', '贺',
    '倪', '汤', '滕', '殷', '罗', '毕', '郝', '邬', '安', '常',
    '乐', '于', '时', '傅', '皮', '卞', '齐', '康', '伍', '余',
    '元', '卜', '顾', '孟', '平', '黄', '和', '穆', '萧', '尹',
]

# 常见名字用字
_NAME_CHARS = [
    '伟', '芳', '娜', '秀英', '敏', '静', '丽', '强', '磊', '军',
    '洋', '勇', '艳', '杰', '娟', '涛', '明', '超', '秀兰', '霞',
    '平', '刚', '桂英', '华', '玲', '飞', '建华', '婷', '欢', '红',
    '波', '鹏', '林', '文', '斌', '宇', '辉', '健', '峰', '雪',
    '佳', '宁', '婷婷', '浩', '翔', '鑫', '博', '龙', '阳', '凯',
    '思', '颖', '琳', '梦', '晨', '悦', '雨', '欣', '萌', '晓',
]

# 邮箱域名
_EMAIL_DOMAINS = [
    'qq.com', '163.com', '126.com', 'sina.com', 'gmail.com',
    'outlook.com', 'hotmail.com', 'foxmail.com', 'sohu.com', 'yeah.net',
]

# 省市区
_PROVINCES = ['北京市', '上海市', '广东省', '江苏省', '浙江省', '四川省', '湖北省', '河南省']
_CITIES = ['北京', '上海', '广州', '深圳', '杭州', '南京', '成都', '武汉', '西安', '苏州']
_DISTRICTS = ['朝阳区', '海淀区', '浦东新区', '南山区', '福田区', '西湖区', '江干区']
_STREETS = ['中山路', '人民路', '解放路', '建设路', '和平路', '文化路', '科技路']


def rand_name(*, surname: str = None) -> str:
    """
    生成随机中文姓名
    
    Args:
        surname: 指定姓氏，不指定则随机
        
    Returns:
        随机中文姓名
        
    Examples:
        >>> rand_name()
        '张三'
        >>> rand_name(surname='李')
        '李明'
    """
    if surname is None:
        surname = random.choice(_SURNAMES)
    
    # 名字1-2个字
    if random.random() > 0.3:
        name = random.choice(_NAME_CHARS)
    else:
        name = random.choice(_NAME_CHARS)[:1] + random.choice(_NAME_CHARS)[:1]
    
    return surname + name


def rand_phone(*, carrier: str = None) -> str:
    """
    生成随机手机号（仅用于测试）
    
    Args:
        carrier: 指定运营商，可选 'mobile'(移动)、'unicom'(联通)、'telecom'(电信)
        
    Returns:
        随机11位手机号
    """
    # 复用 phone 模块
    from .phone import fake_phone
    return fake_phone(carrier=carrier)


def rand_bankcard(*, bank: str = None) -> str:
    """
    生成随机银行卡号（仅用于测试，符合Luhn校验）
    
    Args:
        bank: 银行名称（暂不支持，预留参数）
        
    Returns:
        随机16-19位银行卡号
        
    Examples:
        >>> rand_bankcard()
        '6222021234567890123'
    """
    # 常见银行卡前缀
    prefixes = [
        '621700',  # 工商银行
        '622202',  # 工商银行
        '622848',  # 农业银行
        '622700',  # 建设银行
        '621660',  # 中国银行
        '622580',  # 招商银行
        '622588',  # 招商银行
        '622155',  # 浦发银行
        '622689',  # 民生银行
        '622666',  # 中信银行
    ]
    
    prefix = random.choice(prefixes)
    
    # 总长度 16-19 位
    total_len = random.choice([16, 17, 18, 19])
    remaining = total_len - len(prefix) - 1  # 减1留给校验位
    
    # 生成中间数字
    middle = ''.join([str(random.randint(0, 9)) for _ in range(remaining)])
    
    # 计算 Luhn 校验位
    card_no = prefix + middle
    check_digit = _calc_luhn_check(card_no)
    
    return card_no + str(check_digit)


def _calc_luhn_check(card_no: str) -> int:
    """计算 Luhn 校验位"""
    digits = [int(d) for d in card_no]
    
    # 从右往左，偶数位乘2
    for i in range(len(digits) - 1, -1, -2):
        digits[i] *= 2
        if digits[i] > 9:
            digits[i] -= 9
    
    total = sum(digits)
    return (10 - (total % 10)) % 10


def rand_email(*, domain: str = None) -> str:
    """
    生成随机邮箱地址
    
    Args:
        domain: 指定域名，不指定则随机
        
    Returns:
        随机邮箱地址
        
    Examples:
        >>> rand_email()
        'zhangsan123@qq.com'
    """
    if domain is None:
        domain = random.choice(_EMAIL_DOMAINS)
    
    # 用户名：拼音+数字
    name = rand_name()
    # 简单转拼音（用首字母代替）
    username = ''.join([chr(ord('a') + random.randint(0, 25)) for _ in range(random.randint(4, 8))])
    username += str(random.randint(100, 9999))
    
    return f'{username}@{domain}'


def rand_address() -> str:
    """
    生成随机地址
    
    Returns:
        随机中国地址
        
    Examples:
        >>> rand_address()
        '广东省深圳市南山区科技路123号'
    """
    province = random.choice(_PROVINCES)
    city = random.choice(_CITIES)
    district = random.choice(_DISTRICTS)
    street = random.choice(_STREETS)
    number = random.randint(1, 999)
    
    return f'{province}{city}{district}{street}{number}号'

