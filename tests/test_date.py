# coding: utf-8
"""
date 模块测试用例
"""

import unittest
import sys
import os
from datetime import datetime

# 添加项目根目录到 Python 路径（支持直接运行测试文件）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ezpy import parse_date, parse_datetime


class TestParseDate(unittest.TestCase):
    """自然语言日期解析测试"""
    
    def setUp(self):
        """设置基准时间"""
        self.base = datetime(2025, 12, 11, 10, 30, 0)
    
    def test_relative_days(self):
        """相对日期测试"""
        self.assertEqual(parse_date("今天", base=self.base), "2025-12-11")
        self.assertEqual(parse_date("明天", base=self.base), "2025-12-12")
        self.assertEqual(parse_date("后天", base=self.base), "2025-12-13")
        self.assertEqual(parse_date("昨天", base=self.base), "2025-12-10")
        self.assertEqual(parse_date("前天", base=self.base), "2025-12-09")
    
    def test_weekday(self):
        """星期测试"""
        # 2025-12-11 是周四
        result = parse_date("周五", base=self.base)
        self.assertEqual(result, "2025-12-12")  # 明天周五
        
        result = parse_date("下周一", base=self.base)
        self.assertEqual(result, "2025-12-15")
    
    def test_offset(self):
        """时间偏移测试"""
        self.assertEqual(parse_date("3天后", base=self.base), "2025-12-14")
        self.assertEqual(parse_date("1周后", base=self.base), "2025-12-18")
        self.assertEqual(parse_date("2天前", base=self.base), "2025-12-09")
    
    def test_fixed_date(self):
        """固定日期测试"""
        self.assertEqual(parse_date("12月25日", base=self.base), "2025-12-25")
        self.assertEqual(parse_date("2025年1月1日", base=self.base), "2025-01-01")
        self.assertEqual(parse_date("1月15号", base=self.base), "2025-01-15")
    
    def test_custom_format(self):
        """自定义格式测试"""
        result = parse_date("明天", base=self.base, fmt="%Y/%m/%d")
        self.assertEqual(result, "2025/12/12")
    
    def test_edge_cases(self):
        """边缘情况测试"""
        self.assertEqual(parse_date(""), "")
        self.assertEqual(parse_date(None), None)
        self.assertEqual(parse_date("无法解析"), "无法解析")


class TestParseDatetime(unittest.TestCase):
    """日期时间解析测试"""
    
    def setUp(self):
        """设置基准时间"""
        self.base = datetime(2025, 12, 11, 10, 30, 0)
    
    def test_full_datetime(self):
        """完整日期时间测试"""
        result = parse_datetime("2025年12月25日15:30", base=self.base)
        self.assertIn("2025-12-25", result)
        self.assertIn("15:30", result)
    
    def test_offset_datetime(self):
        """偏移日期时间测试"""
        result = parse_datetime("2小时后", base=self.base)
        self.assertIn("12:30", result)


if __name__ == '__main__':
    unittest.main()
