

import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()

_client = None

def get_client():
    global _client

    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise RuntimeError("GEMINI_API_KEY not found in .env file.")

        _client = genai.Client(api_key=api_key)

    return _client


def generate_with_fallback(prompt):
    client = get_client()
    model_name = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

    for attempt in range(3):
        try:
            print(f"Sending request to Gemini using {model_name}...")

            response = client.interactions.create(
                model=model_name,
                input=prompt
            )

            return response.output_text or "Gemini returned an empty response."

        except Exception as e:
            message = str(e)

            if any(code in message for code in
                   ("503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED")):

                if attempt < 2:
                    wait_time = 10 * (attempt + 1)
                    print(f"Gemini is busy. Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    return "Gemini is temporarily busy. Please try again later."

            else:
                raise
