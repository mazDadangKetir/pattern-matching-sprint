"""Count every (possibly overlapping) occurrence of each pattern in a text.

Input file format:
    line 1: N, the number of patterns
    next N lines: one pattern per line (1..20 lowercase letters)
    last line: the text (up to 2,000,000 lowercase letters)

Output: N lines, the occurrence count of each pattern, in input order.
Duplicate patterns each get their own line with the same count.

Method: Aho-Corasick. All distinct patterns are compiled into one
automaton with a full transition table (one flat list, 26 entries per
state, values pre-multiplied by 26 so the scan is a single indexed
lookup per letter). The text is walked once, counting how often each
state is visited; afterwards visit counts are propagated along failure
links in reverse BFS order, so a pattern's terminal state ends up
holding exactly the number of (overlapping) occurrences of that
pattern, including occurrences where it appears as a suffix of a
longer match.

For a handful of distinct patterns the automaton is not worth
building: each pattern is counted directly with bytes.count /
bytes.find, which scan in C. A pattern with no proper border cannot
overlap itself, so bytes.count alone is exact for it.
"""

import os
from collections import deque

LOWER = b"abcdefghijklmnopqrstuvwxyz"
TO_INDEX = bytes.maketrans(LOWER, bytes(range(26)))


def count_one(pattern, text):
    """Overlapping occurrences of a single pattern, counted in C scans."""
    plain = text.count(pattern)
    if plain == 0:
        return 0
    # A self-overlap needs a proper border (prefix == suffix).
    for border in range(len(pattern) - 1, 0, -1):
        if pattern[:border] == pattern[-border:]:
            break
    else:
        return plain
    total = 0
    pos = text.find(pattern)
    while pos != -1:
        total += 1
        pos = text.find(pattern, pos + 1)
    return total


def count_all(patterns, text):
    """Occurrence count per distinct pattern, as a dict."""
    if len(patterns) <= 70:
        return {p: count_one(p, text) for p in patterns}

    # --- Build the trie -------------------------------------------------
    children = [{}]          # state -> {letter index: next state}
    terminal = {}            # pattern -> its terminal state
    for pattern in patterns:
        state = 0
        for byte in pattern:
            letter = byte - 97
            nxt = children[state].get(letter)
            if nxt is None:
                nxt = len(children)
                children[state][letter] = nxt
                children.append({})
            state = nxt
        terminal[pattern] = state

    states = len(children)
    fail = [0] * states

    # --- Full transition table + failure links (BFS) --------------------
    # goto[state * 26 + letter] = next_state * 26
    goto = [0] * (states * 26)
    order = []
    queue = deque()
    for letter in range(26):
        state = children[0].get(letter, 0)
        goto[letter] = state * 26
        if state:
            queue.append(state)
            order.append(state)
    while queue:
        state = queue.popleft()
        base = state * 26
        fail_base = fail[state] * 26
        # Inherit every transition of the failure state, then override
        # with this state's own children. Slice assignment copies in C.
        goto[base:base + 26] = goto[fail_base:fail_base + 26]
        for letter, nxt in children[state].items():
            goto[base + letter] = nxt * 26
            fail[nxt] = goto[fail_base + letter] // 26
            queue.append(nxt)
            order.append(nxt)

    # --- One pass over the text -----------------------------------------
    visits = [0] * (states * 26)
    state = 0
    goto_local = goto
    visits_local = visits
    for letter in text.translate(TO_INDEX):
        state = goto_local[state + letter]
        visits_local[state] += 1

    # --- Propagate visits along failure links, deepest first ------------
    for state in reversed(order):
        visits[fail[state] * 26] += visits[state * 26]

    return {p: visits[terminal[p] * 26] for p in patterns}


def solve(data):
    lines = data.split(b"\n")
    n = int(lines[0])
    patterns = [line.strip() for line in lines[1:1 + n]]
    text = b"".join(line.strip() for line in lines[1 + n:])
    distinct = list(dict.fromkeys(patterns))
    # The automaton assumes lowercase letters; anything else (which the
    # brief does not produce) falls back to direct counting.
    if text.strip(LOWER) or b"".join(distinct).strip(LOWER):
        counts = {p: count_one(p, text) for p in distinct}
    else:
        counts = count_all(distinct, text)
    return b"\n".join(str(counts[p]).encode() for p in patterns) + b"\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as handle:
        data = handle.read()
    answer = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, out_name), "wb") as handle:
        handle.write(answer)


if __name__ == "__main__":
    main()
