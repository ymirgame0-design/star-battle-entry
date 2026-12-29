from os import environ, listdir
from os.path import join

STAR = '*'
EMPTY = '.'

def solve_board(side, need, area_ids):
  cell_total = side * side
  alive = (1 << cell_total) - 1
  row_bits = [0] * side
  col_bits = [0] * side
  area_bits = [0] * side
  for pos in range(cell_total):
    rr, cc = divmod(pos, side)
    marker = 1 << pos
    row_bits[rr] |= marker
    col_bits[cc] |= marker
    area_bits[area_ids[rr][cc]] |= marker
  scopes = row_bits + col_bits + area_bits
  forbidden = [0] * cell_total
  for pos in range(cell_total):
    rr, cc = divmod(pos, side)
    closes = 0
    rr0 = max(0, rr - 1)
    rr1 = min(side, rr + 2)
    cc0 = max(0, cc - 1)
    cc1 = min(side, cc + 2)
    for nr in range(rr0, rr1):
      for nc in range(cc0, cc1):
        neighbor = nr * side + nc
        if neighbor != pos:
          closes |= 1 << neighbor
    forbidden[pos] = closes

  def bit_list(mask):
    while mask:
      low = mask & -mask
      yield low
      mask -= low

  def propagate(avail, taken):
    while True:
      moved = False
      for scope in scopes:
        inside_taken = taken & scope
        inside_avail = avail & scope
        used = inside_taken.bit_count()
        if used > need:
          return None
        left = inside_avail.bit_count()
        if left == 0:
          if used != need:
            return None
          continue
        if used + left == need:
          for spot_bit in bit_list(inside_avail):
            idx = spot_bit.bit_length() - 1
            if not (avail & spot_bit):
              return None
            avail &= ~spot_bit
            taken |= spot_bit
            avail &= ~forbidden[idx]
          moved = True
          break
        if used == need:
          avail &= ~scope
          moved = True
          break
      if not moved:
        return avail, taken

  def descend(avail, taken):
    reduced = propagate(avail, taken)
    if reduced is None:
      return None
    avail, taken = reduced
    if taken.bit_count() == side * need:
      return taken
    chosen_scope = None
    chosen_rank = None
    for scope in scopes:
      present = (taken & scope).bit_count()
      if present >= need:
        continue
      slots = (avail & scope).bit_count()
      remaining = need - present
      spare = slots - remaining
      if spare < 0:
        return None
      key = (spare, slots)
      if chosen_rank is None or key < chosen_rank:
        chosen_rank = key
        chosen_scope = scope
        if spare == 0:
          break
    if chosen_scope is None:
      return None
    bits_here = avail & chosen_scope
    pick = bits_here & -bits_here
    idx = pick.bit_length() - 1
    branch = descend(avail & ~pick & ~forbidden[idx], taken | pick)
    if branch is not None:
      return branch
    return descend(avail & ~pick, taken)

  result = descend(alive, 0)
  if result is None:
    return None
  answer_rows = []
  for rr in range(side):
    current = []
    for cc in range(side):
      spot = rr * side + cc
      current.append(STAR if result >> spot & 1 else EMPTY)
    answer_rows.append(''.join(current))
  return answer_rows

def run():
  source_dir = environ.get('MAKEFUN_INPUT_DIR') or '/input'
  target_dir = environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
  for filename in sorted(listdir(source_dir)):
    if not filename.endswith('.in'):
      continue
    tokens = open(join(source_dir, filename)).read().split()
    puzzles = int(tokens[0])
    cursor = 1
    output_lines = []
    for _ in range(puzzles):
      side = int(tokens[cursor])
      need = int(tokens[cursor + 1])
      cursor += 2
      area_ids = []
      for _ in range(side):
        area_ids.append([int(v) for v in tokens[cursor:cursor + side]])
        cursor += side
      solved = solve_board(side, need, area_ids)
      if solved is None:
        raise RuntimeError('unsolvable board')
      output_lines.extend(solved)
    destination = join(target_dir, filename[:-3] + '.out')
    with open(destination, 'w') as handle:
      handle.write('\n'.join(output_lines) + '\n')

if __name__ == '__main__':
  run()
