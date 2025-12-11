# coding: utf-8
"""
安全执行 shell 命令

支持：
• 超时控制
• 返回 stdout/stderr/returncode
• 支持管道和重定向

示例：
>>> from ezpy import shell
>>> result = shell("echo hello")
>>> result.stdout
'hello\\n'
>>> result.ok
True
"""

from __future__ import annotations

__all__ = ['shell', 'ShellResult']

import subprocess
import shlex
from typing import Optional, Union
from dataclasses import dataclass


@dataclass
class ShellResult:
    """Shell 命令执行结果"""
    stdout: str
    stderr: str
    returncode: int
    
    @property
    def ok(self) -> bool:
        """命令是否成功执行"""
        return self.returncode == 0
    
    @property
    def output(self) -> str:
        """stdout 和 stderr 合并输出"""
        parts = []
        if self.stdout:
            parts.append(self.stdout)
        if self.stderr:
            parts.append(self.stderr)
        return '\n'.join(parts)
    
    def __bool__(self) -> bool:
        return self.ok
    
    def __str__(self) -> str:
        return self.stdout.strip() if self.stdout else ''


def shell(
    cmd: str,
    *,
    timeout: Optional[float] = None,
    cwd: Optional[str] = None,
    env: Optional[dict] = None,
    encoding: str = 'utf-8',
    shell_mode: bool = True,
) -> ShellResult:
    """
    执行 shell 命令

    参数
    ----
    cmd : str
        要执行的命令
    timeout : float, optional
        超时秒数，默认无限制
    cwd : str, optional
        工作目录
    env : dict, optional
        环境变量（与现有环境合并）
    encoding : str, optional
        输出编码，默认 UTF-8
    shell_mode : bool, optional
        是否使用 shell 模式（支持管道等），默认 True

    返回
    ----
    ShellResult
        包含 stdout, stderr, returncode 的结果对象

    示例
    ----
    >>> result = shell("ls -la")
    >>> if result.ok:
    ...     print(result.stdout)
    """
    if not cmd or not isinstance(cmd, str):
        return ShellResult(stdout='', stderr='Invalid command', returncode=-1)
    
    import os
    
    # 处理工作目录
    if cwd:
        cwd = os.path.expanduser(cwd)
        cwd = os.path.abspath(cwd)
    
    # 合并环境变量
    final_env = None
    if env:
        final_env = os.environ.copy()
        final_env.update(env)
    
    try:
        if shell_mode:
            process = subprocess.Popen(
                cmd,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=cwd,
                env=final_env,
            )
        else:
            args = shlex.split(cmd)
            process = subprocess.Popen(
                args,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=cwd,
                env=final_env,
            )
        
        stdout_bytes, stderr_bytes = process.communicate(timeout=timeout)
        
        return ShellResult(
            stdout=stdout_bytes.decode(encoding, errors='replace'),
            stderr=stderr_bytes.decode(encoding, errors='replace'),
            returncode=process.returncode,
        )
        
    except subprocess.TimeoutExpired:
        process.kill()
        return ShellResult(stdout='', stderr='Command timed out', returncode=-1)
    except FileNotFoundError:
        return ShellResult(stdout='', stderr='Command not found', returncode=-1)
    except Exception as e:
        return ShellResult(stdout='', stderr=str(e), returncode=-1)

