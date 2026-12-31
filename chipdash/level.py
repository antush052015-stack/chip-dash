"""Loads a text map into the column bit masks the engine uses."""


def load(path):
    meta, rows = {}, []
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith(";"):
            key, _, value = line[1:].partition(":")
            meta[key.strip()] = value.split()
        elif line:
            rows.append(line)
    if len(rows) != 15 or len({len(r) for r in rows}) != 1:
        raise ValueError("a level needs 15 rows of equal length")
    width = len(rows[0])
    blocks, spikes, coins = [0] * width, [0] * width, []
    for y, line in enumerate(rows):
        bit = 14 - y
        for x, ch in enumerate(line):
            if ch == "#":
                blocks[x] |= 1 << bit
            elif ch == "^":
                spikes[x] |= 1 << bit
            elif ch == "o":
                coins.append((x, bit))
    coins.sort()
    ports = [int(v) for v in meta["portals"]]
    if len(coins) != 3 or len(ports) != 3:
        raise ValueError("the engine expects 3 coins and 3 portals")
    return int(meta["width"][0]), blocks, spikes, coins, ports
