# model.py

import json
from openai import OpenAI


def allocate_with_ai(client: OpenAI, prompt: str) -> dict:
    """
    Call the OpenAI model with a prepared prompt and return the parsed JSON result.
    """
    response = client.chat.completions.create(
        model="gpt-4.1",          # or another model name if required
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": "You are a precise JSON-only engine for locker allocation. Follow the rules exactly."
            },
            {
                "role": "user",
                "content": prompt
            },
        ],
    )

    content = response.choices[0].message.content
    result = json.loads(content)
    return result
