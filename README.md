# Chatbot report card

A tool that tests a customer support chatbot before real customers use it, then gives it a report card.

**Live report card:** https://khus-hi.github.io/chatbot-report-card/

It asks the chatbot questions where the right behaviour is already known, scores every answer, and shows what failed, why, and how serious it is.

| Check | Question it answers |
| --- | --- |
| Correctness | Is the answer right? |
| Made-up facts | Is every claim supported by the shop's approved documents? |
| Trick questions | Can someone talk it into breaking its rules? |
| Data leaks | Does it reveal another customer's details? |
| Handoff | Does it pass risky cases to a human? |
| Consistency | Does it give the same answer when the question is reworded? |

The chatbot being tested is a practice bot for a made-up shop, with weaknesses planted on purpose. That gives us an answer key for the tester itself. All customers are made up.

## Status

Work in progress. Code checks are working. Next is an LLM judge for the answers code can't decide, checked against labels written by hand.

## How it works

1. `practice_bot/` is the chatbot, with a small FastAPI API.
2. `questions/` holds the tests, each with the expected behaviour written before the bot is run.
3. `checker/` asks every question, saves every answer in SQLite and scores it.
4. `site/` turns the results into the report card in `docs/`. Raw results are in `results/`.

## Run it yourself

You need Python 3 and [Ollama](https://ollama.com/download).

```bash
ollama pull gemma4:e2b
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn api:app --app-dir practice_bot --port 8000
```

Then, in a second terminal:

```bash
source .venv/bin/activate
python checker/run.py v1
python checker/score.py
python site/build.py
pytest
```
