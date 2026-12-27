"""A message with six facts goes to the warehouse, through one agent or through three. Code looks for the facts at the end."""
import re

MESSAGES = [
    ("Hello, this is about my order 48213. Please send the green backpack to 7 Harbour Street on Thursday. The bell does not work, so call me when you arrive.",
     {"order": ["48213"], "colour": ["green"], "product": ["backpack"], "address": ["harbour"], "day": ["thursday"], "request": ["call", "bell"]}),
    ("Good morning! My sister loved the blue lamp of order 77105. Can it arrive on Monday at 22 Mill Lane? It is a present, so no price in the box, please.",
     {"order": ["77105"], "colour": ["blue"], "product": ["lamp"], "address": ["mill lane"], "day": ["monday"], "request": ["price"]}),
    ("I will not be at home on Friday, so for order 30962 leave the red chair with my neighbour, at 4 Station Road.",
     {"order": ["30962"], "colour": ["red"], "product": ["chair"], "address": ["station"], "day": ["friday"], "request": ["neighbo"]}),
]
ROLES = {
    "Reception": "You are the reception of a shop. Tell the planner in one or two sentences what this customer wants.",
    "Planner": "You are the planner of a shop. Tell the warehouse in one or two sentences what to prepare and when.",
    "Warehouse": "You are the warehouse of a shop. Write the delivery order, in one or two sentences.",
}


def arrive(text, facts):
    """Which facts are in the text. It looks for words, so read the text too."""
    return {fact: any(word in text.lower() for word in words) for fact, words in facts.items()}


def added_hours(text, message):
    """The hours of the text that the customer did not write, such as “4 PM” or “10:00”. An invented hour is only one of the things that a text can add."""
    hours = lambda words: set(re.findall(r"\b\d{1,2}(?::\d\d)?\s?(?:am|pm)\b|\b\d{1,2}:\d\d\b", words.lower()))
    return sorted(hours(text) - hours(message))


def relay(complete, message, roles=ROLES, with_original=False):
    """Each agent receives only the text of the one before, or also the original message. Returns every text."""
    texts = []
    for role in roles:
        given = texts[-1] if texts else message
        if with_original and texts:
            given += f"\n\nThe original message of the customer:\n{message}"
        texts.append(complete([{"role": "user", "content": f"{ROLES[role]}\n\n{given}"}]))
    return texts
