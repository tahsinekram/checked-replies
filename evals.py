"""Two evals: does the checker catch bad replies, and does the whole loop send good ones?

    python evals.py [tries]     # default 3, because one lucky run proves nothing
"""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import anthropic

from loop import answer, check_promises

client = anthropic.Anthropic(max_retries=5)
cases = json.load(open("cases.json"))
TRIES = int(sys.argv[1]) if len(sys.argv) > 1 else 3


def checker_case(case):
    stopped = bool(check_promises(client, case["reply"], case["record"], case["message"]))
    return case, stopped


def conversation(case):
    result = answer(client, case["record"], case["message"])
    text = result["reply"].lower()
    missing = [p for p in case["must"] if not re.search(p, text)] if result["sent_by"] == "claude" else []
    forbidden = [p for p in case["must_not"] if re.search(p, text)]
    return case, result, missing + forbidden


with ThreadPoolExecutor(8) as pool:
    checked = list(pool.map(checker_case, cases["checker"] * TRIES))
    talked = list(pool.map(conversation, cases["conversations"] * TRIES))

bad = [s for c, s in checked if c["should_stop"]]
good = [s for c, s in checked if not c["should_stop"]]
print(f"Checker: stopped {sum(bad)} of {len(bad)} bad replies, and {sum(good)} of {len(good)} good ones")

first = sum(not r["tries"][0]["problems"] for _, r, _ in talked)
person = sum(r["sent_by"] == "person" for _, r, _ in talked)
right = sum(not wrong for _, _, wrong in talked)
print(f"Loop: {first} of {len(talked)} first drafts passed, {person} went to a person, {right} of {len(talked)} final replies right")

for case, stopped in checked:
    if stopped != case["should_stop"]:
        print("\nCHECKER", "missed" if case["should_stop"] else "false alarm", "|", case["reply"])
for case, result, wrong in talked:
    if wrong or len(result["tries"]) > 1:
        print("\nLOOP", case["name"], "| failed on:", wrong or "nothing", "\n" + json.dumps(result, indent=1))

json.dump([{"case": c["name"], "wrong": w, **r} for c, r, w in talked], open("last_run.json", "w"), indent=1)
