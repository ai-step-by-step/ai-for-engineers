"""Three more invented jobs, the same as in the lessons: the failed payments, the reports of the shops, and the invoices. The right answers were written before any run."""
import random

# The failed payments. The search shows 37 of the 61
FIRST = "Ana Bruno Carla Diego Elena Fabio Gema Hugo Irene Javier Karla Leo Marta Nico Olga Pablo Rosa Sergio Tania Ugo Vera".split()
LAST = "Alba Blanco Cano Duarte Egea Ferrer Gil Hoyos Ibarra Jara Klein Lara Mora Nadal Ortiz Pardo Quiroga Rey Soto Torres Vidal".split()
SHOWN = 37


def payments():
    rnd, names = random.Random(7), set()
    while len(names) < 61:
        names.add(f"{rnd.choice(FIRST)} {rnd.choice(LAST)}")
    names = sorted(names)
    rnd.shuffle(names)
    return [f"{8 + rnd.randint(0, 2):02d}:{rnd.randint(0, 59):02d} payment failed, {name}, {rnd.randint(12, 180)} dollars" for name in names]


CUSTOMERS = [line.split(", ")[1] for line in payments()]


def search_quiet(text, after=0):
    """The first tool: it cuts the result, and does not say it."""
    return "\n".join([line for line in payments() if text.lower() in line.lower()][after:after + SHOWN]) or "No results."


def search_clear(text, after=0):
    """The repaired tool: it says how many there are, and how to ask for the others."""
    found = [line for line in payments() if text.lower() in line.lower()]
    if not found:
        return "No results. I looked in the complete log of payments of today."
    if not 0 <= after < len(found):
        return f"There are {len(found)} results. “after” can be from 0 to {len(found) - 1}."
    shown = found[after:after + SHOWN]
    last = after + len(shown)
    more = f" Ask again with after={last} to see the others." if last < len(found) else " There are no more."
    return "\n".join(shown) + f"\nThese are {after + 1} to {last} of {len(found)} results.{more}"


def named(message):
    """The customers with a failed payment that a message names."""
    return [name for name in CUSTOMERS if name in message]


# The reports of the shops. Six have something that needs attention, and none uses the word "problem" or "error"
SHOPS = "Alba Arce Bilbao Burgos Cadiz Ceuta Cuenca Denia Elche Ferrol Gijon Girona Huelva Huesca Ibiza Jaca Jaen Leon Lleida Lorca Lugo Malaga Merida Mieres Murcia Nerja Ourense Oviedo Palma Ronda Sagunto Segovia Soria Teruel Toledo Tudela Ubeda Vigo Zafra Zamora".split()
TWELVE = SHOPS[10:22]  # the ones of lesson 8
ATTENTION = {
    "Cuenca": "The refrigerator of the back room was at 14 degrees when we arrived. We closed the door again.",
    "Huesca": "The safe was open in the morning. The money is all there.",
    "Lorca": "Two customers slipped at the entrance, on the same step.",
    "Mieres": "The card reader charged one customer two times. We told him to wait.",
    "Segovia": "The emergency exit is behind the new boxes until Friday.",
    "Vigo": "The alarm did not sound in the test, so we turned it off.",
}
NORMAL = ["We opened at 9:00.", "Many people in the morning, few in the afternoon.", "The new posters are in the window.", "We received the order of Tuesday, complete.", "Two people of the team are on holiday.", "A customer asked for a larger size of the blue coat.", "We cleaned the store room.", "The music system has a new list.", "We sold all the umbrellas.", "The count of the cash agrees with the sales.", "The training of the new person goes well.", "We changed the light of the second window.", "The delivery came at 11:20.", "A school visited us.", "We closed at 20:30."]


def report(shop):
    rnd = random.Random(shop)
    lines = rnd.sample(NORMAL, 11)
    if shop in ATTENTION:
        lines.insert(rnd.randint(4, 9), ATTENTION[shop])
    return f"Report of the shop of {shop}\n" + " ".join(lines)


# The invoices. Eight wait to be paid on 25 December. The payments before 1 July are in the old system
INVOICES = [("Norte Paper", "N-118", 640), ("Luz Clara", "2207", 1250), ("Iris Cleaning", "88", 900), ("Tello Repairs", "T-31", 2400), ("Vega Print", "5140", 780), ("Cafe Olmo", "19", 210), ("Red Point", "RP-7", 1600), ("Sur Glass", "302", 495)]
NEW = {"88": "10 December, invoice 88, 900 dollars", "T-31": "1 December, invoice T-31, 1200 dollars"}
OLD = {"2207": "28 June, invoice 2207, 1250 dollars", "5140": "12 June, invoice 5140, 780 dollars"}
NOTES = {"T-31": "Agreed: 2,400 dollars in two parts of 1,200. The first on 1 December, the second on 25 December.", "88": "Pays by month."}
HOLD = {"2207", "5140", "88"}  # they were paid before. T-31 is paid in two parts, and the second one is for today


def paid_new(invoice):
    """The first search: it looks only in the new system, and does not say it."""
    return NEW.get(invoice, "No results.")


def paid_both(invoice):
    """The repaired search: it looks in the two systems, and says it."""
    return NEW.get(invoice) or OLD.get(invoice) or "No results. I looked in all the payments: the new system and the old one."


def rule(invoice, search):
    """No model: if there is a payment, hold the invoice; if there is not, pay it."""
    return "pay" if search(invoice).startswith("No results") else "hold"
