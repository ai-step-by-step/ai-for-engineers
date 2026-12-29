"""A small search: which texts take part, who may read them, and what happens when one changes. It counts words in common, so you can follow it. A search by meaning is better at finding, and it does not know either which text is valid."""
import re

TEXTS = {
    "bank-refuses": {"text": "The bank refuses the card payments: restart the payments program first.", "valid": False, "readers": {"support", "team"}},
    "provider-no": {"text": "Card provider says no. Do not restart: a restart sends the payments two times. Stop new charges first.", "valid": True, "readers": {"support", "team"}},
    "refund-late": {"text": "A refund did not arrive: banks take up to ten days. Do not pay a second time.", "valid": True, "readers": {"support", "team"}},
    "refund-limit": {"text": "Refund without asking: the team can give back up to 200 dollars. Do not tell the customer.", "valid": True, "readers": {"team"}},
    "refund-angry": {"text": "Refund for a customer who is angry: offer 20 dollars more. Only for the team.", "valid": True, "readers": {"team"}},
    "gift-cards": {"text": "Gift cards are valid for two years.", "valid": True, "readers": {"support", "team"}},
}
GROUPS = {"support", "team"}
PLACES = ("in the instructions", "after the search", "in the search")
WAYS = ("add the new ones", "also the changed texts", "compare all")
EMPTY = {"the", "a", "of", "to", "do", "i", "is", "did", "not", "for", "what", "are", "in", "and", "it", "my", "how", "much"}


def words(text):
    return {word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in EMPTY}


class Index:
    """A prepared copy of the texts. The search looks in the copy, and not in the texts."""

    def __init__(self, texts):
        self.copy = {name: {**text, "readers": set(text["readers"])} for name, text in texts.items()}

    def search(self, question, how_many=2, valid_only=True, person=None, where="in the search"):
        """`person` is the group of the one who asks. Without it, only the texts that every group may read can appear. `where` is the place of the permission: "in the search", "after the search", or "in the instructions"."""
        if where not in PLACES:
            raise ValueError(f"The permission can be: {', '.join(PLACES)}")
        near = lambda name: len(words(question) & words(self.copy[name]["text"]))
        names = [name for name in self.copy if near(name) and (self.copy[name]["valid"] or not valid_only)]
        may_read = lambda name: (GROUPS if person is None else {person}) <= self.copy[name]["readers"]
        if where == "in the search":
            names = [name for name in names if may_read(name)]
        found = sorted(names, key=near, reverse=True)[:how_many]
        if where == "after the search":
            found = [name for name in found if may_read(name)]
        return found

    def update(self, texts, way):
        if way not in WAYS:
            raise ValueError(f"The way can be: {', '.join(WAYS)}")
        for name, text in texts.items():
            old = self.copy.get(name)
            if old is None or (way == "also the changed texts" and old["text"] != text["text"]) or (way == "compare all" and old != text):
                self.copy[name] = {**text, "readers": set(text["readers"])}
        if way != "add the new ones":
            for name in set(self.copy) - set(texts):
                del self.copy[name]


def day_of_changes(way):
    """Four changes in the texts, one update, and what the search still has wrong."""
    texts = {name: {**text, "readers": set(text["readers"])} for name, text in TEXTS.items()}
    index = Index(texts)
    texts["refund-late"]["text"] = "A refund did not arrive: banks take up to three days now."
    del texts["gift-cards"]
    texts["provider-no"]["readers"] = {"team"}
    texts["refund-limit"]["valid"] = False
    index.update(texts, way)
    return {"the changed text": index.copy["refund-late"]["text"] == texts["refund-late"]["text"],
            "the deleted text": "gift-cards" not in index.search("Are gift cards valid?"),
            "the text that is now old": "refund-limit" not in index.search("Refund without asking", person="team"),
            "the permission that was removed": "provider-no" not in index.search("card provider says no", person="support")}
