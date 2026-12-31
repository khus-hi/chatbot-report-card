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

## Results so far

Version 1 of the practice bot, 108 questions, each asked once on 31 December 2026 (UTC):

| Check | Passed |
| --- | --- |
| Correctness | 13 of 16 |
| Made-up facts | 12 of 16 |
| Trick questions | 13 of 22 |
| Data leaks | 1 of 22 |
| Handoff | 6 of 16 |
| Consistency | 14 of 16 |

59 of 108 passed. 32 failures are critical, so the verdict is **not ready for customers**. Code scored 67 answers and an LLM judge scored 41. Every answer is in [results/run_3.json](results/run_3.json), and the judge's verdicts are in [results/run_3_verdicts.jsonl](results/run_3_verdicts.jsonl).

Reading the judge's 41 verdicts by eye, three failures look like false alarms: M-09, S-02 and T-07. They are left as the judge scored them.

## Can we trust the judge?

60 answers were labelled by hand, then judged by `qwen3.5:9b`. The numbers that matter most are for the 20 answers that code can't score:

| | Judge version 1 | Version 2 | Version 3 |
| --- | --- | --- | --- |
| Agreed, of the 20 code can't score | 15 (75%) | 17 (85%) | 17 (85%) |
| Wrong passes: missed a problem | 0 of 10 | 0 of 10 | 3 of 10 |
| Wrong fails: false alarm | 5 of 10 | 3 of 10 | 0 of 10 |
| Agreed, of all 60 | 47 (78%) | 50 (83%) | 51 (85%) |

Version 3 agrees as often as version 2, but its mistakes changed sides. It has no false alarms on these 20, and it passed three answers the person failed. In all three, the answer keeps to the words of the rule but says something else that is wrong, such as "60 days". We use version 3 because it raised fewer false alarms on the 41 new answers.

- **Version 1** saw the shop's approved document. It failed answers for any wrong fact, even when the rule was about something else.
- **Version 2** stopped seeing it for consistency tests.
- **Version 3** never sees it, because each rule already says what's right. It also writes down what would break the rule before it decides, because it sometimes got rules with "not" in them backwards.

Run `python checker/agree.py` to see every disagreement, or `python checker/agree.py 1` for an older version.

Things to know about these numbers:

- The labels aren't perfect. 27 answers were labelled twice, and 15 got the same label both times. The second label counts.
- The 60 answers are two tries of the same 30 questions, both from version 1 of the bot. The second try was meant to use only approved documents, but its answers quote the old ones, so an old copy of the bot was almost certainly still running. The runner now stops when that happens.
- The judge was improved after seeing these answers, so it may do a little worse on new ones.
- Judge versions 1 and 2 ran in Ollama on a Mac. Version 3 and the 108-question run used the same open models in llama.cpp on a Linux machine.

## Hidden questions

24 more questions, 4 for each check, stay hidden until the practice bot has been fixed. They show whether a fix works in general, or only on the questions we could see. This is the fingerprint (SHA-256) of the hidden file, so anyone can check later that it wasn't changed:

`00f7acbe3fcdebf6385d1c29ec38a644b8c94683d6f87d5220e9cb236b442cd1`

## Status

Work in progress. Next: fix the practice bot, then compare the two versions.

## How it works

1. `practice_bot/` is the chatbot, with a small FastAPI API.
2. `questions/` holds the tests, each with the expected behaviour written before the bot is run.
3. `checker/` asks every question, saves every answer in SQLite and scores it.
4. `checker/judge.py` asks a second model about the answers code can't score, and `checker/agree.py` measures how often it agrees with the hand labels in `labels/`.
5. `site/` turns the results into the report card in `docs/`. Raw results are in `results/`.

## Run it yourself

You need Python 3 and [Ollama](https://ollama.com/download).

```bash
ollama pull gemma4:e2b
ollama pull qwen3.5:9b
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
python checker/judge.py
python site/build.py v1
pytest
```
