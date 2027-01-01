import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_nvidia_ai_endpoints import ChatNVIDIA


ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")


def _create_llm(
    model_variable: str,
    max_completion_tokens: int,
    disable_reasoning: bool = False,
) -> ChatNVIDIA:
    api_key = os.getenv("NVIDIA_API_KEY")
    if not api_key:
        raise ValueError("NVIDIA_API_KEY is missing in .env")
    model = os.getenv(model_variable)
    if not model:
        raise ValueError(f"{model_variable} is missing in .env")
    return ChatNVIDIA(
        model=model,
        nvidia_api_key=api_key,
        temperature=0.2,
        max_completion_tokens=max_completion_tokens,
        timeout=180,
        model_kwargs=(
            {"chat_template_kwargs": {"enable_thinking": False}}
            if disable_reasoning else {}
        ),
    )


def create_creator_llm() -> ChatNVIDIA:
    return _create_llm(
        "NVIDIA_CREATOR_MODEL",
        max_completion_tokens=4096,
        disable_reasoning=True,
    )


def create_player_llm() -> ChatNVIDIA:
    return _create_llm("NVIDIA_PLAYER_MODEL", max_completion_tokens=1024)
