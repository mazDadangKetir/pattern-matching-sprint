"""Count every (possibly overlapping) occurrence of each pattern in a text.

Adaptive engine:
- Few patterns: direct C scans (bytes.count), with a regex lookahead
  count for heavily self-overlapping patterns.
- Short text with many patterns: substring frequencies per pattern
  length, counted in C via collections.Counter over slices.
- Otherwise Aho-Corasick whose transition table is only as wide as
  the alphabet actually used by the patterns (plus one column for
  other letters when the text contains them), with fail links
  stored as row bases so propagation needs no division.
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
    if plain > 20000:
        import re
        return len(re.findall(b"(?=" + re.escape(pattern) + b")", text))
    total = 0
    pos = text.find(pattern)
    while pos != -1:
        total += 1
        pos = text.find(pattern, pos + 1)
    return total


def count_subfreq(patterns, text):
    from collections import Counter
    by_length = {}
    for pattern in patterns:
        by_length.setdefault(len(pattern), []).append(pattern)
    counts = {}
    n = len(text)
    for length, group in by_length.items():
        if length > n:
            for pattern in group:
                counts[pattern] = 0
        elif length == 1:
            freq = Counter(text)
            for pattern in group:
                counts[pattern] = freq[pattern[0]]
        else:
            freq = Counter([text[i:i + length]
                            for i in range(n - length + 1)])
            for pattern in group:
                counts[pattern] = freq[pattern]
    return counts


def count_ac(patterns, text):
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
    terminal = []
    append_child = children.append
    for pattern in translated:
        state = 0
        for letter in pattern:
            nxt = children[state].get(letter)
            if nxt is None:
                nxt = len(children)
                children[state][letter] = nxt
                append_child({})
            state = nxt
        terminal.append(state)

    states = len(children)
    fail_base = [0] * states
    goto = [0] * (states * width)
    queue = []
    append_queue = queue.append
    root = children[0]
    for letter in range(width):
        state = root.get(letter, 0)
        goto[letter] = state * width
        if state:
            append_queue(state)
    qi = 0
    while qi < len(queue):
        state = queue[qi]
        qi += 1
        base = state * width
        fb = fail_base[state]
        goto[base:base + width] = goto[fb:fb + width]
        for letter, nxt in children[state].items():
            goto[base + letter] = nxt * width
            fail_base[nxt] = goto[fb + letter]
            append_queue(nxt)

    visits = [0] * (states * width)
    state = 0
    g = goto
    v = visits
    for letter in txt:
        v[state := g[state + letter]] += 1
    for state in reversed(queue):
        v[fail_base[state]] += v[state * width]
    return {p: v[t * width] for p, t in zip(patterns, terminal)}


def count_all(patterns, text):
    n = len(patterns)
    if n <= 100:
        k = len(set(b"".join(patterns))) or 1
        expected = sum(len(text) / (k ** len(p)) for p in patterns)
        if expected < 5000 or n <= 2:
            return {p: count_one(p, text) for p in patterns}
    lengths = {len(p) for p in patterns}
    if len(text) * len(lengths) < 4 * sum(len(p) for p in patterns):
        return count_subfreq(patterns, text)
    return count_ac(patterns, text)


def solve(data):
    tokens = data.split()
    n = int(tokens[0])
    patterns = tokens[1:1 + n]
    text = tokens[1 + n] if len(tokens) > 1 + n else b""
    distinct = list(dict.fromkeys(patterns))
    counts = count_all(distinct, text)
    return ("\n".join(map(str, map(counts.__getitem__, patterns)))
            + "\n").encode()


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
