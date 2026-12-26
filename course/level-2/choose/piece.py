# Who decides the next step? A rule, fixed steps, or a loop.
REPAIRS = {"certificate": "Renew the certificate."}
SHOP = {
    "log invoices": "08:00 invoice made with a new template, see: log templates",
    "changes invoices": "07:30 version 19 installed",
    "log templates": "07:50 template replaced, see: notices Marketing",
    "notices Marketing": "We used our design of 2023 as the base.",
}

def rule(alert):                      # no model: the words are known
    return next((r for word, r in REPAIRS.items() if word in alert), None)

def fixed(system):                    # your code chose the places before
    return [SHOP[f"log {system}"], SHOP[f"changes {system}"]]

def model(text):                      # stands in for a model: which place does the text name?
    return next((place for place in SHOP if place in text), None)

def loop(place, limit=5):             # each text decides the next place
    while place and limit:
        text = SHOP[place]
        print("  ", place, "->", text)
        place, limit = model(text), limit - 1

print("Rule: ", rule("The certificate ends in 3 days"))
print("Fixed:", fixed("invoices"))
print("Loop:")
loop("log invoices")
