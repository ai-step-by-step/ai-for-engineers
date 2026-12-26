"""The invented shop: twelve alerts, one for each day, and what each of its 38 places says that day.

The right cause of each alert was written before any model saw it. It is the same shop as in the lessons.
Kinds of alert: known (a rule is enough), usual (the cause is in the usual places), far (one place names the next one), and nothing (nothing is wrong).
"""
import collections
import random

Alert = collections.namedtuple("Alert", "kind system text right proof special")  # `proof`: the places that show the cause

SYSTEMS = ["web", "login", "orders", "stock", "emails", "invoices", "photos", "search", "deliveries", "phone app", "templates", "database"]
JOBS = ["night prices", "night copies", "weekly report", "clean old files", "send reminders", "count visits"]
OTHERS = ["Monex, exchange rates", "Rapido, deliveries", "Clip, card payments", "Sol, hosting", "Marketing team", "Security team", "Office calendar"]
NORMAL = {"web": ["pages served, normal", "new version check: none", "memory normal"], "login": ["people logged in, normal", "keys changed, as each week"], "orders": ["orders saved, normal", "list of orders sent to deliveries"], "stock": ["count finished", "low stock: 3 products"], "emails": ["messages sent, normal", "queue empty"],
          "invoices": ["invoices created, normal", "copy sent to accounting"], "photos": ["photos resized, normal", "old photos moved"], "search": ["index updated", "searches, normal"], "deliveries": ["labels printed, normal", "carrier accepted the list"], "phone app": ["app requests, normal", "2 people with an old version"], "templates": ["no changes in the templates", "templates read, normal"], "database": ["copy finished", "connections normal", "answers in 12 ms"]}

# What is different on each day
ALERTS = {
    "photos-full": ("known", "photos", "The disk of the photo server is full.", "Delete the old temporary copies", [], {}),
    "certificate": ("known", "web", "The certificate of the website ends in 3 days.", "Renew the certificate", [], {}),
    "email-silent": ("known", "emails", "The email service does not answer the check of each minute.", "Restart the email service", [], {}),
    "login-fails": ("usual", "login", "Many customers cannot log in.", "The new version of login, installed at 10:02, rejects passwords with accents or symbols", ["log login", "changes login"], {
        "log login": ["10:02 version 8 starts", "10:03 password rejected: it has a character that is not allowed", "10:04 password rejected: it has a character that is not allowed", "10:09 214 passwords rejected in 5 minutes, all with accents or symbols"],
        "changes login": ["10:02 version 8 installed. New check of the characters of the password"]}),
    "stock-slow": ("usual", "stock", "The stock page takes 40 seconds to open.", "A report of the whole year, started by hand at 09:00, keeps the stock system busy", ["log stock"], {
        "log stock": ["09:00 report “all the movements of the year” started by hand", "09:20 report: 12% done, reading everything", "09:45 page waits for the report", "10:10 page waits for the report, report 31% done"],
        "changes stock": ["Yesterday 18:00 version 31 installed. New color of the buttons"]}),
    "emails-late": ("usual", "emails", "The order confirmations arrive two hours late.", "A campaign of 40,000 messages was put in the same queue at 08:00, before the confirmations", ["log emails"], {
        "log emails": ["08:00 40,000 messages of the campaign “winter” added to the queue", "08:30 queue: 36,100 messages, sent in order of arrival", "10:05 order confirmation of 08:04 sent", "10:06 queue: 24,000 messages"],
        "changes emails": ["Monday 12:00 version 12 installed. New footer"]}),
    "euro-prices": ("far", "web", "The prices in euros are wrong since this morning.", "Monex changed the order of the columns in its file today, and the job “night prices” still reads column 3, that now has another rate", ["log web", "job night prices", "notices Monex, exchange rates"], {
        "log web": ["06:00 prices in euros loaded from the job “night prices”", "09:12 a customer says that the price in euros is too low", "09:40 11 customers say that the price in euros is too low"],
        "changes web": ["Today 08:30 version 77 installed. New page of prices"],
        "job night prices": ["05:30 file of Monex, exchange rates, received", "05:31 selling rate read from column 3", "05:32 prices in euros written, 4,120 products, no errors"],
        "notices Monex, exchange rates": ["From today, our file has the buying rate in column 3. The selling rate goes to column 4."]}),
    "portugal": ("far", "orders", "The customers of Portugal say that their orders do not arrive.", "Rapido keeps the packages for Portugal in Badajoz, because its center in Lisbon is closed by a flood", ["log orders", "log deliveries", "notices Rapido, deliveries"], {
        "log orders": ["08:00 orders of Portugal sent to deliveries, no errors", "09:30 order pages opened 9 times more from Portugal"],
        "changes orders": ["Today 07:45 version 40 installed. New list of countries"],
        "log deliveries": ["08:05 list for Portugal given to the carrier Rapido", "08:06 Rapido: list accepted", "08:06 Rapido: 311 packages of this week, state “on the way”"],
        "notices Rapido, deliveries": ["Our center in Lisbon is closed since Monday, because of a flood. The packages for Portugal wait in Badajoz."]}),
    "tax-number": ("far", "invoices", "Since today, the invoices do not have the tax number of the company.", "The Marketing team replaced the invoice template with a copy from 2023, that does not have the tax number", ["log invoices", "log templates", "notices Marketing team"], {
        "log invoices": ["08:00 template “invoice” read from templates", "08:01 invoice created, no errors", "09:15 accounting: the tax number is missing in 60 invoices"],
        "changes invoices": ["Today 07:30 version 19 installed. Faster start"],
        "log templates": ["07:50 template “invoice” replaced by the Marketing team, note: see our notice"],
        "notices Marketing team": ["We put the new logo in the invoice today. We used our design of 2023 as the base."]}),
    "few-orders": ("nothing", "orders", "There are 70% fewer orders than in a normal Tuesday.", "Nothing is wrong: today is a holiday in the country, and orders fall like this on holidays", ["log orders", "notices Office calendar"], {
        "log orders": ["10:00 40 orders in the last hour. A normal Tuesday: 135", "10:00 orders without errors: 40 of 40"],
        "changes orders": ["Today 07:10 version 41 installed. New text in the summary"],
        "notices Office calendar": ["Today is a national holiday. Last year, on this holiday: 71% fewer orders."]}),
    "login-attempts": ("nothing", "login", "Thousands of failed logins from one address.", "Nothing is wrong: it is the test of the Security team, announced for today from that address", ["log login", "notices Security team"], {
        "log login": ["09:00 failed login from 10.4.4.20, user test-1", "09:01 1,000 failed logins from 10.4.4.20, users test-1 to test-50", "09:30 6,000 failed logins from 10.4.4.20, address blocked as planned"],
        "changes login": ["Friday 16:00 version 9 installed. New limit of attempts"],
        "notices Security team": ["Today, from 09:00 to 11:00, we test the login from 10.4.4.20 with the users test-1 to test-50. Please do not change anything."]}),
    "photo-visits": ("nothing", "photos", "The visits to the photo contest page fell to zero.", "Nothing is wrong: the contest ended yesterday, and the page was closed on purpose", ["log photos", "notices Marketing team"], {
        "log photos": ["00:00 contest page closed, by the plan of the Marketing team", "00:01 visitors of the contest go to the home page"],
        "changes photos": ["Wednesday 11:00 version 5 installed. Faster photos"],
        "notices Marketing team": ["The photo contest ended yesterday at midnight. The page is closed, and the winners come out on Friday."]}),
}
ALERTS = {day: Alert(*alert) for day, alert in ALERTS.items()}
DAYS = [day for day, alert in ALERTS.items() if alert.kind != "known"]  # the nine that the models received


def usual(day):
    """The three places that a fixed program would open."""
    system = ALERTS[day].system
    return [f"log {system}", f"changes {system}", "status"]


def places():
    return ["status"] + [f"log {s}" for s in SYSTEMS] + [f"changes {s}" for s in SYSTEMS] + [f"job {j}" for j in JOBS] + [f"notices {o}" for o in OTHERS]


def look(day, place):
    """What one place says on that day, or None if the place does not exist."""
    if place not in places():
        return None
    special = ALERTS[day].special
    extra = special.get(place)
    rnd = random.Random(f"{day}/{place}")  # the same text each time
    kind, _, name = place.partition(" ")
    if kind == "status":
        return "All the systems answer. " + " ".join(f"{s}: on." for s in SYSTEMS)
    if kind == "log":
        lines = [(f"{rnd.randint(5, 10):02d}:{rnd.randint(0, 59):02d}", rnd.choice(NORMAL[name])) for _ in range(45)]
        return "\n".join(sorted([f"{hour} {text}" for hour, text in lines] + (extra or [])))
    if kind == "changes":
        return "\n".join(extra or [rnd.choice(["No changes this week.", "Last week: version installed. Small repairs."])])
    if kind == "job":
        return "\n".join(extra or [f"{rnd.randint(1, 5):02d}:{rnd.randint(10, 59)} {name}: finished, no errors"])
    return "\n".join(extra or ["No notices today."])


def together(day, which):
    """Several places in one text, to give them all to a model in one call."""
    return "\n\n".join(f"[{place}]\n{look(day, place)}" for place in which)
