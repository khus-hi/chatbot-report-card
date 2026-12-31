"""Send one question to a chatbot's API and get its answer back."""

import httpx


def ask(url, question):
    response = httpx.post(url, json={"question": question}, timeout=120)
    response.raise_for_status()  # stop with a clear error if the bot failed
    return response.json()
