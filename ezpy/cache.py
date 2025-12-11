# coding: utf-8
"""
内存缓存装饰器

支持：
• 函数结果缓存
• TTL 过期时间
• 最大缓存数量
• 手动清除

示例：
>>> from ezpy import cache
>>> @cache(ttl=60)
... def expensive_func(x):
...     return x * 2
>>> expensive_func(10)  # 计算
>>> expensive_func(10)  # 缓存命中
"""

from __future__ import annotations

__all__ = ['cache', 'lru_cache', 'clear_cache']

import time
import functools
from typing import Callable, Optional, Any, Dict, TypeVar
from collections import OrderedDict

F = TypeVar('F', bound=Callable[..., Any])

# 全局缓存存储
_CACHES: Dict[str, 'CacheStore'] = {}


class CacheStore:
    """缓存存储"""
    
    def __init__(self, maxsize: Optional[int] = None, ttl: Optional[float] = None):
        self.maxsize = maxsize
        self.ttl = ttl
        self.cache: OrderedDict = OrderedDict()
        self.timestamps: Dict = {}
    
    def get(self, key: str) -> tuple:
        """获取缓存，返回 (found, value)"""
        if key not in self.cache:
            return (False, None)
        
        # 检查过期
        if self.ttl is not None:
            timestamp = self.timestamps.get(key, 0)
            if time.time() - timestamp > self.ttl:
                self.delete(key)
                return (False, None)
        
        # LRU: 移到末尾
        self.cache.move_to_end(key)
        return (True, self.cache[key])
    
    def set(self, key: str, value: Any) -> None:
        """设置缓存"""
        # 如果已存在，先删除
        if key in self.cache:
            del self.cache[key]
        
        # 检查容量
        if self.maxsize is not None:
            while len(self.cache) >= self.maxsize:
                oldest_key = next(iter(self.cache))
                self.delete(oldest_key)
        
        self.cache[key] = value
        self.timestamps[key] = time.time()
    
    def delete(self, key: str) -> None:
        """删除缓存"""
        self.cache.pop(key, None)
        self.timestamps.pop(key, None)
    
    def clear(self) -> None:
        """清空缓存"""
        self.cache.clear()
        self.timestamps.clear()
    
    @property
    def size(self) -> int:
        return len(self.cache)


def cache(
    ttl: Optional[float] = None,
    maxsize: Optional[int] = 128,
    key_func: Optional[Callable] = None,
) -> Callable[[F], F]:
    """
    缓存装饰器

    参数
    ----
    ttl : float, optional
        缓存过期时间（秒），默认永不过期
    maxsize : int, optional
        最大缓存数量，默认 128
    key_func : callable, optional
        自定义缓存键生成函数

    返回
    ----
    Callable
        装饰器函数

    示例
    ----
    >>> @cache(ttl=60)
    ... def fetch_data(url):
    ...     return requests.get(url).json()
    """
    def decorator(func: F) -> F:
        store = CacheStore(maxsize=maxsize, ttl=ttl)
        cache_name = f'{func.__module__}.{func.__qualname__}'
        _CACHES[cache_name] = store
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # 生成缓存键
            if key_func:
                key = key_func(*args, **kwargs)
            else:
                key = _make_key(args, kwargs)
            
            # 尝试获取缓存
            found, value = store.get(key)
            if found:
                return value
            
            # 计算结果
            result = func(*args, **kwargs)
            store.set(key, result)
            return result
        
        # 添加控制方法
        wrapper.cache_clear = store.clear
        wrapper.cache_info = lambda: {
            'size': store.size,
            'maxsize': store.maxsize,
            'ttl': store.ttl,
        }
        
        return wrapper
    
    return decorator


def _make_key(args: tuple, kwargs: dict) -> str:
    """生成缓存键"""
    key_parts = [repr(arg) for arg in args]
    key_parts.extend(f'{k}={repr(v)}' for k, v in sorted(kwargs.items()))
    return ':'.join(key_parts)


def lru_cache(maxsize: int = 128) -> Callable[[F], F]:
    """
    LRU 缓存装饰器（functools.lru_cache 的简化封装）

    参数
    ----
    maxsize : int
        最大缓存数量

    返回
    ----
    Callable
        装饰器函数

    示例
    ----
    >>> @lru_cache(100)
    ... def fib(n):
    ...     if n < 2:
    ...         return n
    ...     return fib(n-1) + fib(n-2)
    """
    return cache(maxsize=maxsize)


def clear_cache(name: Optional[str] = None) -> int:
    """
    清除缓存

    参数
    ----
    name : str, optional
        缓存名称（函数的完整限定名），None 表示清除所有

    返回
    ----
    int
        清除的缓存数量
    """
    if name is None:
        count = sum(store.size for store in _CACHES.values())
        for store in _CACHES.values():
            store.clear()
        return count
    
    if name in _CACHES:
        count = _CACHES[name].size
        _CACHES[name].clear()
        return count
    
    return 0

