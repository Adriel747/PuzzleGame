
import random
from typing import List, Tuple, Optional

N = 4  # 4x4 puzzle
GOAL = tuple(list(range(1, N*N)) + [0])


def index_to_rc(index: int) -> Tuple[int, int]:
    return divmod(index, N)


def rc_to_index(r: int, c: int) -> int:
    return r * N + c


def is_solvable(state: Tuple[int, ...]) -> bool:
    arr = [x for x in state if x != 0]
    inv = 0
    for i in range(len(arr)):
        for j in range(i+1, len(arr)):
            if arr[i] > arr[j]:
                inv += 1

    if N % 2 == 1:
        return (inv % 2) == 0
    else:
        blank_row = N - (state.index(0) // N)
        return (inv + blank_row) % 2 == 0


def successors(state: Tuple[int, ...]) -> List[Tuple[Tuple[int, ...], str]]:
    z = state.index(0)
    r, c = index_to_rc(z)
    result = []

    if r > 0:
        new = list(state)
        new[z], new[z - N] = new[z - N], new[z]
        result.append((tuple(new), 'U'))
    if r < N-1:
        new = list(state)
        new[z], new[z + N] = new[z + N], new[z]
        result.append((tuple(new), 'D'))
    if c > 0:
        new = list(state)
        new[z], new[z - 1] = new[z - 1], new[z]
        result.append((tuple(new), 'L'))
    if c < N-1:
        new = list(state)
        new[z], new[z + 1] = new[z + 1], new[z]
        result.append((tuple(new), 'R'))

    return result


# --- Heurísticas ---

def h_misplaced(state: Tuple[int, ...]) -> int:
    return sum(1 for i, v in enumerate(state) if v != 0 and v != GOAL[i])


def h_manhattan(state: Tuple[int, ...]) -> int:
    s = 0
    for i, v in enumerate(state):
        if v == 0:
            continue
        goal_index = v - 1
        r1, c1 = index_to_rc(i)
        r2, c2 = index_to_rc(goal_index)
        s += abs(r1 - r2) + abs(c1 - c2)
    return s


def h_linear_conflict(state: Tuple[int, ...]) -> int:
    man = h_manhattan(state)
    conflict = 0

    for r in range(N):
        row_tiles = []
        for c in range(N):
            i = rc_to_index(r, c)
            v = state[i]
            if v == 0:
                continue
            goal_r, goal_c = index_to_rc(v-1)
            if goal_r == r:
                row_tiles.append((c, v))
        for a in range(len(row_tiles)):
            for b in range(a+1, len(row_tiles)):
                ga = (row_tiles[a][1]-1) % N
                gb = (row_tiles[b][1]-1) % N
                if ga > gb:
                    conflict += 1

    for c in range(N):
        col_tiles = []
        for r in range(N):
            i = rc_to_index(r, c)
            v = state[i]
            if v == 0:
                continue
            goal_r, goal_c = index_to_rc(v-1)
            if goal_c == c:
                col_tiles.append((r, v))
        for a in range(len(col_tiles)):
            for b in range(a+1, len(col_tiles)):
                ga = (col_tiles[a][1]-1) // N
                gb = (col_tiles[b][1]-1) // N
                if ga > gb:
                    conflict += 1

    return man + 2 * conflict


HEURISTICS = {
    'misplaced': h_misplaced,
    'manhattan': h_manhattan,
    'linear_conflict': h_linear_conflict,
}


def generate_random_solvable(shuffles: int = 100) -> Tuple[int, ...]:
    state = list(GOAL)
    for _ in range(shuffles):
        succs = successors(tuple(state))
        state, _ = random.choice(succs)
        state = list(state)
    return tuple(state)

