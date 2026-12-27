import os

from dotenv import load_dotenv
from ollama import Client
from groq import Groq

load_dotenv()


# Shared system instructions
SYSTEM_PROMPT = (
    "You are an experienced Director of Quality Engineering. "
    "Analyze software release risks using only the evidence provided. "
    "Do not invent metrics, defects, incidents, or business impacts. "
    "Distinguish confirmed facts from possible impacts. "
    "Do not automatically approve releases."
)


def get_llm_config():
    """
    Read the configured LLM provider and model.
    """

    provider = os.getenv("LLM_PROVIDER", "ollama").strip().lower()
    model = os.getenv("LLM_MODEL", "qwen2.5:1.5b").strip()

    return provider, model


def check_llm_readiness() -> dict:
    """
    Check whether the configured LLM provider is available.

    This is a lightweight preflight check.
    It does not guarantee successful inference.
    """

    provider, model = get_llm_config()

    if provider == "ollama":
        try:
            client = Client(
                host="http://localhost:11434",
                timeout=10
            )

            models_response = client.list()

            available_models = [
                item.model
                for item in models_response.models
            ]

            if model not in available_models:
                return {
                    "ready": False,
                    "message": f"Ollama model '{model}' is not available."
                }

            return {
                "ready": True,
                "message": f"Ollama is available. Model '{model}' found."
            }

        except Exception as error:
            return {
                "ready": False,
                "message": (
                    "Unable to connect to Ollama: "
                    + type(error).__name__
                )
            }

    elif provider == "groq":

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            return {
                "ready": False,
                "message": "GROQ_API_KEY is missing."
            }

        try:
            client = Groq(
                api_key=api_key,
                timeout=15
            )

            models_response = client.models.list()

            available_models = [
                item.id
                for item in models_response.data
            ]

            if model not in available_models:
                return {
                    "ready": False,
                    "message": f"Groq model '{model}' is not available."
                }

            return {
                "ready": True,
                "message": f"Groq is available. Model '{model}' found."
            }

        except Exception as error:
            return {
                "ready": False,
                "message": (
                    "Unable to connect to Groq: "
                    + type(error).__name__
                )
            }

    return {
        "ready": False,
        "message": f"Unsupported LLM provider: {provider}"
    }


def generate_ai_analysis(prompt: str) -> str:
    """
    Generate AI analysis using the configured provider.
    """

    provider, model = get_llm_config()

    if provider == "ollama":
        return generate_with_ollama(prompt, model)

    elif provider == "groq":
        return generate_with_groq(prompt, model)

    else:
        raise ValueError(
            f"Unsupported LLM provider: {provider}"
        )


def generate_with_ollama(prompt: str, model: str) -> str:
    """
    Generate analysis using local Ollama.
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
                "content": SYSTEM_PROMPT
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

    content = response.message.content or ""

    if not content.strip():
        raise ValueError("Ollama returned an empty response.")

    return content


def generate_with_groq(prompt: str, model: str) -> str:
    """
    Generate analysis using Groq Cloud.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing.")

    client = Groq(
        api_key=api_key,
        timeout=120
    )

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=1000
    )

    content = response.choices[0].message.content or ""

    if not content.strip():
        raise ValueError("Groq returned an empty response.")

    return content


if __name__ == "__main__":

    provider, model = get_llm_config()

    print("Configured provider:", provider)
    print("Configured model:", model)

    readiness = check_llm_readiness()

    print("LLM Readiness:", readiness)

    if readiness["ready"]:

        test_prompt = (
            "Identify three important software release risks. "
            "For each risk, suggest one mitigation action. "
            "Keep the response concise."
        )

        try:
            result = generate_ai_analysis(test_prompt)

            print("\nAI RESPONSE")
            print("-----------")
            print(result)

        except Exception as error:
            print("\nLLM GENERATION FAILED")
            print("Error type:", type(error).__name__)
            print("Error:", str(error))