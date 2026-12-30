# Checked replies

A small example of a reply loop where Claude writes, code owns the facts, and nothing unchecked reaches the customer.

The made-up shop here answers questions about orders. The order record is the truth. Claude only finds the words.

```
draft  ->  code checks the facts  ->  a second Claude looks for promises  ->  send
  ^                 |                              |
  +------ what was wrong, in plain words ----------+        3 tries, then a person
```

## Four choices

1. **Claude lists its facts before it writes.** Each one names a field in the record, so code can check it.
2. **Code checks first.** Wrong values and made-up numbers are caught without a model call.
3. **The checker must quote.** The second Claude can only stop a reply by copying the words it objects to. If the quote isn't in the reply, the objection is thrown out.
4. **There is always a way out.** After three bad drafts, or if Claude declines, the customer gets a safe message and a person takes over.

## Run it

```
pip install -r requirements.txt
python -m unittest      # no API key needed
python loop.py          # one conversation, with every try shown
python evals.py 5       # both evals, five tries each
```

Set `ANTHROPIC_API_KEY`, or sign in with `ant auth login`.

## Results

Eight conversations and ten labelled replies, five tries each, with Claude Opus 5.5 as the checker.

| Writer | First drafts that passed | Final replies right | Sent to a person |
|---|---|---|---|
| Claude Opus 5.5 | 40 of 40 | 40 of 40 | 0 |
| Claude Haiku 5.5 | 36 of 40 | 40 of 40 | 0 |

The checker stopped 25 of 25 bad replies and 0 of 25 good ones.

These cases are few, synthetic and fairly easy. They show the loop working, not how it would do in a real shop. I also loosened two test patterns after they failed replies that were correct.

## What the first run taught me

Claude told a customer "you have until June 10" and code stopped it, because June 10 wasn't in the record. The date was right. Claude had worked it out from the delivery date.

I could have loosened the check. Instead, the record now holds `return_by`, worked out by code. Those drafts passed on the first try after that. When a check keeps failing good answers, look at what the model wasn't given.
