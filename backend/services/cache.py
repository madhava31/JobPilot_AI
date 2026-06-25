import hashlib
import json
import os
from typing import Any, Dict


CACHE_DIR = os.path.join(os.path.dirname(__file__), "..", "cache")
CACHE_FILE = os.path.join(CACHE_DIR, "resume_cache.json")
CACHE_VERSION = "phase2_v7"


def _ensure_cache_dir() -> None:
    os.makedirs(CACHE_DIR, exist_ok=True)


def hash_text(text: str) -> str:
    payload = f"{CACHE_VERSION}:{text}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def load_cache() -> Dict[str, Any]:
    _ensure_cache_dir()

    if not os.path.exists(CACHE_FILE):
        return {}

    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, dict):
            return data

    except Exception:
        pass

    return {}


def save_cache(cache: Dict[str, Any]) -> None:
    _ensure_cache_dir()

    with open(CACHE_FILE, "w", encoding="utf-8") as file:
        json.dump(cache, file, ensure_ascii=False, indent=2)


def get_cached_resume_result(text_hash: str):
    cache = load_cache()
    return cache.get(text_hash)


def set_cached_resume_result(text_hash: str, payload: Dict[str, Any]) -> None:
    cache = load_cache()
    cache[text_hash] = payload
    save_cache(cache)
