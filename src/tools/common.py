import json
import logging
import time
from functools import wraps
from pathlib import Path
import re

DATA = Path(__file__).resolve().parents[2] / 'data' / 'structured_data'
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s')
logger = logging.getLogger('knowledgehub.tools')

def load(name):
    return json.loads((DATA / name).read_text(encoding='utf-8'))

def tracked(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        status, error = 'ok', None
        try:
            result = fn(*args, **kwargs)
            if not result.get('ok', False):
                status, error = 'error', result.get('error_code')
            return result
        except Exception as exc:
            status, error = 'error', type(exc).__name__
            raise
        finally:
            logger.info('tool=%s arguments=%s status=%s duration_ms=%.1f error_code=%s',
                        fn.__name__, {'args': args, 'kwargs': kwargs}, status,
                        (time.perf_counter()-start)*1000, error)
    return wrapper

def normalize_id(value):
    value = re.sub(r"[\s-]+", "", value.strip().upper())
    match = re.fullmatch(r"(CLM|POLICY|POL)(\d+)", value)

    if not match:
        raise ValueError("Invalid ID")

    return f"{match.group(1)}-{match.group(2)}"