# AlgoMaze

An interactive **n x n maze explorer written in pure Python** that solves the same maze with three classic search algorithms, **BFS**, **DFS** and **A\***, and compares how they behave in real time.

Walk through the maze yourself with the arrow keys, ask for a hint from any of the three algorithms, and watch live statistics show how many cells each one had to visit.

## Features

- Variable grid size from **4x4 up to 25x25**, with a new random maze on demand
- Every generated maze is **guaranteed to be solvable**
- Manual play with the **arrow keys**
- **Hints** drawn on the grid from BFS, DFS or A\*, recalculated after every move
- Live comparison of **visited cells** and **path length** for all three algorithms
- Resizable and maximizable window, the grid scales to fit
- **No external dependencies**, only the Python standard library

## The Algorithms

| | BFS | DFS | A\* |
|---|---|---|---|
| Data structure | FIFO queue (`collections.deque`) | LIFO stack (`list`) | Min-heap (`heapq`) |
| Strategy | Level by level | Deep first, then backtrack | Lowest `f(n) = g(n) + h(n)` first |
| Shortest path? | Yes | No | Yes (Manhattan heuristic) |
| Time (worst case) | O(V) | O(V) | O(V log V) |
| Space | O(V) | O(V) | O(V) |

`V` is the number of cells, which is `n²` for an n x n grid.

### Example results

Visited cells counted on the built-in 4x4 maze and on `generate_nxn_maze(8, seed=17)`:

| Maze | Algorithm | Visited cells | Path (moves) |
|---|---|---|---|
| 4x4 | BFS | 10 | 6 |
| 4x4 | DFS | 11 | 6 |
| 4x4 | A\* | 7 | 6 |
| 8x8 (seed 17) | BFS | 50 | 14 |
| 8x8 (seed 17) | DFS | 41 | 22 |
| 8x8 (seed 17) | A\* | 26 | 14 |

DFS can visit fewer cells than BFS and still return a much longer path. A\* returns the shortest path while visiting the fewest cells in these runs. These are results from two mazes, not a general benchmark.

## Getting Started

**Requirements:** Python 3 with `tkinter` (included with the standard Python installers for Windows and macOS. On some Linux distributions install it with `sudo apt install python3-tk`).

```bash
git clone [https://github.com/ganna-hany/AlgoMaze.git](https://github.com/ganna-hany/AlgoMaze.git)
cd AlgoMaze
python Maze_UI.py
