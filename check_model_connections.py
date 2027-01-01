import os
import sys

from dotenv import load_dotenv
from langchain_nvidia_ai_endpoints import ChatNVIDIA

from config import ROOT


MODELS = (
    ("Creator", "NVIDIA_CREATOR_MODEL"),
    ("Player", "NVIDIA_PLAYER_MODEL"),
)


def main() -> int:
    load_dotenv(ROOT / ".env")
    api_key = os.getenv("NVIDIA_API_KEY")
    all_succeeded = True

    for label, variable in MODELS:
        model_id = os.getenv(variable)
        print(f"Testing {label} model: {model_id or f'{variable} (missing)'}")
        if not model_id:
            print(f"  FAILED: {variable} is missing in .env")
            all_succeeded = False
            continue
        if not api_key:
            print("  FAILED: NVIDIA_API_KEY is missing in .env")
            all_succeeded = False
            continue

        try:
            model = ChatNVIDIA(
                model=model_id,
                nvidia_api_key=api_key,
                temperature=0.2,
                max_completion_tokens=16,
            )
            model.invoke("Reply with the single word connected.")
        except Exception as exc:
            message = str(exc).replace(api_key, "<redacted>")
            print(f"  FAILED: {message}")
            all_succeeded = False
        else:
            print("  SUCCEEDED: model responded to the test request")

    if not all_succeeded:
        print("At least one model failed; do not start training yet.")
        return 1
    print("Both configured NVIDIA models are reachable.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
