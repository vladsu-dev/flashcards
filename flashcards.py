"""Flashcards: a small console app for memorising definitions.

Cards are stored as {term: {"definition": str, "mistakes": int}}. Every line
shown to or read from the user is recorded in ``log_lines`` so it can be saved
with the ``log`` command.
"""

import json
import random
import sys

MENU = "Input the action (add, remove, import, export, ask, exit, log, hardest card, reset stats):"

cards = {}
log_lines = []

def out(text=""):
    log_lines.append(str(text))
    print(text, flush=True)

def read(prompt=None):
    if prompt is not None:
        out(prompt)
    line = sys.stdin.readline()
    if line.endswith('\n'):
        line = line[:-1]
    if line.endswith('\r'):
        line = line[:-1]
    log_lines.append(line)
    return line

def save_cards(filename):
    data = {term: {"definition": d["definition"], "mistakes": d["mistakes"]}
            for term, d in cards.items()}
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)

def load_cards(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for term, d in data.items():
        if isinstance(d, dict):
            definition = d.get("definition", "")
            mistakes = int(d.get("mistakes", 0))
        else:
            definition, mistakes = d, 0
        # Imported cards overwrite existing ones, as required.
        cards[term] = {"definition": definition, "mistakes": mistakes}
    return len(data)

def action_add():
    out("The card:")
    term = read()
    while term in cards:
        out(f'The term "{term}" already exists. Try again:')
        term = read()
    out("The definition of the card:")
    definition = read()
    while any(c["definition"] == definition for c in cards.values()):
        out(f'The definition "{definition}" already exists. Try again:')
        definition = read()
    cards[term] = {"definition": definition, "mistakes": 0}
    out(f'The pair ("{term}":"{definition}") has been added.')

def action_remove():
    out("Which card?")
    term = read()
    if term in cards:
        del cards[term]
        out("The card has been removed.")
    else:
        out(f'Can\'t remove "{term}": there is no such card.')

def action_import():
    out("File name:")
    filename = read()
    try:
        n = load_cards(filename)
    except (OSError, ValueError, TypeError):
        out("File not found.")
        return
    out(f"{n} cards have been loaded.")

def action_export():
    out("File name:")
    filename = read()
    try:
        save_cards(filename)
    except OSError:
        out("File not found.")
        return
    out(f"{len(cards)} cards have been saved.")

def action_ask():
    out("How many times to ask?")
    count = int(read())
    if not cards:
        return
    terms = list(cards.keys())
    for _ in range(count):
        term = random.choice(terms)
        definition = cards[term]["definition"]
        out(f'Print the definition of "{term}":')
        answer = read()
        if answer == definition:
            out("Correct!")
        else:
            cards[term]["mistakes"] += 1
            other = None
            for t, d in cards.items():
                if t != term and d["definition"] == answer:
                    other = t
                    break
            if other is not None:
                out(f'Wrong. The right answer is "{definition}", but your definition is correct for "{other}" card.')
            else:
                out(f'Wrong. The right answer is "{definition}".')

def action_log():
    out("File name:")
    filename = read()
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("\n".join(log_lines) + "\n")
    out("The log has been saved.")

def action_hardest():
    if not cards:
        out("There are no cards with errors.")
        return
    maximum = max(c["mistakes"] for c in cards.values())
    if maximum == 0:
        out("There are no cards with errors.")
        return
    terms = [t for t, c in cards.items() if c["mistakes"] == maximum]
    quoted = ", ".join(f'"{t}"' for t in terms)
    if len(terms) == 1:
        out(f'The hardest card is {quoted}. You have {maximum} errors answering it.')
    else:
        out(f'The hardest cards are {quoted}. You have {maximum} errors answering them.')

def action_reset():
    for c in cards.values():
        c["mistakes"] = 0
    out("Card statistics have been reset.")

def main():
    global cards
    import_file = None
    export_file = None
    for arg in sys.argv[1:]:
        if arg.startswith("--import_from="):
            import_file = arg.split("=", 1)[1]
        elif arg.startswith("--export_to="):
            export_file = arg.split("=", 1)[1]

    if import_file:
        try:
            n = load_cards(import_file)
        except (OSError, ValueError, TypeError):
            n = 0
        out(f"{n} cards have been loaded.")

    while True:
        out(MENU)
        action = read()
        if action == "add":
            action_add()
        elif action == "remove":
            action_remove()
        elif action == "import":
            action_import()
        elif action == "export":
            action_export()
        elif action == "ask":
            action_ask()
        elif action == "log":
            action_log()
        elif action == "hardest card":
            action_hardest()
        elif action == "reset stats":
            action_reset()
        elif action == "exit":
            out("Bye bye!")
            if export_file:
                try:
                    save_cards(export_file)
                    out(f"{len(cards)} cards have been saved.")
                except OSError:
                    out("File not found.")
            break

if __name__ == "__main__":
    main()
