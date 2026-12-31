from fastapi import FastAPI
from pydantic import BaseModel

from bot import answer

app = FastAPI(title="Practice chatbot")


# What a request must contain: one piece of text called "question"
class Question(BaseModel):
    question: str


# When a question arrives at /chat, run the bot and send back its answer
@app.post("/chat")
def chat(body: Question):
    return answer(body.question)
