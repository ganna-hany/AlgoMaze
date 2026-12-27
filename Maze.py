"""
Maze.py
-------
Algorithm module for variable n x n grid mazes.
Cell legend:
    0 = open path
    1 = wall
    'S' = start position (top-left: (0, 0))
    'E' = exit (goal) position (bottom-right: (n - 1, n - 1))

Includes:
    - BFS: Breadth-First Search (shortest path on unweighted grids)
    - DFS: Depth-First Search (depth-first exploration; valid path, not necessarily shortest)
    - A*:  A-Star Search with Manhattan distance heuristic (shortest path with guided expansion)
    - generate_nxn_maze: Builds a guaranteed-solvable n x n maze (exact 4x4 preset for n == 4)
"""

from collections import deque
import heapq
import random
from typing import Dict, List, Optional, Set, Tuple

Coord = Tuple[int, int]  # (row, col)
Grid = List[List[object]]

# 4-directional moves: (d_row, d_col, human_label)
DIRECTIONS: List[Tuple[int, int, str]] = [
    (-1, 0, "Up"),
    (1, 0, "Down"),
    (0, -1, "Left"),
    (0, 1, "Right"),
]

# Default 4x4 maze used when n == 4
MAZE_4X4: Grid = [
    ["S", 0, 1, 0],
    [1, 0, 1, 0],
    [0, 0, 0, 0],
    [0, 1, 1, "E"],
]


def is_walkable(grid: Grid, row: int, col: int) -> bool:
    """Return True if (row, col) is inside grid bounds and is not a wall (1)."""
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0

    if not (0 <= row < rows and 0 <= col < cols):
        return False

    return grid[row][col] != 1


def find_marker(grid: Grid, target: object) -> Optional[Coord]:
    """Locate the first (row, col) matching `target` ('S' or 'E')."""
    for r_idx, row in enumerate(grid):
        for c_idx, val in enumerate(row):
            if val == target:
                return (r_idx, c_idx)
    return None


def _reconstruct_path(parent: Dict[Coord, Optional[Coord]], goal: Coord) -> List[Coord]:
    """Reconstruct path from start to `goal` using `parent` pointers."""
    if goal not in parent:
        return []

    path: List[Coord] = []
    step: Optional[Coord] = goal
    while step is not None:
        path.append(step)
        step = parent[step]
    path.reverse()
    return path


def manhattan_distance(a: Coord, b: Coord) -> int:
    """Admissible heuristic for 4-neighbor grids: |r1 - r2| + |c1 - c2|."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def bfs_shortest_path(grid: Grid, start: Coord, goal: Coord) -> Tuple[List[Coord], int]:
    """
    Breadth-First Search (BFS) using a FIFO queue.
    Guarantees a minimum-step path on an unweighted grid.

    Returns:
        (path, visited_count) where `visited_count` is cells popped from the queue.
    """
    if not is_walkable(grid, start[0], start[1]) or not is_walkable(grid, goal[0], goal[1]):
        return [], 0

    queue: deque[Coord] = deque([start])
    parent: Dict[Coord, Optional[Coord]] = {start: None}
    visited_count = 0

    while queue:
        current = queue.popleft()
        visited_count += 1

        if current == goal:
            break

        cur_r, cur_c = current
        for dr, dc, _ in DIRECTIONS:
            nxt: Coord = (cur_r + dr, cur_c + dc)
            if not is_walkable(grid, nxt[0], nxt[1]) or nxt in parent:
                continue
            parent[nxt] = current
            queue.append(nxt)

    return _reconstruct_path(parent, goal), visited_count


def dfs_path(grid: Grid, start: Coord, goal: Coord) -> Tuple[List[Coord], int]:
    """
    Iterative Depth-First Search (DFS) using a LIFO stack.
    Explores along a branch before backtracking. Finds a valid path, though not
    necessarily the shortest one.

    Returns:
        (path, visited_count) where `visited_count` is cells popped from the stack.
    """
    if not is_walkable(grid, start[0], start[1]) or not is_walkable(grid, goal[0], goal[1]):
        return [], 0

    stack: List[Coord] = [start]
    parent: Dict[Coord, Optional[Coord]] = {start: None}
    visited_count = 0

    while stack:
        current = stack.pop()
        visited_count += 1

        if current == goal:
            break

        cur_r, cur_c = current
        # Push neighbors onto stack; reversing keeps `DIRECTIONS` order when popped
        for dr, dc, _ in reversed(DIRECTIONS):
            nxt: Coord = (cur_r + dr, cur_c + dc)
            if not is_walkable(grid, nxt[0], nxt[1]) or nxt in parent:
                continue
            parent[nxt] = current
            stack.append(nxt)

    return _reconstruct_path(parent, goal), visited_count


def astar_shortest_path(grid: Grid, start: Coord, goal: Coord) -> Tuple[List[Coord], int]:
    """
    A* Search using f(n) = g(n) + h(n), where:
        g(n) = exact step cost from `start` to `n`
        h(n) = Manhattan distance from `n` to `goal`

    Returns:
        (path, visited_count) where `visited_count` is cells popped from the min-heap.
    """
    if not is_walkable(grid, start[0], start[1]) or not is_walkable(grid, goal[0], goal[1]):
        return [], 0

    # Heap entries: (f_score, g_score, coord)
    open_heap: List[Tuple[int, int, Coord]] = [(manhattan_distance(start, goal), 0, start)]
    parent: Dict[Coord, Optional[Coord]] = {start: None}
    g_cost: Dict[Coord, int] = {start: 0}
    closed: Set[Coord] = set()
    visited_count = 0

    while open_heap:
        _, cur_g, current = heapq.heappop(open_heap)

        if current in closed:
            continue
        closed.add(current)
        visited_count += 1

        if current == goal:
            break

        cur_r, cur_c = current
        for dr, dc, _ in DIRECTIONS:
            nxt: Coord = (cur_r + dr, cur_c + dc)
            if not is_walkable(grid, nxt[0], nxt[1]) or nxt in closed:
                continue

            tentative_g = cur_g + 1
            if tentative_g < g_cost.get(nxt, float("inf")):
                g_cost[nxt] = tentative_g
                parent[nxt] = current
                f_score = tentative_g + manhattan_distance(nxt, goal)
                heapq.heappush(open_heap, (f_score, tentative_g, nxt))

    return _reconstruct_path(parent, goal), visited_count


def remaining_shortest_steps(grid: Grid, current_pos: Coord, goal: Coord) -> Optional[int]:
    """Return the minimum number of steps remaining from `current_pos` to `goal`."""
    path, _ = bfs_shortest_path(grid, current_pos, goal)
    if not path:
        return None
    return len(path) - 1


def solve_with_algorithm(
    grid: Grid, start: Coord, goal: Coord, algorithm: str
) -> Tuple[List[Coord], int]:
    """Dispatch pathfinding to 'BFS', 'DFS', or 'A*'."""
    algo_key = algorithm.upper()
    if algo_key == "BFS":
        return bfs_shortest_path(grid, start, goal)
    if algo_key == "DFS":
        return dfs_path(grid, start, goal)
    if algo_key in ("A*", "ASTAR"):
        return astar_shortest_path(grid, start, goal)
    raise ValueError(f"Unsupported algorithm: {algorithm}")


def generate_nxn_maze(
    n: int, wall_prob: float = 0.28, seed: Optional[int] = None
) -> Grid:
    """
    Generate an n x n grid maze (n >= 4):
      - When n == 4 and seed is None, returns the classic 4x4 preset `MAZE_4X4`.
      - For any n >= 4 (or seeded n == 4), randomly places walls (`1`) with probability
        `wall_prob`, then verifies reachability from (0, 0) to (n-1, n-1) via BFS.
      - If no path exists yet, carves a guaranteed open corridor path from 'S' to 'E'
        so every generated grid is solvable.
    """
    if n < 4:
        raise ValueError("Grid size n must be at least 4 (4x4).")

    if n == 4 and seed is None:
        return [row[:] for row in MAZE_4X4]

    rng = random.Random(seed)
    start: Coord = (0, 0)
    goal: Coord = (n - 1, n - 1)

    grid: Grid = [[0 for _ in range(n)] for _ in range(n)]
    for r in range(n):
        for c in range(n):
            if (r, c) not in (start, goal) and rng.random() < wall_prob:
                grid[r][c] = 1

    grid[start[0]][start[1]] = "S"
    grid[goal[0]][goal[1]] = "E"

    # Guarantee at least one valid path exists from 'S' to 'E'
    path, _ = bfs_shortest_path(grid, start, goal)
    if not path:
        r, c = start
        while (r, c) != goal:
            if r < goal[0] and (c == goal[1] or rng.random() < 0.55):
                r += 1
            elif c < goal[1]:
                c += 1
            elif r > 0 and rng.random() < 0.25:
                r -= 1

            if (r, c) not in (start, goal):
                grid[r][c] = 0

    return grid


if __name__ == "__main__":
    sample_maze: Grid = [row[:] for row in MAZE_4X4]
    s = find_marker(sample_maze, "S")
    e = find_marker(sample_maze, "E")

    for name, fn in [
        ("BFS", bfs_shortest_path),
        ("DFS", dfs_path),
        ("A*", astar_shortest_path),
    ]:
        p, count = fn(sample_maze, s, e)
        print(f"{name:3s} -> moves: {len(p) - 1}, visited cells: {count}, path: {p}")