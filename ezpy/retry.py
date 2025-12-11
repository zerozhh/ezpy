# coding: utf-8
"""
重试装饰器（指数退避）

支持：
• 自动重试
• 指数退避
• 自定义异常类型
• 重试回调

示例：
>>> from ezpy import retry
>>> @retry(max_attempts=3)
... def unstable_func():
...     # 可能失败的操作
...     pass
"""

from __future__ import annotations

__all__ = ['retry', 'Retry']

import time
import random
import functools
from typing import Callable, Optional, Type, Tuple, Any, Union, TypeVar

F = TypeVar('F', bound=Callable[..., Any])

# 默认可重试异常
_DEFAULT_EXCEPTIONS: Tuple[Type[BaseException], ...] = (Exception,)


class RetryError(Exception):
    """重试耗尽异常"""
    
    def __init__(self, message: str, attempts: int, last_exception: BaseException):
        super().__init__(message)
        self.attempts = attempts
        self.last_exception = last_exception


def retry(
    max_attempts: int = 3,
    delay: float = 1.0,
    backoff: float = 2.0,
    max_delay: float = 60.0,
    jitter: bool = True,
    exceptions: Union[Type[BaseException], Tuple[Type[BaseException], ...]] = None,
    on_retry: Optional[Callable[[int, BaseException], None]] = None,
    reraise: bool = True,
) -> Callable[[F], F]:
    """
    重试装饰器

    参数
    ----
    max_attempts : int
        最大重试次数，默认 3
    delay : float
        初始延迟秒数，默认 1.0
    backoff : float
        延迟倍增因子，默认 2.0
    max_delay : float
        最大延迟秒数，默认 60.0
    jitter : bool
        是否添加随机抖动，默认 True
    exceptions : type or tuple of types
        需要重试的异常类型，默认 Exception
    on_retry : callable, optional
        重试时的回调函数，接收 (attempt, exception)
    reraise : bool
        重试耗尽后是否重新抛出异常

    返回
    ----
    Callable
        装饰器函数

    示例
    ----
    >>> @retry(max_attempts=3, delay=1.0)
    ... def fetch_data():
    ...     response = requests.get(url)
    ...     response.raise_for_status()
    ...     return response.json()
    """
    if exceptions is None:
        exceptions = _DEFAULT_EXCEPTIONS
    elif isinstance(exceptions, type):
        exceptions = (exceptions,)
    
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            current_delay = delay
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    # 最后一次尝试不需要延迟
                    if attempt == max_attempts:
                        break
                    
                    # 回调
                    if on_retry:
                        try:
                            on_retry(attempt, e)
                        except Exception:
                            pass
                    
                    # 计算延迟
                    wait_time = current_delay
                    if jitter:
                        wait_time = wait_time * (0.5 + random.random())
                    wait_time = min(wait_time, max_delay)
                    
                    time.sleep(wait_time)
                    
                    # 指数退避
                    current_delay = min(current_delay * backoff, max_delay)
            
            # 重试耗尽
            if reraise and last_exception:
                raise last_exception
            
            raise RetryError(
                f'Failed after {max_attempts} attempts',
                attempts=max_attempts,
                last_exception=last_exception,
            )
        
        # 添加元信息
        wrapper.max_attempts = max_attempts
        wrapper.delay = delay
        wrapper.backoff = backoff
        
        return wrapper
    
    return decorator


class Retry:
    """
    重试上下文管理器

    示例
    ----
    >>> with Retry(max_attempts=3) as r:
    ...     for attempt in r:
    ...         try:
    ...             result = risky_operation()
    ...             break
    ...         except Exception as e:
    ...             r.retry(e)
    """
    
    def __init__(
        self,
        max_attempts: int = 3,
        delay: float = 1.0,
        backoff: float = 2.0,
        max_delay: float = 60.0,
        jitter: bool = True,
    ):
        self.max_attempts = max_attempts
        self.delay = delay
        self.backoff = backoff
        self.max_delay = max_delay
        self.jitter = jitter
        
        self._attempt = 0
        self._current_delay = delay
        self._last_exception = None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        return False
    
    def __iter__(self):
        self._attempt = 0
        self._current_delay = self.delay
        return self
    
    def __next__(self):
        self._attempt += 1
        if self._attempt > self.max_attempts:
            raise StopIteration
        return self._attempt
    
    def retry(self, exception: BaseException = None) -> bool:
        """
        标记需要重试

        参数
        ----
        exception : BaseException, optional
            触发重试的异常

        返回
        ----
        bool
            是否还有重试机会
        """
        self._last_exception = exception
        
        if self._attempt >= self.max_attempts:
            return False
        
        # 计算延迟
        wait_time = self._current_delay
        if self.jitter:
            wait_time = wait_time * (0.5 + random.random())
        wait_time = min(wait_time, self.max_delay)
        
        time.sleep(wait_time)
        
        # 指数退避
        self._current_delay = min(self._current_delay * self.backoff, self.max_delay)
        
        return True
    
    @property
    def attempt(self) -> int:
        """当前尝试次数"""
        return self._attempt
    
    @property
    def last_exception(self) -> Optional[BaseException]:
        """最后一次异常"""
        return self._last_exception

