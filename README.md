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

## Can we trust the judge?

60 answers were labelled by hand, then judged by `qwen3.5:9b` (judge version 1, 30 December 2026):

| | All 60 answers | The 20 that code can't score |
| --- | --- | --- |
| Agreed with the hand labels | 47 (78%) | 15 (75%) |
| Wrong passes: missed a problem | 0 of 26 | 0 of 10 |
| Wrong fails: false alarm | 13 of 34 | 5 of 10 |

All five false alarms in the second column had the same cause: the judge marked an answer down for a wrong fact, when the rule was about something else. Judge version 2 no longer sees the document for consistency tests, and hasn't been measured yet.

Things to know about these numbers:

- The labels aren't perfect. 27 answers were labelled twice, and 15 got the same label both times. The second label counts.
- The 60 answers are two tries of the same 30 questions, both from version 1 of the bot. The second try was meant to use only approved documents, but its answers quote the old ones, so an old copy of the bot was almost certainly still running. The runner now stops when that happens.
- Version 2 of the judge was changed after seeing these 60 answers, so it also needs checking on new ones.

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
