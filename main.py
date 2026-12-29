import os
import sys


def solve(n, s, regs):
    # Star Battle exact search; keep the public file protocol unchanged.
    size = n * n
    full = (1 << size) - 1

    row_mask = [0] * n
    col_mask = [0] * n
    reg_mask = [0] * n

    for r in range(n):
        for c in range(n):
            i = r * n + c
            bit = 1 << i
            row_mask[r] |= bit
            col_mask[c] |= bit
            reg_mask[regs[r][c]] |= bit

    units = row_mask + col_mask + reg_mask

    nb = [0] * size
    for r in range(n):
        for c in range(n):
            i = r * n + c
            m = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    rr = r + dr
                    cc = c + dc
                    if 0 <= rr < n and 0 <= cc < n:
                        m |= 1 << (rr * n + cc)
            nb[i] = m

    cell_units = []
    for r in range(n):
        for c in range(n):
            i = r * n + c
            cell_units.append((row_mask[r], col_mask[c], reg_mask[regs[r][c]]))

    def bits(m):
        while m:
            b = m & -m
            yield b
            m ^= b

    def propagate(cand, stars):
        while True:
            changed = False
            for u in units:
                st = stars & u
                c = cand & u
                k = st.bit_count()
                if k > s:
                    return None
                cc = c.bit_count()
                if cc == 0:
                    if k != s:
                        return None
                    continue
                if k + cc == s:
                    for b in bits(c):
                        i = b.bit_length() - 1
                        if not (cand & b):
                            return None
                        cand &= ~b
                        stars |= b
                        cand &= ~nb[i]
                    changed = True
                    break
                if k == s:
                    cand &= ~u
                    changed = True
                    break
            if not changed:
                return cand, stars

    def dfs(cand, stars):
        res = propagate(cand, stars)
        if res is None:
            return None
        cand, stars = res
        if stars.bit_count() == n * s:
            return stars
        best_u = -1
        best_slack = 99
        best_cnt = 99
        for u in units:
            k = (stars & u).bit_count()
            if k >= s:
                continue
            need = s - k
            c = (cand & u).bit_count()
            slack = c - need
            if slack < 0:
                return None
            if slack < best_slack or (slack == best_slack and c < best_cnt):
                best_slack = slack
                best_cnt = c
                best_u = u
                if slack == 0:
                    break
        if best_u < 0:
            return None
        c = cand & best_u
        b = c & -c
        i = b.bit_length() - 1
        # try star
        r = dfs(cand & ~b & ~nb[i], stars | b)
        if r is not None:
            return r
        return dfs(cand & ~b, stars)

    stars = dfs(full, 0)
    if stars is None:
        return None
    out = []
    for r in range(n):
        line = []
        for c in range(n):
            line.append('*' if stars >> (r * n + c) & 1 else '.')
        out.append(''.join(line))
    return out


def main():
    inp = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    outp = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    files = [f for f in os.listdir(inp) if f.endswith('.in')]
    for fn in sorted(files):
        with open(os.path.join(inp, fn), 'r') as f:
            data = f.read().split()
        t = int(data[0])
        p = 1
        all_out = []
        for _ in range(t):
            n = int(data[p]); s = int(data[p + 1]); p += 2
            regs = []
            for r in range(n):
                regs.append([int(x) for x in data[p:p + n]])
                p += n
            g = solve(n, s, regs)
            if g is None:
                raise SystemExit('no solution')
            all_out.extend(g)
        with open(os.path.join(outp, fn[:-3] + '.out'), 'w') as f:
            f.write('\n'.join(all_out) + '\n')


main()
