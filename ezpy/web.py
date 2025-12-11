# coding: utf-8
"""
极简网络请求封装（零依赖，使用标准库 urllib）

支持功能：
- GET/POST 请求
- 自动重试
- 超时控制
- JSON 自动解析
- 简单的请求头处理

示例：
>>> from ezpy import http_get, http_post
>>> http_get("https://httpbin.org/get")
{'args': {}, ...}
>>> http_post("https://httpbin.org/post", json={"key": "value"})
{'json': {'key': 'value'}, ...}
"""

__all__ = ['http_get', 'http_post', 'http_request']

import json
import time
import ssl
from typing import Any, Dict, Optional, Union
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from urllib.parse import urlencode

# 默认请求头
_DEFAULT_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

# 默认超时（秒）
_DEFAULT_TIMEOUT = 30

# 默认重试次数
_DEFAULT_RETRIES = 3


def http_request(
    url: str,
    *,
    method: str = 'GET',
    params: Dict = None,
    data: Any = None,
    json_data: Any = None,
    headers: Dict = None,
    timeout: int = _DEFAULT_TIMEOUT,
    retries: int = _DEFAULT_RETRIES,
    retry_delay: float = 1.0,
    verify_ssl: bool = True,
) -> Union[Dict, str]:
    """
    发送 HTTP 请求
    
    Args:
        url: 请求 URL
        method: 请求方法，GET/POST/PUT/DELETE
        params: URL 查询参数
        data: 请求体数据（form 格式）
        json_data: 请求体数据（JSON 格式）
        headers: 自定义请求头
        timeout: 超时秒数
        retries: 重试次数
        retry_delay: 重试间隔秒数
        verify_ssl: 是否验证 SSL 证书
        
    Returns:
        响应数据（自动解析 JSON，否则返回文本）
        
    Examples:
        >>> http_request("https://httpbin.org/get")
        {'args': {}, ...}
    """
    # 合并请求头
    final_headers = dict(_DEFAULT_HEADERS)
    if headers:
        final_headers.update(headers)
    
    # URL 参数
    if params:
        separator = '&' if '?' in url else '?'
        url = url + separator + urlencode(params)
    
    # 请求体
    body = None
    if json_data is not None:
        body = json.dumps(json_data).encode('utf-8')
        final_headers['Content-Type'] = 'application/json; charset=utf-8'
    elif data is not None:
        if isinstance(data, dict):
            body = urlencode(data).encode('utf-8')
            final_headers['Content-Type'] = 'application/x-www-form-urlencoded'
        elif isinstance(data, (bytes, bytearray)):
            body = data
        else:
            body = str(data).encode('utf-8')
    
    # 创建请求
    request = Request(url, data=body, headers=final_headers, method=method.upper())
    
    # SSL 上下文
    ssl_context = None
    if not verify_ssl:
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
    
    # 重试逻辑
    last_error = None
    for attempt in range(retries):
        try:
            with urlopen(request, timeout=timeout, context=ssl_context) as response:
                content = response.read()
                charset = response.headers.get_content_charset() or 'utf-8'
                text = content.decode(charset)
                
                # 尝试解析 JSON
                content_type = response.headers.get('Content-Type', '')
                if 'json' in content_type or text.strip().startswith(('{', '[')):
                    try:
                        return json.loads(text)
                    except json.JSONDecodeError:
                        pass
                
                return text
                
        except HTTPError as e:
            last_error = e
            # 4xx 错误不重试
            if 400 <= e.code < 500:
                break
        except (URLError, TimeoutError) as e:
            last_error = e
        
        # 重试延迟
        if attempt < retries - 1:
            time.sleep(retry_delay * (attempt + 1))
    
    # 返回错误信息
    if last_error:
        if isinstance(last_error, HTTPError):
            try:
                error_text = last_error.read().decode('utf-8')
                return {'error': True, 'code': last_error.code, 'message': error_text}
            except Exception:
                return {'error': True, 'code': last_error.code, 'message': str(last_error)}
        return {'error': True, 'message': str(last_error)}
    
    return {'error': True, 'message': 'Unknown error'}


def http_get(
    url: str,
    *,
    params: Dict = None,
    headers: Dict = None,
    timeout: int = _DEFAULT_TIMEOUT,
    retries: int = _DEFAULT_RETRIES,
) -> Union[Dict, str]:
    """
    发送 GET 请求
    
    Args:
        url: 请求 URL
        params: URL 查询参数
        headers: 自定义请求头
        timeout: 超时秒数
        retries: 重试次数
        
    Returns:
        响应数据
        
    Examples:
        >>> http_get("https://httpbin.org/get", params={"key": "value"})
        {'args': {'key': 'value'}, ...}
    """
    return http_request(
        url,
        method='GET',
        params=params,
        headers=headers,
        timeout=timeout,
        retries=retries,
    )


def http_post(
    url: str,
    *,
    data: Any = None,
    json: Any = None,
    params: Dict = None,
    headers: Dict = None,
    timeout: int = _DEFAULT_TIMEOUT,
    retries: int = _DEFAULT_RETRIES,
) -> Union[Dict, str]:
    """
    发送 POST 请求
    
    Args:
        url: 请求 URL
        data: 请求体数据（form 格式）
        json: 请求体数据（JSON 格式）
        params: URL 查询参数
        headers: 自定义请求头
        timeout: 超时秒数
        retries: 重试次数
        
    Returns:
        响应数据
        
    Examples:
        >>> http_post("https://httpbin.org/post", json={"key": "value"})
        {'json': {'key': 'value'}, ...}
    """
    return http_request(
        url,
        method='POST',
        params=params,
        data=data,
        json_data=json,
        headers=headers,
        timeout=timeout,
        retries=retries,
    )

