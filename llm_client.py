import os

from dotenv import load_dotenv
from ollama import Client


# Load configuration from .env
load_dotenv()

def check_llm_readiness() -> dict:
    """
    Check whether the configured LLM provider
    is available before generating an assessment.
    """

    provider = os.getenv(
        "LLM_PROVIDER", "ollama"
    ).lower()

    model = os.getenv(
        "LLM_MODEL", "qwen2.5:1.5b"
    )

    if provider == "ollama":

        try:
            client = Client(
                host="http://localhost:11434",
                timeout=10
            )

            # Check whether Ollama server is responding
            models_response = client.list()

            # Extract downloaded model names
            available_models = [
                item.model
                for item in models_response.models
            ]

            # Check whether our selected model exists
            if model not in available_models:

                return {
                    "ready": False,
                    "message": (
                        f"Model '{model}' is not available locally."
                    )
                }

            return {
                "ready": True,
                "message": (
                    f"Ollama is available. Model '{model}' found."
                )
            }

        except Exception as error:

            return {
                "ready": False,
                "message": (
                    "Unable to connect to Ollama: "
                    + type(error).__name__
                )
            }

    return {
        "ready": False,
        "message": (
            f"Readiness check not implemented "
            f"for provider '{provider}'."
        )
    }

def generate_ai_analysis(prompt: str) -> str:
    """
    Generate AI analysis using the configured LLM provider.

    The calling application does not need to know
    which provider is being used.
    """

    provider = os.getenv("LLM_PROVIDER", "ollama").lower()
    model = os.getenv("LLM_MODEL", "qwen2.5:1.5b")

    if provider == "ollama":
        return generate_with_ollama(prompt, model)

    elif provider == "openai":
        raise NotImplementedError(
            "OpenAI integration will be added later."
        )

    elif provider == "gemini":
        raise NotImplementedError(
            "Gemini integration will be added later."
        )

    elif provider == "groq":
        raise NotImplementedError(
            "Groq integration will be added later."
        )

    else:
        raise ValueError(
            f"Unsupported LLM provider: {provider}"
        )


def generate_with_ollama(prompt: str, model: str) -> str:
    """
    Generate text using a locally running Ollama model.
    """

    client = Client(
        host="http://localhost:11434",
        timeout=120
    )

    response = client.chat(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an experienced Director "
                    "of Quality Engineering. "
                    "Analyze software release risks using "
                    "only the evidence provided. "
                    "Do not invent metrics, defects, "
                    "incidents, or business impacts. "
                    "Do not automatically approve releases."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={
            "temperature": 0.2,
            "num_ctx": 2048,
            "num_predict": 500
        },
        keep_alive=0
    )

    return response.message.content or ""


# Test the provider independently
if __name__ == "__main__":

    test_prompt = """
You are assisting a Director of Quality Engineering.

Analyze the following release metrics:

- Test Pass Rate: 85%
- Open Critical Defects: 2
- Open High-Severity Defects: 8
- Automation Coverage: 65%
- Production Incidents: 4

Identify exactly THREE release quality concerns.

For each concern provide:

1. Evidence:
   Reference the supplied metric.

2. Potential Impact:
   Explain what could happen.
   Do not present hypothetical impacts as confirmed facts.

3. Immediate Mitigation:
   Recommend one practical action before release.

Rules:
- Do not invent additional metrics.
- Do not recommend 100% automation coverage.
- Do not assume security breaches or financial losses.
- Do not independently approve the release.
- Keep the complete response under 250 words.
"""

    print("Connecting to configured LLM provider...")

    try:
        result = generate_ai_analysis(test_prompt)

        print("\nAI RELEASE RISK ANALYSIS")
        print("------------------------")
        print(result)

    except Exception as error:
        print("\nLLM CONNECTION FAILED")
        print("Error type:", type(error).__name__)
        print("Error:", str(error))