
# ============================
# 📂 agente.py
# ============================

import heapq
import random
import time
from typing import Dict, Tuple, Optional, List, Set
from agentePuzzle import successors, GOAL


def reconstruct(came_from: Dict[Tuple[int, ...], Tuple[Optional[Tuple[int, ...]], Optional[str]]],
                state: Tuple[int, ...]) -> List[str]:
    actions = []
    cur = state
    while True:
        parent, act = came_from[cur]
        if parent is None:
            break
        actions.append(act)
        cur = parent
    return list(reversed(actions))


def greedy_best_first(start: Tuple[int, ...], heuristic_fn, max_expansions: int = 100000) -> Optional[List[str]]:
    frontier = []
    heapq.heappush(frontier, (heuristic_fn(start), 0, start))
    came_from = {start: (None, None)}
    expanded = 0

    while frontier and expanded < max_expansions:
        h, _, state = heapq.heappop(frontier)
        if state == GOAL:
            return reconstruct(came_from, state)
        expanded += 1
        for succ, act in successors(state):
            if succ not in came_from:
                came_from[succ] = (state, act)
                heapq.heappush(frontier, (heuristic_fn(succ), random.random(), succ))
    return None


def a_star(start: Tuple[int, ...], heuristic_fn, max_expansions: int = 200000) -> Optional[List[str]]:
    open_heap = []
    g_score = {start: 0}
    heapq.heappush(open_heap, (heuristic_fn(start), 0, start))
    came_from = {start: (None, None)}

    expanded = 0
    closed: Set[Tuple[int, ...]] = set()

    while open_heap and expanded < max_expansions:
        f, g, state = heapq.heappop(open_heap)
        if state in closed:
            continue
        if state == GOAL:
            return reconstruct(came_from, state)
        closed.add(state)
        expanded += 1

        for succ, act in successors(state):
            tentative_g = g + 1
            if succ in closed and tentative_g >= g_score.get(succ, 1_000_000):
                continue
            if tentative_g < g_score.get(succ, 1_000_000):
                g_score[succ] = tentative_g
                came_from[succ] = (state, act)
                heapq.heappush(open_heap, (tentative_g + heuristic_fn(succ), tentative_g, succ))
    return None


