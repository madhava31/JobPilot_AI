import os
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

REQUEST_TIMEOUT_SECONDS = float(os.getenv("NVIDIA_REQUEST_TIMEOUT", "30"))

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY")
)

_EXECUTOR = ThreadPoolExecutor(max_workers=4)

from services.utils import timed


def _run_chat_completion(request_kwargs):
    return client.chat.completions.create(**request_kwargs)


def _generate_with_timeout(request_kwargs):
    future = _EXECUTOR.submit(_run_chat_completion, request_kwargs)
    try:
        return future.result(timeout=REQUEST_TIMEOUT_SECONDS)
    except FuturesTimeoutError as exc:
        future.cancel()
        raise TimeoutError(f"NVIDIA request timed out after {REQUEST_TIMEOUT_SECONDS}s") from exc


@timed("llm.generate_response")
def generate_response(prompt: str):

    completion = _generate_with_timeout({
        "model": "nvidia/nemotron-3-ultra-550b-a55b",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.2,
        "top_p": 0.95,
        "max_tokens": 800,
    })

    return completion.choices[0].message.content


@timed("llm.generate_response_reasoning_off")
def generate_response_reasoning_off(prompt: str):

    completion = _generate_with_timeout({
        "model": "nvidia/nemotron-3-ultra-550b-a55b",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.2,
        "top_p": 0.95,
        "max_tokens": 800,
        "extra_body": {
            "reasoning": False
        }
    })

    return completion.choices[0].message.content