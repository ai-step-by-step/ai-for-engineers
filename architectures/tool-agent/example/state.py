"""A job that stops in the middle, and continues. No model is needed: a function stands in for it.

python3 state.py      every place where it can stop, with and without protection
"""
import sqlite3

PLACES = ("before the plan is saved", "after the plan, before acting", "after acting, before writing that it is done")


class Stop(Exception):
    """The computer stops here."""


def open_store():
    db = sqlite3.connect(":memory:")
    db.executescript("""CREATE TABLE jobs (id TEXT PRIMARY KEY, status TEXT, plan TEXT);
                        CREATE TABLE refunds (order_id TEXT, euros INTEGER);
                        CREATE TABLE effects (key TEXT PRIMARY KEY, result TEXT);""")
    return db


def model(times=[0]):
    """Stands in for a model: asked again, it can answer another thing."""
    times[0] += 1
    return ("A1001", 18) if times[0] % 2 else ("A1002", 59)


def act(db, job, plan, key):
    if key:
        before = db.execute("SELECT result FROM effects WHERE key = ?", (job,)).fetchone()
        if before:
            return before[0]                     # it was already done
    with db:                                     # the change and its key together, or none
        db.execute("INSERT INTO refunds VALUES (?, ?)", plan)
        if key:
            db.execute("INSERT INTO effects VALUES (?, 'refunded')", (job,))
    return "refunded"


def work(db, job, save, key, stop=None):
    """One attempt. `save` keeps the plan, and `key` marks the action. `stop` is the place where the computer stops."""
    row = db.execute("SELECT status, plan FROM jobs WHERE id = ?", (job,)).fetchone()
    if row and row[0] == "done":
        return
    if row and row[1]:
        order, euros = row[1].split()
        plan = (order, int(euros))
    else:
        plan = model()
        if stop == 0:
            raise Stop
        if save:
            with db:
                db.execute("INSERT INTO jobs VALUES (?, 'planned', ?)", (job, f"{plan[0]} {plan[1]}"))
    if stop == 1:
        raise Stop
    act(db, job, plan, key)
    if stop == 2:
        raise Stop
    with db:
        db.execute("INSERT OR REPLACE INTO jobs VALUES (?, 'done', ?)", (job, f"{plan[0]} {plan[1]}"))


def try_it(save, key, stop):
    """It stops once, and starts again. Returns the refunds that were really made."""
    model.__defaults__[0][0] = 0                 # each test starts with the first answer
    db = open_store()
    try:
        work(db, "message-1", save, key, stop)
    except Stop:
        pass
    work(db, "message-1", save, key)
    refunds = db.execute("SELECT order_id, euros FROM refunds").fetchall()
    db.close()
    return refunds


if __name__ == "__main__":
    for save, key, name in ((False, False, "nothing saved"), (True, False, "the plan saved"), (False, True, "only a key"), (True, True, "the plan and a key")):
        print(name)
        for stop, place in enumerate(PLACES):
            print(f"   it stops {place}: {try_it(save, key, stop)}")
