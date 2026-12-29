import os


def solve(n, s, regions):
    size = n * n
    full = (1 << size) - 1
    row_bits = [0] * n
    col_bits = [0] * n
    region_bits = [0] * n
    for r in range(n):
        for c in range(n):
            i = r * n + c
            bit = 1 << i
            row_bits[r] |= bit
            col_bits[c] |= bit
            region_bits[regions[r][c]] |= bit
    groups = row_bits + col_bits + region_bits
    adjacent = [0] * size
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
            adjacent[i] = m

    def bits(m):
        while m:
            b = m & -m
            yield b
            m ^= b

    def propagate(avail, picked):
        while True:
            changed = False
            for u in groups:
                st = picked & u
                c = avail & u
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
                        if not (avail & b):
                            return None
                        avail &= ~b
                        picked |= b
                        avail &= ~adjacent[i]
                    changed = True
                    break
                if k == s:
                    avail &= ~u
                    changed = True
                    break
            if not changed:
                return avail, picked

    def dfs(avail, picked):
        res = propagate(avail, picked)
        if res is None:
            return None
        avail, picked = res
        if picked.bit_count() == n * s:
            return picked
        pick_group = -1
        pick_slack = 99
        pick_count = 99
        for u in groups:
            k = (picked & u).bit_count()
            if k >= s:
                continue
            need = s - k
            c = (avail & u).bit_count()
            slack = c - need
            if slack < 0:
                return None
            if slack < pick_slack or (slack == pick_slack and c < pick_count):
                pick_slack = slack
                pick_count = c
                pick_group = u
                if slack == 0:
                    break
        if pick_group < 0:
            return None
        c = avail & pick_group
        b = c & -c
        i = b.bit_length() - 1
        r = dfs(avail & ~b & ~adjacent[i], picked | b)
        if r is not None:
            return r
        return dfs(avail & ~b, picked)

    picked = dfs(full, 0)
    if picked is None:
        return None
    return [
        ''.join('*' if picked >> (r * n + c) & 1 else '.' for c in range(n))
        for r in range(n)
    ]


def run():
    inp = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    outp = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    files = [f for f in os.listdir(inp) if f.endswith('.in')]
    for fn in sorted(files):
        with open(os.path.join(inp, fn), 'r') as f:
            data = f.read().split()
        t = int(data[0])
        p = 1
        answer_lines = []
        for _ in range(t):
            n = int(data[p]); s = int(data[p + 1]); p += 2
            regions = []
            for r in range(n):
                regions.append([int(x) for x in data[p:p + n]])
                p += n
            g = solve(n, s, regions)
            if g is None:
                raise SystemExit('no solution')
            answer_lines.extend(g)
        with open(os.path.join(outp, fn[:-3] + '.out'), 'w') as f:
            f.write('\n'.join(answer_lines) + '\n')
