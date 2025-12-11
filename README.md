# ezpy 🚀

> 死简单、零依赖、纯 Python 的「一行顶十行」工具集合

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)](#)

## ✨ 特性

- 🚫 **零依赖** - 仅使用 Python 3.8+ 标准库
- 📦 **一行调用** - `import ezpy as ez` 后一行搞定
- 🛡️ **永不崩溃** - 错误时返回原文本，不抛异常
- ⚡ **性能优先** - 10万条处理 ≤ 3秒

## 📥 安装

```bash
pip install ezpy
```

## 🎯 快速开始

```python
import ezpy as ez

ez.itn("二零二五年十二月")      # → "2025年12月"
ez.rmb(123.45)                  # → "壹佰贰拾叁元肆角伍分"
ez.mask_phone("13812345678")    # → "138****5678"
ez.parse_date("下周五")          # → "2025-12-19"
```

## 📚 模块速查

### itn - 中文数字转换
```python
ez.itn("二零二五年十二月十一日")  # → "2025年12月11日"
ez.itn("三分之一")                # → "1/3"
```

### num - 数字转中文大写
```python
ez.num(123)                      # → "壹佰贰拾叁"
ez.rmb(123.45)                   # → "壹佰贰拾叁元肆角伍分"
```

### phone - 手机号处理
```python
ez.mask_phone("13812345678")     # → "138****5678"
ez.is_phone("13812345678")       # → True
```

### idcard - 身份证处理
```python
ez.parse_idcard("110101199003077758")  # → {'province': '北京市', 'birthday': '1990-03-07', 'gender': '男'}
ez.mask_idcard("110101199003077758")   # → "110101********7758"
```

### date - 自然语言日期
```python
ez.parse_date("明天")            # → "2025-12-12"
ez.parse_date("3天后")           # → "2025-12-14"
```

### rand - 随机数据生成
```python
ez.rand_name()                   # → "张三"
ez.rand_phone()                  # → "13812345678"
```

### path - 路径操作
```python
ez.expand_path("~/Desktop")      # → "/Users/xxx/Desktop"
ez.ensure_dir("~/data/cache")    # 自动创建目录
```

### ezjson - 宽容 JSON
```python
ez.loads_json("{'name': 'test'}")  # → {'name': 'test'} 支持单引号
ez.loads_json("{key: 'value',}")   # → {'key': 'value'} 支持尾逗号
```

### log - 彩色日志
```python
log = ez.get_logger("myapp")
log.info("启动成功")             # 自动彩色输出
```

### web - HTTP 请求
```python
ez.http_get("https://api.example.com")  # → 自动重试、JSON 解析
ez.http_post("https://api.example.com", json={"key": "value"})
```

### file - 文件读写
```python
ez.write("~/test.txt", "hello")  # 自动创建父目录
ez.read("~/test.txt")            # → "hello"
```

### shell - 命令执行
```python
result = ez.shell("ls -la")      # → ShellResult(stdout="...", returncode=0)
if result.ok: print(result.stdout)
```

### clip - 剪贴板
```python
ez.copy("hello")                 # 复制到剪贴板
ez.paste()                       # → "hello" 从剪贴板读取
```

### qr - 二维码
```python
print(ez.qr("https://github.com"))  # 终端显示二维码
```

### mask - 通用脱敏
```python
ez.mask("13812345678", type="phone")      # → "138****5678"
ez.mask("test@example.com", type="email") # → "tes***@example.com"
```

### slug - 安全文件名
```python
ez.slug("你好世界 Hello")        # → "nhsj-hello"
ez.safe_filename("测试/文件.txt") # → "测试_文件.txt"
```

### human - 人性化显示
```python
ez.human_bytes(1536)             # → "1.5 KB"
ez.human_time(3665)              # → "1小时1分钟"
```

### cache - 缓存装饰器
```python
@ez.cache(ttl=60)
def expensive_func(x): return x * 2  # 结果缓存 60 秒
```

### retry - 重试装饰器
```python
@ez.retry(max_attempts=3)
def unstable_func(): pass        # 失败自动重试 3 次
```

## 🧪 测试

```bash
pytest tests/ -v
# 或
python -m unittest discover -s tests -v
```

## 🤝 贡献

欢迎 PR！请确保：零外部依赖、完整类型注解、测试覆盖 ≥ 20 用例。

## 📄 License

MIT License © 2025 zerozhh
