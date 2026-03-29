#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Retry Handler - Gold Tier AI Employee

Decorator for automatic retry with exponential backoff.

Usage:
    @with_retry(max_attempts=3, base_delay=2)
    def my_function():
        pass
"""

import time
import logging
from functools import wraps

logger = logging.getLogger('RetryHandler')


def with_retry(max_attempts=3, base_delay=1, max_delay=60, exceptions=None):
    """
    Decorator for automatic retry with exponential backoff.
    
    Args:
        max_attempts: Maximum retry attempts (default: 3)
        base_delay: Initial delay in seconds (default: 1)
        max_delay: Maximum delay cap in seconds (default: 60)
        exceptions: Tuple of exceptions to catch (default: all exceptions)
    
    Returns:
        Decorated function with retry logic
    
    Example:
        @with_retry(max_attempts=3, base_delay=2, exceptions=(ConnectionError, TimeoutError))
        def call_api():
            # API call that might fail
            pass
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                    
                except (exceptions or Exception) as e:
                    last_exception = e
                    
                    # Don't retry on last attempt
                    if attempt == max_attempts:
                        logger.error(f'All {max_attempts} attempts failed for {func.__name__}')
                        raise
                    
                    # Calculate delay with exponential backoff
                    delay = min(base_delay * (2 ** (attempt - 1)), max_delay)
                    
                    # Add jitter (±10%)
                    import random
                    jitter = delay * 0.1 * (2 * random.random() - 1)
                    delay += jitter
                    
                    logger.warning(
                        f'Attempt {attempt}/{max_attempts} failed for {func.__name__}: {e}. '
                        f'Retrying in {delay:.1f}s...'
                    )
                    
                    time.sleep(delay)
            
            # Should never reach here, but just in case
            if last_exception:
                raise last_exception
                
        return wrapper
    return decorator


# Pre-configured retry decorators for common use cases
api_retry = with_retry(
    max_attempts=3,
    base_delay=2,
    max_delay=30,
    exceptions=(ConnectionError, TimeoutError)
)

file_operation_retry = with_retry(
    max_attempts=3,
    base_delay=1,
    max_delay=10,
    exceptions=(IOError, PermissionError)
)

database_retry = with_retry(
    max_attempts=5,
    base_delay=1,
    max_delay=60,
    exceptions=(ConnectionError, TimeoutError, OSError)
)


if __name__ == '__main__':
    # Test the retry decorator
    import random
    
    call_count = 0
    
    @with_retry(max_attempts=3, base_delay=0.1)
    def flaky_function():
        global call_count
        call_count += 1
        if call_count < 3:
            raise ValueError(f'Simulated failure (attempt {call_count})')
        return 'Success!'
    
    try:
        result = flaky_function()
        print(f'✓ Result: {result}')
        print(f'✓ Total attempts: {call_count}')
    except Exception as e:
        print(f'✗ Failed: {e}')
