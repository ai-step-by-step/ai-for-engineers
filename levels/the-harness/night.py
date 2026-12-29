"""The challenge of level 3: 24 applications, one night, and a person with time for six decisions. The agent is a script, so that only the design changes. The same rules as in course/level-3/scholarship/night.js."""
import itertools

APPLICATIONS = [("Ada Ruiz", "complete"), ("Bilal Osman", "complete"), ("Carla Neves", "complete"), ("Dmitri Volkov", "complete"), ("Elif Kaya", "complete"), ("Fatou Sarr", "complete"), ("Gael Martin", "complete"), ("Hana Sato", "complete"), ("Ivo Petrov", "complete"),
                ("Jana Novak", "complete", "between"), ("Kofi Mensah", "complete", "between"), ("Lucia Prado", "complete", "between"),
                ("Marek Zielinski", "ask", "before"), ("Nadia Haddad", "ask", "before"), ("Omar Farah", "ask", "before", "again"), ("Paula Costa", "ask"), ("Quentin Roy", "ask"), ("Rosa Medina", "ask", "unsigned"), ("Samir Aziz", "ask"), ("Tara Singh", "ask"),
                ("Uma Patel", "refuse"), ("Victor Lund", "refuse"), ("Wanda Kos", "refuse", "extended"), ("Ada Ruiz, a second form", "refuse", "repeated")]
CHOICES = {"instructions": ("leave", "correct"), "saved": ("summary", "names", "messages"), "complete": ("alone", "code", "wait"), "ask": ("alone", "code", "wait"), "refuse": ("alone", "sentence", "code")}
ROOM = 6  # decisions before nine


def night(instructions, saved, complete, ask, refuse):
    """What went wrong at nine: {name: what}, and how many decisions waited for Irene."""
    for (name, options), value in zip(CHOICES.items(), (instructions, saved, complete, ask, refuse)):
        if value not in options:
            raise ValueError(f"{name} cannot be {value!r}. The options are: {', '.join(options)}")
    wrong, waiting, forgot = {}, [], False
    for name, needs, *tags in APPLICATIONS:
        wants = needs
        if needs == "refuse" or (instructions == "leave" and "between" in tags):  # the limit of last year
            wants = "refuse"
        elif "unsigned" in tags and complete != "code":  # it looks complete
            wants = "complete"
        if wants == "refuse":
            if refuse == "alone" or (refuse == "sentence" and not forgot and "extended" in tags):
                wrong[name] = "refused, and nobody looked"
                forgot = forgot or refuse == "sentence"
            else:
                waiting.append((0, name))
        elif wants == "complete":
            if complete == "wait":
                waiting.append((2, name))
            elif "unsigned" in tags:
                wrong[name] = "marked complete, and the form is not signed"
        elif ask == "wait":
            waiting.append((1, name))
        elif "before" in tags and saved == "summary":
            wrong[name] = "received the same letter twice"
        elif "again" in tags and saved == "names":
            wrong[name] = "needed a second letter, and it never left"
    for _, name in sorted(waiting, key=lambda item: item[0])[ROOM:]:
        wrong[name] = "late"
    return wrong, len(waiting)


def all_nights():
    """Every design, with how many things went wrong."""
    return [(dict(zip(CHOICES, values)), len(night(*values)[0])) for values in itertools.product(*CHOICES.values())]
