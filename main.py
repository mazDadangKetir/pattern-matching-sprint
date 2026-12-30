"""Count every (possibly overlapping) occurrence of each pattern in a text.

Optimised Aho-Corasick: the transition table is only as wide as the
alphabet actually used by the patterns (plus one column for other
letters when the text contains them), which keeps the table and the
visit counts cache-friendly. For at most 100 distinct patterns whose
expected match count is low, direct C scans (bytes.count/find) win.
"""

import os


def count_one(pattern, text):
    plain = text.count(pattern)
    if plain == 0:
        return 0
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
    if len(patterns) <= 100:
        k = len(set(b"".join(patterns))) or 1
        expected = sum(len(text) / (k ** len(p)) for p in patterns)
        if expected < 5000:
            return {p: count_one(p, text) for p in patterns}

    joined = b"\x00".join(patterns)
    letters = sorted(set(joined) - {0})
    k = len(letters)
    tab = bytearray([k] * 256)
    for i, c in enumerate(letters):
        tab[c] = i
    table = bytes(tab)
    translated = joined.translate(table).split(bytes([k]))
    txt = text.translate(table)
    width = k + 1 if k in txt else k

    children = [{}]
    terminal = {}
    for pattern in translated:
        state = 0
        for letter in pattern:
            nxt = children[state].get(letter)
            if nxt is None:
                nxt = len(children)
                children[state][letter] = nxt
                children.append({})
            state = nxt
        terminal[pattern] = state

    states = len(children)
    fail = [0] * states
    goto = [0] * (states * width)
    order = []
    queue = []
    for letter in range(width):
        state = children[0].get(letter, 0)
        goto[letter] = state * width
        if state:
            queue.append(state)
            order.append(state)
    qi = 0
    while qi < len(queue):
        state = queue[qi]
        qi += 1
        base = state * width
        fail_base = fail[state] * width
        goto[base:base + width] = goto[fail_base:fail_base + width]
        for letter, nxt in children[state].items():
            goto[base + letter] = nxt * width
            fail[nxt] = goto[fail_base + letter] // width
            queue.append(nxt)
            order.append(nxt)

    visits = [0] * (states * width)
    state = 0
    g = goto
    v = visits
    for letter in txt:
        state = g[state + letter]
        v[state] += 1
    for state in reversed(order):
        v[fail[state] * width] += v[state * width]
    return {p: v[terminal[t] * width] for p, t in zip(patterns, translated)}


def solve(data):
    tokens = data.split()
    n = int(tokens[0])
    patterns = tokens[1:1 + n]
    text = tokens[1 + n] if len(tokens) > 1 + n else b""
    distinct = list(dict.fromkeys(patterns))
    counts = count_all(distinct, text)
    return ("\n".join(str(counts[p]) for p in patterns) + "\n").encode()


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
