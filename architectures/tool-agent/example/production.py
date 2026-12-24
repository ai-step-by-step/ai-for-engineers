"""What an agent needs when it leaves the notebook: wait for a person, one key for each action, an unknown result, a budget, and a switch.

python3 production.py      a request that waits, a stop in the middle, and a service that does not answer
There is no model here: a list of requests stands in for it. The state is in SQLite, so another process could continue.
"""
import json
import sqlite3

BUDGET = 2000  # tokens for each job
SCHEMA = """
CREATE TABLE jobs (id TEXT PRIMARY KEY, status TEXT, reason TEXT, tokens INTEGER DEFAULT 0);
CREATE TABLE actions (key TEXT PRIMARY KEY, job TEXT, request TEXT, shown TEXT, status TEXT, result TEXT);
CREATE TABLE switch (acting INTEGER);
INSERT INTO switch VALUES (1);
"""


class Unknown(Exception):
    """The service did not answer in time. The action may have been done."""


def open_store(path=":memory:"):
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db


def plan(db, job, requests, tokens=0):
    """Save each request with its own key before anything is done: the job and its number."""
    with db:
        db.execute("INSERT INTO jobs (id, status, tokens) VALUES (?, 'waiting for approval', ?)", (job, tokens))
        if tokens > BUDGET:
            return hand_over(db, job, "it used its budget")
        for number, (request, shown) in enumerate(requests, 1):
            db.execute("INSERT INTO actions (key, job, request, shown, status) VALUES (?, ?, ?, ?, 'waiting')", (f"{job}/{number}", job, json.dumps(request), shown))


def hand_over(db, job, reason):
    """A person receives it: it is in a list that somebody reads, and not only in a sentence for the user."""
    db.execute("UPDATE jobs SET status = 'for a person', reason = ? WHERE id = ?", (reason, job))


def decide(db, key, yes):
    """The button of the person. It can be pressed tomorrow, and only once."""
    with db:
        db.execute("UPDATE actions SET status = ? WHERE key = ? AND status = 'waiting'", ("approved" if yes else "rejected", key))


def work(db, service):
    """Does what is approved. Run it every minute, or after each decision. A stop in the middle does no harm."""
    # 'sent' is a request that was sent and has no result: the program stopped, or the service did not answer.
    for key, job, request in db.execute("SELECT key, job, request FROM actions WHERE status IN ('approved', 'sent')").fetchall():
        if not db.execute("SELECT acting FROM switch").fetchone()[0]:  # read before each action, and not once at the start
            return "switched off"
        with db:
            db.execute("UPDATE actions SET status = 'sent' WHERE key = ?", (key,))
        try:
            result = service(key, json.loads(request))  # the same key each time: the service does it once
        except Unknown:
            with db:
                hand_over(db, job, f"nobody knows if {key} was done")
            continue
        with db:
            db.execute("UPDATE actions SET status = 'done', result = ? WHERE key = ?", (result, key))
    with db:
        db.execute("""UPDATE jobs SET status = 'done', reason = NULL WHERE status != 'done' AND id IN (SELECT job FROM actions)
                      AND NOT EXISTS (SELECT 1 FROM actions WHERE job = jobs.id AND status NOT IN ('done', 'rejected'))""")
    return "worked"


class Payments:
    """A service that remembers the keys, as many real ones do. `silent`: how many times it does the work and does not answer."""

    def __init__(self, silent=0):
        self.done, self.silent = {}, silent

    def __call__(self, key, request):
        self.done.setdefault(key, request)
        if self.silent:
            self.silent -= 1
            raise Unknown
        return f"{request['action']} {request['order']}"


def show(db, title):
    print(title)
    for row in db.execute("SELECT id, status, reason FROM jobs"):
        print("   job", *[x for x in row if x])
    for row in db.execute("SELECT key, shown, status FROM actions"):
        print("      ", " | ".join(row))


if __name__ == "__main__":
    db, payments = open_store(), Payments(silent=1)
    plan(db, "message-1", [({"action": "cancel", "order": "B2002"}, "Cancel B2002 (Apron), in processing"), ({"action": "refund", "order": "B2001"}, "Refund 89 euros for B2001 (Blender), delivered 5 days ago")])
    show(db, "1. Two requests in one message, each one with its key")
    decide(db, "message-1/1", True)
    decide(db, "message-1/2", True)
    work(db, payments)
    show(db, "\n2. Approved the next day. The service did not answer the first one")
    work(db, payments)
    show(db, "\n3. It tried again, with the same key")
    print("\nReally done:", payments.done)
