# RAG in small: search, choose, and give the text to a model.
# The search counts words in common. A real one is better at meaning,
# and it does not know either which guide is valid.
GUIDES = [
    ("The bank refuses the card payments", "replaced", "Restart the payments program first."),
    ("Card provider says no", "valid", "Do not restart: the payments are sent two times. Stop new charges."),
    ("Printer of the office", "valid", "Turn it off, wait, and turn it on."),
    ("Gift cards", "valid", "They are valid for two years."),
]
QUESTION = "The bank refuses all the card payments. What do I do first?"

def words(text):
    return {w.strip(".,:?").lower() for w in text.split()} - {"the", "of", "a", "i", "do"}

def search(question, guides, how_many=1):
    near = lambda g: len(words(question) & words(g[0] + " " + g[2]))
    return sorted(filter(near, guides), key=near, reverse=True)[:how_many]   # no words in common: nothing

def prompt(question, found):             # this is all that the model would receive
    texts = "\n".join(f"- {title}: {text}" for title, _, text in found)
    return f"Answer only with these guides:\n{texts}\nQuestion: {question}"

print("SEARCH IN ALL THE GUIDES\n" + prompt(QUESTION, search(QUESTION, GUIDES)))
valid = [g for g in GUIDES if g[1] == "valid"]
print("\nSEARCH ONLY IN THE VALID ONES\n" + prompt(QUESTION, search(QUESTION, valid)))
