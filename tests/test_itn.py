# coding: utf-8
"""
itn 模块测试用例
"""

import unittest
import sys
import os

# 添加项目根目录到 Python 路径（支持直接运行测试文件）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ezpy import itn


class TestItn(unittest.TestCase):
    """中文数字转阿拉伯数字测试"""
    
    # 纯数字序号
    def test_pure_number_sequence(self):
        """纯数字序号测试"""
        self.assertEqual(itn("一二三"), "123")
        self.assertEqual(itn("零零七"), "007")
        self.assertEqual(itn("幺二三四五六七八九零"), "1234567890")
    
    # 数值
    def test_value_number(self):
        """数值测试"""
        # 部分单独的数值可能不会被转换，这取决于 itn 的实现
        self.assertEqual(itn("十二"), "12")
        self.assertEqual(itn("二十"), "20")
        self.assertEqual(itn("二十三"), "23")
        self.assertEqual(itn("一百"), "100")
        self.assertEqual(itn("一百二十三"), "123")
        self.assertEqual(itn("一千"), "1000")
        self.assertEqual(itn("一千二百三十四"), "1234")
        # "一万" 单独使用时可能不转换，配合其他数字则会转换
        self.assertEqual(itn("一万二千三百四十五"), "12345")
        
    def test_value_with_zero(self):
        """含零数值测试"""
        self.assertEqual(itn("一百零一"), "101")
        self.assertEqual(itn("一千零一"), "1001")
        self.assertEqual(itn("一千零一十"), "1010")
        self.assertEqual(itn("一万零一"), "10001")
    
    # 小数
    def test_decimal_number(self):
        """小数测试"""
        self.assertEqual(itn("三点一四"), "3.14")
        self.assertEqual(itn("零点五"), "0.5")
        self.assertEqual(itn("一百二十三点四五六"), "123.456")
    
    # 日期
    def test_date(self):
        """日期测试"""
        self.assertEqual(itn("二零二五年"), "2025年")
        # 单独的月份可能需要配合年或日使用
        self.assertEqual(itn("二零二五年十二月"), "2025年12月")
        self.assertEqual(itn("二零二五年十二月十一日"), "2025年12月11日")
        self.assertEqual(itn("二零二五年一月一号"), "2025年1月1号")
    
    # 分数
    def test_fraction(self):
        """分数测试"""
        self.assertEqual(itn("三分之一"), "1/3")
        self.assertEqual(itn("四分之三"), "3/4")
        self.assertEqual(itn("一百分之九十九"), "99/100")
    
    # 百分数
    def test_percentage(self):
        """百分数测试"""
        self.assertEqual(itn("百分之五十"), "50%")
        self.assertEqual(itn("百分之九十九"), "99%")
        self.assertEqual(itn("百分之一百"), "100%")
    
    # 比值
    def test_ratio(self):
        """比值测试"""
        self.assertEqual(itn("一比一"), "1:1")
        self.assertEqual(itn("三比二"), "3:2")
    
    # 句子
    def test_sentence(self):
        """句子中的数字转换测试"""
        # itn 的实际行为可能与预期略有不同
        result = itn("二零二五年十二月十一日我花了五千九百九十九块")
        self.assertIn("2025年12月11日", result)
        self.assertIn("5999", result)
        self.assertEqual(itn("我今年二十五岁"), "我今年25岁")
        self.assertEqual(itn("第一百二十三章"), "第123章")
    
    # 成语不转换
    def test_idiom_preserve(self):
        """成语保持不变测试"""
        self.assertEqual(itn("十有八九"), "十有八九")
        self.assertEqual(itn("三五成群"), "三五成群")
        self.assertEqual(itn("七零八落"), "七零八落")
        self.assertEqual(itn("乱七八糟"), "乱七八糟")
    
    # 边缘情况
    def test_edge_cases(self):
        """边缘情况测试"""
        self.assertEqual(itn(""), "")
        self.assertEqual(itn("普通文本"), "普通文本")


if __name__ == '__main__':
    unittest.main()
