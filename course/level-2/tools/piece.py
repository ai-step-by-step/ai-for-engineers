# The same tool two times. Change LIMIT, or put False in OPEN, and run it again.
LOG = [f"payment failed, customer {n}" for n in range(1, 62)]
LIMIT, OPEN = 37, True

def search_quiet(text):               # it cuts, and says nothing
    found = [x for x in LOG if text in x] if OPEN else []
    return found[:LIMIT] or ["No results."]

def search_clear(text, after=0):      # it says what is missing
    if not OPEN:
        return ["I could not look: the log does not open. This does not say that it is empty."]
    found = [x for x in LOG if text in x]
    if not found:
        return ["No results. I looked in the complete log."]
    if not 0 <= after < len(found):
        return [f"There are {len(found)}. “after” can be from 0 to {len(found) - 1}."]
    end = min(after + LIMIT, len(found))
    result = found[after:end] + [f"These are {after + 1} to {end} of {len(found)}."]
    if end < len(found):
        result.append(f"Ask again with after={end} to see the others.")
    return result

print("Quiet:", search_quiet("failed")[-1])
print("Clear:", *search_clear("failed")[-2:])
print("Then: ", search_clear("failed", after=LIMIT)[-1])
