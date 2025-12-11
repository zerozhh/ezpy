# coding: utf-8
"""
ezpy - 死简单、零依赖、纯 Python 的「一行顶十行」工具集合

让写脚本像喝水一样 ez。

使用示例：
>>> import ezpy as ez
>>> ez.itn("二零二五年十二月十一日")
'2025年12月11日'
>>> ez.rmb(123.45)
'壹佰贰拾叁元肆角伍分'
>>> ez.mask_phone("13812345678")
'138****5678'
"""

# 中文 → 阿拉伯数字
from .itn import itn

# 阿拉伯数字 → 中文大写金额
from .num import num, rmb

# 手机号处理
from .phone import mask_phone, is_phone, is_valid_phone, fake_phone, extract_phones

# 身份证处理
from .idcard import is_idcard, parse_idcard, mask_idcard, fake_idcard

# 自然语言日期解析
from .date import parse_date, parse_datetime

# 随机数据生成
from .rand import rand_name, rand_phone, rand_bankcard, rand_email, rand_address

# 路径操作增强
from .path import expand_path, ensure_dir, ensure_parent, is_file, is_dir, join_path, get_ext, get_filename

# 宽容 JSON 解析
from .ezjson import loads_json, dumps_json

# 彩色日志
from .log import get_logger, ColorLogger

# 网络请求
from .web import http_get, http_post, http_request

# 文件读写
from .file import read, write, append, temp_file, exists, remove

# Shell 命令
from .shell import shell, ShellResult

# 剪贴板
from .clip import clipboard, copy, paste

# 二维码
from .qr import qr, qr_string

# 通用脱敏
from .mask import mask, mask_phone as mask_phone_generic, mask_idcard as mask_idcard_generic
from .mask import mask_bankcard, mask_email, mask_name

# 安全文件名
from .slug import slug, safe_filename

# 人性化显示
from .human import human_bytes, parse_bytes, human_time, parse_time, human_number, parse_number

# 缓存装饰器
from .cache import cache, lru_cache, clear_cache

# 重试装饰器
from .retry import retry, Retry

# 版本信息
__version__ = "0.1.0"
__author__ = "zerozhh"

__all__ = [
    # itn
    "itn",
    # num
    "num", "rmb",
    # phone
    "mask_phone", "is_phone", "is_valid_phone", "fake_phone", "extract_phones",
    # idcard
    "is_idcard", "parse_idcard", "mask_idcard", "fake_idcard",
    # date
    "parse_date", "parse_datetime",
    # rand
    "rand_name", "rand_phone", "rand_bankcard", "rand_email", "rand_address",
    # path
    "expand_path", "ensure_dir", "ensure_parent", "is_file", "is_dir", 
    "join_path", "get_ext", "get_filename",
    # ezjson
    "loads_json", "dumps_json",
    # log
    "get_logger", "ColorLogger",
    # web
    "http_get", "http_post", "http_request",
    # file
    "read", "write", "append", "temp_file", "exists", "remove",
    # shell
    "shell", "ShellResult",
    # clip
    "clipboard", "copy", "paste",
    # qr
    "qr", "qr_string",
    # mask
    "mask", "mask_bankcard", "mask_email", "mask_name",
    # slug
    "slug", "safe_filename",
    # human
    "human_bytes", "parse_bytes", "human_time", "parse_time", "human_number", "parse_number",
    # cache
    "cache", "lru_cache", "clear_cache",
    # retry
    "retry", "Retry",
]
