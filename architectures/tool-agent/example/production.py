"""What an agent needs when it leaves the notebook: wait for a person, one key for each action, an unknown result, a budget, and a switch.

python3 production.py      a request that waits, a service that does not answer, and a person who closes it
There is no model here: a list of requests stands in for it. The state is in SQLite, so another process can continue.
"""
import json
import sqlite3
import time

BUDGET = 2000            # tokens for each job
AGAIN = 60               # seconds before we ask again. It must be longer than the time limit of the call
TRIES = 3                # after these, a person looks
LOST = 300               # seconds. A message without an answer after them was lost in a stop
KEY_LIFE = 12 * 3600     # services forget the keys after some time. Look at the documentation of yours, and stay below it
SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, message TEXT, received REAL, answer TEXT, tokens INTEGER DEFAULT 0, stopped TEXT);
CREATE TABLE IF NOT EXISTS actions (key TEXT PRIMARY KEY, job TEXT, request TEXT, shown TEXT, status TEXT, reason TEXT, tries INTEGER DEFAULT 0, first_sent REAL, last_sent REAL);
CREATE TABLE IF NOT EXISTS switch (id INTEGER PRIMARY KEY, acting INTEGER);
INSERT OR IGNORE INTO switch VALUES (1, 1);
"""


class Refused(Exception):
    """The service, or our rules, said no. It was not done, and we know it."""


def open_store(path=":memory:"):
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db


# --- The agent proposes ---

def receive(db, job, message, now=time.time):
    """Returns False if this message arrived before. Then do not call the model, which could make another plan: tell the saved answer and the state."""
    with db:
        return db.execute("INSERT OR IGNORE INTO jobs (id, message, received) VALUES (?, ?, ?)", (job, message, now())).rowcount == 1


def spend(db, job, tokens):
    """Call it after each answer of the model. If it returns False, do not call the model again."""
    with db:
        db.execute("UPDATE jobs SET tokens = tokens + ? WHERE id = ?", (tokens, job))
        return db.execute("UPDATE jobs SET stopped = 'it used its budget' WHERE id = ? AND tokens > ?", (job, BUDGET)).rowcount == 0


def propose(db, job, requests, answer):
    """Saves the answer and the requests together, or none. Each request has its own key: the job and its number. The person sees `shown`, which code writes from the same request."""
    with db:
        db.execute("UPDATE jobs SET answer = ? WHERE id = ?", (answer, job))
        for number, request in enumerate(requests, 1):
            db.execute("INSERT INTO actions (key, job, request, shown, status) VALUES (?, ?, ?, ?, 'waiting')", (f"{job}/{number}", job, json.dumps(request), " ".join(str(v) for v in request.values())))


# --- A person decides ---

def decide(db, key, yes):
    """The button of the person. It can be pressed tomorrow, and only once."""
    with db:
        db.execute("UPDATE actions SET status = ? WHERE key = ? AND status = 'waiting'", ("approved" if yes else "rejected", key))


def close(db, key, what_happened):
    """A person looked at it and solved it by hand. After this, no program touches it."""
    with db:
        db.execute("UPDATE actions SET status = 'closed', reason = ? WHERE key = ? AND status IN ('refused', 'unknown')", (what_happened, key))


# --- The code acts ---

def work(db, service, check, now=time.time):
    """Does what is approved. Run it every minute. Two copies at the same time, or a stop in the middle, do no harm if the service accepts keys."""
    def move(key, before, after, reason=None):
        with db:
            return db.execute("UPDATE actions SET status = ?, reason = ? WHERE key = ? AND status = ?", (after, reason, key, before)).rowcount == 1

    # 'sent' for some time without a result: the program stopped, or the service did not answer.
    rows = db.execute("SELECT key, request, status, tries, first_sent FROM actions WHERE status = 'approved' OR (status = 'sent' AND last_sent < ?)", (now() - AGAIN,)).fetchall()
    for key, request, status, tries, first_sent in rows:
        if not db.execute("SELECT acting FROM switch").fetchone()[0]:  # read before each action, and not once at the start
            return "switched off"
        request = json.loads(request)
        if status == "sent" and (tries >= TRIES or now() - first_sent > KEY_LIFE):
            move(key, "sent", "unknown", f"asked {tries} times, without an answer")
            continue
        try:
            if status == "approved":  # not when we ask again: if it was done, the rules would now say no
                check(request)
        except Exception as no:  # a rule says no, or it could not be checked: nothing was sent
            move(key, "approved", "refused", str(no) or type(no).__name__)
            continue
        with db:  # only one program can take it: the other one finds another number of tries
            mine = db.execute("UPDATE actions SET status = 'sent', tries = tries + 1, first_sent = COALESCE(first_sent, ?), last_sent = ? WHERE key = ? AND status = ? AND tries = ?", (now(), now(), key, status, tries)).rowcount == 1
        if not mine:
            continue
        try:
            service(key, request)  # the same key each time: the service does it once
            move(key, "sent", "done")
        except Refused as no:
            move(key, "sent", "refused", str(no))
        except Exception:  # no answer, no network, a strange answer: we do not know. It stays as 'sent', and the next action continues
            pass
    return "worked"


def state(db, job, now=time.time):
    stopped, answer, received = db.execute("SELECT stopped, answer, received FROM jobs WHERE id = ?", (job,)).fetchone()
    if answer is None and not stopped:  # the program stopped before it saved a plan, or it is still thinking
        return "for a person" if now() - received > LOST else "working"
    found = {s for (s,) in db.execute("SELECT status FROM actions WHERE job = ?", (job,))}
    if stopped or found & {"refused", "unknown"}:
        return "for a person"
    return "waiting for approval" if "waiting" in found else "working" if found & {"approved", "sent"} else "done"


def for_a_person(db, now=time.time):
    """The list that somebody reads: the original message, and each action with its state and its reason."""
    jobs = db.execute("SELECT id, message, stopped FROM jobs").fetchall()
    return [{"job": job, "message": message, "stopped": stopped, "actions": db.execute("SELECT key, shown, status, reason FROM actions WHERE job = ?", (job,)).fetchall()}
            for job, message, stopped in jobs if state(db, job, now) == "for a person"]


class Payments:
    """A service that remembers the keys, as many real ones do. `silent`: how many times it does the work and does not answer."""

    def __init__(self, silent=0):
        self.done, self.silent, self.calls = {}, silent, 0

    def __call__(self, key, request):
        self.calls += 1
        self.done.setdefault(key, request)
        if self.silent:
            self.silent -= 1
            raise TimeoutError


def show(db, title):
    print(title)
    for (job,) in db.execute("SELECT id FROM jobs").fetchall():
        print("   job", job, "|", state(db, job))
    for row in db.execute("SELECT key, shown, status, reason FROM actions"):
        print("      ", " | ".join(x for x in row if x))


if __name__ == "__main__":
    clock, db, payments = [0], open_store(), Payments(silent=1)
    run = lambda: work(db, payments, check=lambda request: None, now=lambda: clock[0])
    receive(db, "message-1", "Cancel the apron and refund the blender")
    propose(db, "message-1", [{"action": "cancel", "order": "B2002"}, {"action": "refund", "order": "B2001", "euros": 89}], "I asked for both. You will receive a message when they are done.")
    show(db, "1. Two requests in one message, each one with its key")
    clock[0] = 86400
    decide(db, "message-1/1", True)
    decide(db, "message-1/2", True)
    run()
    show(db, "\n2. Approved the next day. The service did not answer the first one")
    clock[0] += AGAIN + 1
    run()
    show(db, "\n3. It asked again, with the same key")
    print("\nCalls:", payments.calls, " Really done:", payments.done)
