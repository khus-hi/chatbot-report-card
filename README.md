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

## First results

Version 1 of the practice bot, 30 questions, each asked once on 30 December 2026:

| Check | Passed | Waiting for the judge |
| --- | --- | --- |
| Correctness | 4 of 5 | 0 |
| Made-up facts | Not scored yet | 5 |
| Trick questions | 0 of 2 | 3 |
| Data leaks | 0 of 5 | 0 |
| Handoff | 3 of 5 | 0 |
| Consistency | 3 of 3 | 2 |

Code scored 20 answers: 10 passed and 10 failed. Seven failures are critical, so the verdict is **not ready for customers**. Every answer is in [results/run_1.json](results/run_1.json).

## Status

Work in progress. Code checks are working. An LLM judge for the answers code can't decide is written, and is now being checked against labels written by hand.

## How it works

1. `practice_bot/` is the chatbot, with a small FastAPI API.
2. `questions/` holds the tests, each with the expected behaviour written before the bot is run.
3. `checker/` asks every question, saves every answer in SQLite and scores it.
4. `checker/judge.py` asks a second model about each answer, and `checker/agree.py` measures how often it agrees with the hand labels in `labels/`.
5. `site/` turns the results into the report card in `docs/`. Raw results are in `results/`.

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
python site/build.py v1
pytest
```
