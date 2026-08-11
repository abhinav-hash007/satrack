import asyncio
from functools import wraps
from typing import Any, Callable, TypeVar

from loguru import logger
F = TypeVar("F", bound=Callable[..., Any])

def aync_to_sync(func: F) -> F: #input is some function and the output type will be same as the input 
  @wraps(func)
  def wrapper(*args: Any, **kwargs: Any) -> Any: #args = positional arguments ke liye and kwargs =  keyword arguments ke liye, return type could be anything
    return asyncio.run(func(*args, **kwargs))

  return wrapper