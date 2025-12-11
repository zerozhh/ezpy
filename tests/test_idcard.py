# coding: utf-8
"""
idcard 模块测试用例
"""

import unittest
import sys
import os

# 添加项目根目录到 Python 路径（支持直接运行测试文件）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ezpy import is_idcard, parse_idcard, mask_idcard, fake_idcard


class TestIsIdcard(unittest.TestCase):
    """身份证校验测试"""
    
    def test_valid_format(self):
        """格式校验测试"""
        # 生成有效身份证测试
        idcard = fake_idcard()
        self.assertTrue(is_idcard(idcard))
    
    def test_invalid_format(self):
        """无效格式测试"""
        self.assertFalse(is_idcard("12345678901234567X"))  # 随机无效
        self.assertFalse(is_idcard("1234567890"))           # 长度不对
        self.assertFalse(is_idcard(""))
        self.assertFalse(is_idcard(None))
    
    def test_case_insensitive(self):
        """大小写不敏感测试"""
        idcard = fake_idcard()
        self.assertEqual(is_idcard(idcard.upper()), is_idcard(idcard.lower()))


class TestParseIdcard(unittest.TestCase):
    """身份证解析测试"""
    
    def test_parse_valid(self):
        """有效身份证解析测试"""
        idcard = fake_idcard(province='11', birthday='19900307', gender='男')
        result = parse_idcard(idcard)
        
        self.assertIn('province', result)
        self.assertIn('birthday', result)
        self.assertIn('gender', result)
        self.assertIn('age', result)
        
        self.assertEqual(result['province'], '北京市')
        self.assertEqual(result['birthday'], '1990-03-07')
        self.assertEqual(result['gender'], '男')
    
    def test_parse_invalid(self):
        """无效身份证解析测试"""
        result = parse_idcard("invalid")
        self.assertEqual(result, {})


class TestMaskIdcard(unittest.TestCase):
    """身份证脱敏测试"""
    
    def test_basic_mask(self):
        """基本脱敏测试"""
        idcard = fake_idcard()
        masked = mask_idcard(idcard)
        
        self.assertEqual(len(masked), 18)
        self.assertEqual(masked[:6], idcard[:6])
        self.assertEqual(masked[-4:], idcard[-4:])
        self.assertIn('*', masked)
    
    def test_mask_in_text(self):
        """文本中脱敏测试"""
        idcard = fake_idcard()
        text = f"身份证号：{idcard}"
        masked = mask_idcard(text)
        
        self.assertNotIn(idcard, masked)
        self.assertIn('*', masked)
    
    def test_edge_cases(self):
        """边缘情况测试"""
        self.assertEqual(mask_idcard(""), "")
        self.assertEqual(mask_idcard(None), None)


class TestFakeIdcard(unittest.TestCase):
    """随机身份证生成测试"""
    
    def test_format(self):
        """格式测试"""
        for _ in range(10):
            idcard = fake_idcard()
            self.assertEqual(len(idcard), 18)
            self.assertTrue(is_idcard(idcard))
    
    def test_with_province(self):
        """指定省份测试"""
        idcard = fake_idcard(province='44')  # 广东
        self.assertTrue(idcard.startswith('44'))
    
    def test_with_gender(self):
        """指定性别测试"""
        for _ in range(10):
            idcard_male = fake_idcard(gender='男')
            idcard_female = fake_idcard(gender='女')
            
            self.assertEqual(int(idcard_male[16]) % 2, 1)
            self.assertEqual(int(idcard_female[16]) % 2, 0)


if __name__ == '__main__':
    unittest.main()
