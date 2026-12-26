#!/usr/bin/env python3
"""Lights Out Blitz - exact minimum number of presses (GF(2) + nullspace enum)."""
import sys, os, glob


def read_input():
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as f:
            return f.read(), None
    ins = glob.glob('/input/*.in')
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


def gf_solve(N, board):
    n = N * N
    rows = []
    for r in range(N):
        for c in range(N):
            mask = 0
            for dr, dc in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < N and 0 <= nc < N:
                    mask |= 1 << (nr * N + nc)
            if board[r][c]:
                mask |= 1 << n
            rows.append(mask)
    where = [-1] * n
    row = 0
    for col in range(n):
        bit = 1 << col
        piv = -1
        for i in range(row, n):
            if rows[i] & bit:
                piv = i
                break
        if piv == -1:
            continue
        rows[row], rows[piv] = rows[piv], rows[row]
        where[col] = row
        prow = rows[row]
        for i in range(n):
            if i != row and (rows[i] & bit):
                rows[i] ^= prow
        row += 1
    varmask = (1 << n) - 1
    for i in range(n):
        if (rows[i] & varmask) == 0 and (rows[i] >> n) & 1:
            return None, None
    particular = 0
    for col in range(n):
        r = where[col]
        if r != -1 and ((rows[r] >> n) & 1):
            particular |= 1 << col
    basis = []
    for free in range(n):
        if where[free] == -1:
            vec = 1 << free
            for col in range(n):
                r = where[col]
                if r != -1 and ((rows[r] >> free) & 1):
                    vec |= 1 << col
            basis.append(vec)
    return particular, basis


def chase_min(N, board):
    """Meet-in-the-middle fallback: enumerate first-row presses, chase down."""
    best = None
    for first in range(1 << N):
        grid = [row[:] for row in board]
        presses = [[0] * N for _ in range(N)]
        total = 0
        for c in range(N):
            if (first >> c) & 1:
                presses[0][c] = 1
                total += 1
                for dr, dc in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = dr, c + dc
                    if 0 <= nr < N and 0 <= nc < N:
                        grid[nr][nc] ^= 1
        for r in range(1, N):
            for c in range(N):
                if grid[r - 1][c]:
                    presses[r][c] = 1
                    total += 1
                    for dr, dc in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < N and 0 <= nc < N:
                            grid[nr][nc] ^= 1
        if all(v == 0 for v in grid[N - 1]):
            if best is None or total < best:
                best = total
    return -1 if best is None else best


def min_presses(N, board):
    particular, basis = gf_solve(N, board)
    if particular is None:
        return -1
    if len(basis) > 22:
        return chase_min(N, board)
    best = bin(particular).count('1')
    k = len(basis)
    # Gray-code style enumeration over nullspace
    cur = particular
    prev_gray = 0
    for mask in range(1, 1 << k):
        gray = mask ^ (mask >> 1)
        diff = gray ^ prev_gray
        idx = diff.bit_length() - 1
        cur ^= basis[idx]
        prev_gray = gray
        pc = bin(cur).count('1')
        if pc < best:
            best = pc
    return best


def main():
    data, outpath = read_input()
    lines = [ln.strip() for ln in data.strip().splitlines() if ln.strip() != '']
    if not lines:
        return
    B = int(lines[0])
    idx = 1
    out = []
    for _ in range(B):
        N = int(lines[idx]); idx += 1
        board = []
        for i in range(N):
            s = lines[idx]; idx += 1
            board.append([1 if ch == '1' else 0 for ch in s[:N]])
        out.append(str(min_presses(N, board)))
    write_output('\n'.join(out) + '\n', outpath)


if __name__ == '__main__':
    main()
