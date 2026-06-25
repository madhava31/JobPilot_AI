import time
import functools


def timed(name: str = None):
    """Decorator that prints the wall-clock time a function takes."""
    def decorator(func):
        fname = name or func.__name__

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start = time.perf_counter()
            try:
                return func(*args, **kwargs)
            finally:
                end = time.perf_counter()
                duration = end - start
                print(f"[timing] {fname} took {duration:.3f}s")

        return wrapper

    return decorator
