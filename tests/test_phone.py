# coding: utf-8
"""
phone 模块测试用例
"""

import unittest
import sys
import os

# 添加项目根目录到 Python 路径（支持直接运行测试文件）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ezpy import is_phone, mask_phone, fake_phone, extract_phones


class TestIsPhone(unittest.TestCase):
    """手机号校验测试"""
    
    def test_valid_phones(self):
        """有效手机号测试"""
        self.assertTrue(is_phone("13812345678"))
        self.assertTrue(is_phone("15912345678"))
        self.assertTrue(is_phone("18812345678"))
        self.assertTrue(is_phone("17612345678"))
        self.assertTrue(is_phone("19912345678"))
    
    def test_with_prefix(self):
        """带前缀手机号测试"""
        self.assertTrue(is_phone("+8613812345678"))
        self.assertTrue(is_phone("8613812345678"))
    
    def test_invalid_phones(self):
        """无效手机号测试"""
        self.assertFalse(is_phone("12345678901"))  # 1开头但不是1[3-9]
        self.assertFalse(is_phone("1381234567"))   # 只有10位
        self.assertFalse(is_phone("138123456789")) # 12位
        self.assertFalse(is_phone("23812345678"))  # 不是1开头
        self.assertFalse(is_phone(""))
        self.assertFalse(is_phone(None))


class TestMaskPhone(unittest.TestCase):
    """手机号脱敏测试"""
    
    def test_basic_mask(self):
        """基本脱敏测试"""
        self.assertEqual(mask_phone("13812345678"), "138****5678")
    
    def test_mask_in_text(self):
        """文本中脱敏测试"""
        self.assertEqual(
            mask_phone("我的电话是13812345678"),
            "我的电话是138****5678"
        )
    
    def test_multiple_phones(self):
        """多个手机号脱敏测试"""
        result = mask_phone("电话1: 13812345678, 电话2: 15987654321")
        self.assertIn("138****5678", result)
        self.assertIn("159****4321", result)
    
    def test_custom_mask(self):
        """自定义脱敏测试"""
        self.assertEqual(
            mask_phone("13812345678", mask_char='#'),
            "138####5678"
        )
    
    def test_edge_cases(self):
        """边缘情况测试"""
        self.assertEqual(mask_phone(""), "")
        self.assertEqual(mask_phone(None), None)
        self.assertEqual(mask_phone("无手机号"), "无手机号")


class TestFakePhone(unittest.TestCase):
    """随机手机号生成测试"""
    
    def test_fake_phone_format(self):
        """格式测试"""
        phone = fake_phone()
        self.assertEqual(len(phone), 11)
        self.assertTrue(phone.startswith('1'))
        self.assertTrue(phone[1] in '3456789')
    
    def test_fake_phone_carrier(self):
        """运营商测试"""
        for _ in range(10):
            phone = fake_phone(carrier='mobile')
            self.assertTrue(
                phone[:3] in ['134', '135', '136', '137', '138', '139', '147', 
                             '150', '151', '152', '157', '158', '159', '178',
                             '182', '183', '184', '187', '188', '198']
            )


class TestExtractPhones(unittest.TestCase):
    """手机号提取测试"""
    
    def test_extract_single(self):
        """单个手机号提取测试"""
        self.assertEqual(
            extract_phones("联系电话：13812345678"),
            ["13812345678"]
        )
    
    def test_extract_multiple(self):
        """多个手机号提取测试"""
        phones = extract_phones("电话1: 13812345678, 电话2: 15987654321")
        self.assertEqual(len(phones), 2)
        self.assertIn("13812345678", phones)
        self.assertIn("15987654321", phones)
    
    def test_extract_none(self):
        """无手机号提取测试"""
        self.assertEqual(extract_phones("无手机号"), [])
        self.assertEqual(extract_phones(""), [])


if __name__ == '__main__':
    unittest.main()
