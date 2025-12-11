# coding: utf-8
"""
num 模块测试用例
"""

import unittest
import sys
import os

# 添加项目根目录到 Python 路径（支持直接运行测试文件）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ezpy import num, rmb


class TestNum(unittest.TestCase):
    """阿拉伯数字转中文大写测试"""
    
    def test_basic_numbers(self):
        """基本数字测试"""
        self.assertEqual(num(0), "零")
        self.assertEqual(num(1), "壹")
        self.assertEqual(num(10), "壹拾")
        self.assertEqual(num(11), "壹拾壹")
        self.assertEqual(num(100), "壹佰")
        self.assertEqual(num(123), "壹佰贰拾叁")
    
    def test_large_numbers(self):
        """大数字测试"""
        self.assertEqual(num(1000), "壹仟")
        self.assertEqual(num(10000), "壹万")
        self.assertEqual(num(12345), "壹万贰仟叁佰肆拾伍")
        self.assertEqual(num(100000000), "壹亿")
    
    def test_with_zero(self):
        """含零数字测试"""
        self.assertEqual(num(101), "壹佰零壹")
        self.assertEqual(num(1001), "壹仟零壹")
        self.assertEqual(num(10001), "壹万零壹")
    
    def test_decimal(self):
        """小数测试"""
        self.assertIn("点", num(3.14))
        self.assertIn("壹肆", num(3.14))
    
    def test_negative(self):
        """负数测试"""
        self.assertTrue(num(-100).startswith("负"))
    
    def test_string_input(self):
        """字符串输入测试"""
        self.assertEqual(num("123"), "壹佰贰拾叁")
        self.assertEqual(num(""), "")


class TestRmb(unittest.TestCase):
    """人民币大写测试"""
    
    def test_integer_rmb(self):
        """整数金额测试"""
        self.assertEqual(rmb(100), "壹佰元整")
        self.assertEqual(rmb(1234), "壹仟贰佰叁拾肆元整")
    
    def test_decimal_rmb(self):
        """小数金额测试"""
        self.assertEqual(rmb(123.45), "壹佰贰拾叁元肆角伍分")
        self.assertEqual(rmb(100.5), "壹佰元伍角")
        self.assertEqual(rmb(100.05), "壹佰元零伍分")
    
    def test_small_rmb(self):
        """小额测试"""
        self.assertEqual(rmb(0.5), "伍角")
        self.assertEqual(rmb(0.05), "伍分")
        self.assertEqual(rmb(0.55), "伍角伍分")
    
    def test_zero_rmb(self):
        """零元测试"""
        self.assertEqual(rmb(0), "零元整")
    
    def test_edge_cases(self):
        """边缘情况测试"""
        self.assertEqual(rmb(""), "")
        self.assertEqual(rmb(None), "")


if __name__ == '__main__':
    unittest.main()
