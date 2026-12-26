#!/usr/bin/env python3
"""Lights Out Blitz - exact minimum number of presses.

The press-effect matrix depends only on the board size N, so it is reduced
once per size: a Gauss-Jordan pass over the matrix augmented with an
identity block records, for every pivot unknown, the exact set of board
lights that determines it, the parity conditions a board must satisfy to
be solvable at all, and a basis of the quiet patterns (press sets that
change nothing).  Each board then costs a few parity dot products on
Python ints plus a scan of the quiet-pattern combinations for the
lightest solution.
"""
import sys, os, glob


def read_input():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            return f.read(), None
    ins = sorted(glob.glob('/input/*.in'))
    if len(ins) == 1:
        with open(ins[0]) as f:
            data = f.read()
        stem = os.path.splitext(os.path.basename(ins[0]))[0]
        return data, '/output/%s.out' % stem
    return sys.stdin.read(), None


def write_output(text, outpath):
    if outpath:
        os.makedirs('/output', exist_ok=True)
        with open(outpath, 'w') as f:
            f.write(text)
    else:
        sys.stdout.write(text)


def build_operator(N):
    # Cell (r, c) uses bit r*N + (N-1-c) everywhere (board rows are read as
    # binary numbers, so this matches the parsed board int directly).
    n = N * N
    lowmask = (1 << n) - 1
    rows = []
    for r in range(N):
        for c in range(N):
            i = r * N + (N - 1 - c)
            mask = 1 << i
            if c > 0:
                mask |= 1 << (i + 1)
            if c < N - 1:
                mask |= 1 << (i - 1)
            if r > 0:
                mask |= 1 << (i - N)
            if r < N - 1:
                mask |= 1 << (i + N)
            rows.append(mask | (1 << (n + i)))
    where = [-1] * n
    row = 0
    for col in range(n):
        bit = 1 << col
        piv = -1
        for i in range(row, n):
            if rows[i] & bit:
                piv = i
                break
        if piv < 0:
            continue
        rows[row], rows[piv] = rows[piv], rows[row]
        where[col] = row
        prow = rows[row]
        for i in range(n):
            if i != row and (rows[i] & bit):
                rows[i] ^= prow
        row += 1
        if row == n:
            break
    pivots = []
    for col in range(n):
        w = where[col]
        if w >= 0:
            pivots.append((col, rows[w] >> n))
    consistency = []
    for i in range(n):
        if (rows[i] & lowmask) == 0:
            t = rows[i] >> n
            if t:
                consistency.append(t)
    combos = [0]
    for free in range(n):
        if where[free] == -1:
            vec = 1 << free
            for col in range(n):
                w = where[col]
                if w >= 0 and ((rows[w] >> free) & 1):
                    vec |= 1 << col
            combos += [cb ^ vec for cb in combos]
    return pivots, consistency, combos


def min_presses(op, b):
    pivots, consistency, combos = op
    for t in consistency:
        if (t & b).bit_count() & 1:
            return -1
    x = 0
    for col, t in pivots:
        if (t & b).bit_count() & 1:
            x |= 1 << col
    best = x.bit_count()
    for cb in combos[1:]:
        pc = (x ^ cb).bit_count()
        if pc < best:
            best = pc
    return best


def main():
    data, outpath = read_input()
    toks = data.split()
    if not toks:
        return
    B = int(toks[0])
    idx = 1
    ops = {}
    out = []
    for _ in range(B):
        N = int(toks[idx])
        idx += 1
        b = 0
        for r in range(N):
            b |= int(toks[idx], 2) << (r * N)
            idx += 1
        op = ops.get(N)
        if op is None:
            op = build_operator(N)
            ops[N] = op
        out.append(str(min_presses(op, b)))
    write_output('\n'.join(out) + '\n', outpath)


if __name__ == '__main__':
    main()
