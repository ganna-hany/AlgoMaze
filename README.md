# AlgoMaze

An interactive **n x n maze explorer written in pure Python** that solves the same maze with three classic search algorithms, **BFS**, **DFS** and **A\***, and compares how they behave in real time.

Walk through the maze yourself with the arrow keys, ask for a hint from any of the three algorithms, and watch live statistics show how many cells each one had to visit.

![AlgoMaze screenshot](docs/screenshot.png)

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
git clone https://github.com/ganna-hany/AlgoMaze.git
cd AlgoMaze
python Maze_UI.py
```

You can also run the algorithms alone in the terminal:

```bash
python Maze.py
```

```
BFS -> moves: 6, visited cells: 10, path: [...]
DFS -> moves: 6, visited cells: 11, path: [...]
A*  -> moves: 6, visited cells: 7,  path: [...]
```

## Controls

| Key | Action |
|---|---|
| Arrow keys | Move the player |
| `H` | Show or hide the hint |
| `N` | Generate a new maze of the current size |
| `R` | Reset the player to the start |
| `Enter` | Apply the grid size from the spinbox |

## Project Structure

```
AlgoMaze/
├── Maze.py        # Algorithms and maze generation (no GUI code)
├── Maze_UI.py     # tkinter interface
├── docs/
│   └── screenshot.png
└── README.md
```

- **`Maze.py`** holds BFS, DFS, A\*, the Manhattan heuristic, path reconstruction and the maze generator. It has no GUI code, so it can be reused and tested on its own.
- **`Maze_UI.py`** holds the `MazeApp` class, which draws the grid, handles input and calls the algorithms through one dispatch function, `solve_with_algorithm`.

## How the Maze Is Generated

`generate_nxn_maze(n, wall_prob=0.28, seed=None)` places walls at random, then runs BFS from `S` to `E`. If no path exists, it carves an open corridor from start to exit, so the maze is always solvable. Passing a `seed` makes a maze reproducible. `n == 4` without a seed returns the built-in 4x4 preset.

## Python Concepts Used

| Area | What the project uses |
|---|---|
| Data structures | `deque`, a list as a stack, `heapq` priority queue, `dict` for parent pointers and costs, `set` for hints and closed nodes |
| Type hints | `typing` with aliases such as `Coord` and `Grid`, and `Optional`, `Tuple`, `Dict`, `List`, `Set` |
| Algorithms | Iterative DFS, BFS, A\* with an admissible heuristic, path reconstruction from parent pointers |
| Object-oriented design | A `MazeApp` class holding the application state and behavior |
| GUI programming | `tkinter` with `Canvas`, `Frame`, `Spinbox`, `Radiobutton`, `StringVar` |
| Event-driven code | Key bindings and a `<Configure>` handler that rescales the grid when the window changes size |
| Modular design | Algorithm logic separated from the interface, one dispatch function between them |
| Procedural generation | `random.Random(seed)` for reproducible mazes and a guaranteed-solvable fallback |
| Defensive coding | Guard clauses for invalid start or goal, clamped user input, `try/except` around parsing and window state |
| Clean code | Docstrings, named constants, f-strings and a `__main__` guard |

## Ideas for Future Work

- Animate the search step by step so the exploration order is visible
- Add Dijkstra's algorithm and a weighted-cell mode
- Add unit tests for the algorithms with `pytest`
- Use a perfect-maze generator such as recursive backtracking

  

## Author

Built by **[ganna-hany](https://github.com/ganna-hany)**. Feedback and suggestions are welcome.
