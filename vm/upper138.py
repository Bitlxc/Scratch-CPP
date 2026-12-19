"""Build immutable case data; lookups and buffer writes execute in Scratch."""


def uppercase_pairs():
    source, target = [], []
    for cp in range(65536):
        upper = chr(cp).upper()
        if len(upper) == 1 and ord(upper) <= 65535 and ord(upper) != cp:
            source.append(cp)
            target.append(ord(upper))
    return source, target
