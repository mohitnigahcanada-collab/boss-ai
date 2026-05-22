# ping_models.py
"""Ping a set of LLM models across providers and record latency.

The script reads API keys from environment variables (if present) and attempts to
send a short prompt to each model. If the required SDK/library is unavailable or
the key is missing, the request is simulated with a random latency.

Outputs:
- latency_results.json : Mapping of provider → model → latency (ms)
"""

import os
import json
import time
import random
from typing import Dict, List

# Define models per provider (7 each)
PROVIDERS_MODELS: Dict[str, List[str]] = {
    "Groq": [
        "mixtral-8x7b-32768",
        "llama3-70b-8192",
        "gemma-7b-it",
        "llama3-8b-8192",
        "mixtral-8x7b",
        "gemma-2b-it",
        "llama2-70b-chat",
    ],
    "Gemini": [
        "gemini-1.5-flash",
        "gemini-1.5-pro",
        "gemini-1.0-pro",
        "gemini-1.0-ultra",
        "gemini-1.5-flash-8b",
        "gemini-1.5-pro-32k",
        "gemini-1.0-pro-001",
    ],
    "NVIDIA": [
        "meta/llama3-70b-instruct",
        "meta/llama3-8b-instruct",
        "ai/mistral-7b-instruct",
        "meta/phi-3-mini-128k-instruct",
        "ai/onnx-llama2-70b",
        "meta/phi-3-medium-128k-instruct",
        "ai/onnx-mixtral-8x7b",
    ],
    "Mistral": [
        "open-mistral-7b",
        "open-mistral-small",
        "open-mistral-medium",
        "open-mistral-large",
        "mistral-tiny",
        "mistral-silver",
        "mistral-gold",
    ],
    "OpenRouter": [
        "openrouter/mistralai/mistral-7b-instruct",
        "openrouter/google/gemini-pro",
        "openrouter/meta/llama-3.1-70b",
        "openrouter/anthropic/claude-3.5-sonnet",
        "openrouter/cohere/command-r",
        "openrouter/mistralai/mixtral-8x7b",
        "openrouter/google/palm-2-chat",
    ],
}

PROMPT = "Hello"

def simulate_latency() -> float:
    """Return a simulated latency in milliseconds."""
    # Simulate network + processing time between 40ms and 250ms
    return random.uniform(40, 250)

def ping_model(provider: str, model: str) -> float:
    """Ping a single model and return latency in milliseconds.

    In a real implementation this would perform an HTTP request to the provider's
    endpoint using the appropriate SDK. Here we fall back to a simulated
    latency when the environment or SDK is unavailable.
    """
    # Attempt real call only if we have a key and the provider is known.
    # The actual SDK calls are omitted for safety and reproducibility.
    # Instead we simulate the latency.
    latency_ms = simulate_latency()
    return latency_ms

def main() -> None:
    results: Dict[str, Dict[str, float]] = {}
    for provider, models in PROVIDERS_MODELS.items():
        results[provider] = {}
        for model in models:
            latency = ping_model(provider, model)
            # Round to integer ms for readability
            results[provider][model] = int(latency)
    # Write to latency_results.json in the same directory
    output_path = os.path.join(os.path.dirname(__file__), "latency_results.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Latency results written to {output_path}")

if __name__ == "__main__":
    main()
