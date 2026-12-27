"""
Maze_UI.py
----------
Interactive n x n Maze GUI built with Python's built-in `tkinter`.
Features:
    - Variable n x n grid starting at 4x4 (change `n` via spinbox/entry and click Generate n x n)
    - Maximizable / resizable window with dynamic grid scaling
    - Arrow Keys (Up, Down, Left, Right) to move the player
    - Algorithm selector for hints: 'BFS', 'DFS', or 'A*'
    - Live display of each algorithm's visited cell count and path length
    - Keyboard shortcuts: H = toggle hint, N = generate new maze of size n x n, R = reset player
"""

import tkinter as tk
from typing import Dict, Set, Tuple

from Maze import (
    Coord,
    Grid,
    MAZE_4X4,
    find_marker,
    generate_nxn_maze,
    is_walkable,
    solve_with_algorithm,
)

ALGORITHMS: Tuple[str, ...] = ("BFS", "DFS", "A*")
MIN_N = 4
MAX_N = 25
DEFAULT_CELL_PX = 100
MIN_CELL_PX = 18


class MazeApp:
    """Tkinter application supporting variable n x n grids and BFS / DFS / A* hints."""

    def __init__(self, root: tk.Tk, initial_n: int = 4) -> None:
        self.root = root
        self.root.title("Variable n x n Maze — BFS, DFS & A* Explorer")
        self.root.resizable(True, True)

        # Maximize window on Windows; fall back gracefully if unsupported
        try:
            self.root.state("zoomed")
        except tk.TclError:
            pass

        self.n: int = max(MIN_N, initial_n)
        self.cell_px: int = DEFAULT_CELL_PX
        self.selected_algo: tk.StringVar = tk.StringVar(value="BFS")
        self.size_var: tk.StringVar = tk.StringVar(value=str(self.n))

        self.hint_active: bool = False
        self.hint_cells: Set[Coord] = set()
        self.algo_stats: Dict[str, Tuple[int, int]] = {}  # algo -> (visited_count, path_moves)

        self._build_ui()
        self._bind_events()
        self.load_maze(self.n, use_default_4x4=True)

    def _build_ui(self) -> None:
        """Build controls for n x n size, BFS/DFS/A* algorithm selection, canvas, and stats."""
        controls_frame = tk.Frame(self.root, padx=12, pady=8)
        controls_frame.pack(fill=tk.X)

        # --- Size n x n Controls ---
        tk.Label(controls_frame, text="Grid Size n (n x n):", font=("Segoe UI", 10, "bold")).pack(
            side=tk.LEFT
        )

        self.size_spinbox = tk.Spinbox(
            controls_frame,
            from_=MIN_N,
            to=MAX_N,
            width=4,
            textvariable=self.size_var,
            font=("Segoe UI", 10),
        )
        self.size_spinbox.pack(side=tk.LEFT, padx=6)

        tk.Button(
            controls_frame,
            text="Generate n x n",
            command=self.on_apply_size,
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT, padx=10)

        # --- Algorithm Selector (BFS / DFS / A*) ---
        tk.Label(controls_frame, text="Hint Algorithm:", font=("Segoe UI", 10, "bold")).pack(
            side=tk.LEFT
        )

        for algo in ALGORITHMS:
            tk.Radiobutton(
                controls_frame,
                text=algo,
                variable=self.selected_algo,
                value=algo,
                command=self.on_algorithm_changed,
                font=("Segoe UI", 10),
            ).pack(side=tk.LEFT, padx=4)

        # --- Status & Algorithm Visited Cell Counts ---
        status_frame = tk.Frame(self.root, padx=12, pady=4)
        status_frame.pack(fill=tk.X)

        self.status_var = tk.StringVar()
        self.stats_var = tk.StringVar()
        self.help_var = tk.StringVar(
            value="Arrow Keys: Move  •  H: Toggle Hint  •  N: New n x n Maze  •  R: Reset Position"
        )

        tk.Label(status_frame, textvariable=self.status_var, font=("Segoe UI", 11, "bold")).pack(
            anchor="w"
        )
        tk.Label(
            status_frame,
            textvariable=self.stats_var,
            font=("Consolas", 10),
            fg="#1E3A8A",
        ).pack(anchor="w", pady=2)
        tk.Label(status_frame, textvariable=self.help_var, font=("Segoe UI", 9), fg="#555555").pack(
            anchor="w", pady=2
        )

        # --- Action Buttons (packed at bottom so resizing never clips buttons) ---
        btn_frame = tk.Frame(self.root, padx=12, pady=8)
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X)

        tk.Button(
            btn_frame,
            text="Toggle Hint (H)",
            command=self.toggle_hint,
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT, padx=6)

        tk.Button(
            btn_frame,
            text="New Maze (N)",
            command=lambda: self.load_maze(self.n, use_default_4x4=False),
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT, padx=6)

        tk.Button(
            btn_frame,
            text="Reset Player (R)",
            command=self.reset_player,
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT, padx=6)

        # --- Expandable Maze Canvas ---
        self.canvas = tk.Canvas(
            self.root,
            width=self.n * DEFAULT_CELL_PX,
            height=self.n * DEFAULT_CELL_PX,
            bg="#FFFFFF",
            highlightthickness=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

    def _bind_events(self) -> None:
        """Bind arrow keys, shortcuts, and canvas resize events."""
        self.root.bind("<Up>", lambda _e: self.attempt_move(-1, 0))
        self.root.bind("<Down>", lambda _e: self.attempt_move(1, 0))
        self.root.bind("<Left>", lambda _e: self.attempt_move(0, -1))
        self.root.bind("<Right>", lambda _e: self.attempt_move(0, 1))
        self.root.bind("h", lambda _e: self.toggle_hint())
        self.root.bind("H", lambda _e: self.toggle_hint())
        self.root.bind("n", lambda _e: self.load_maze(self.n, use_default_4x4=False))
        self.root.bind("N", lambda _e: self.load_maze(self.n, use_default_4x4=False))
        self.root.bind("r", lambda _e: self.reset_player())
        self.root.bind("R", lambda _e: self.reset_player())
        self.root.bind("<Return>", lambda _e: self.on_apply_size())
        self.canvas.bind("<Configure>", self._on_canvas_resize)

    def _on_canvas_resize(self, event: tk.Event) -> None:
        """Recalculate cell size whenever the window or canvas changes size."""
        avail_w = max(1, event.width)
        avail_h = max(1, event.height)
        square_side = min(avail_w, avail_h)
        new_cell_px = max(MIN_CELL_PX, square_side // self.n)
        if new_cell_px != self.cell_px:
            self.cell_px = new_cell_px
            self.redraw()

    def on_apply_size(self) -> None:
        """Parse user-entered `n` (clamped to [MIN_N, MAX_N]) and generate an n x n maze."""
        raw = self.size_var.get().strip()
        try:
            requested_n = int(raw)
        except ValueError:
            requested_n = self.n

        clamped_n = max(MIN_N, min(MAX_N, requested_n))
        self.size_var.set(str(clamped_n))
        self.load_maze(clamped_n, use_default_4x4=(clamped_n == 4))

    def on_algorithm_changed(self) -> None:
        """Recompute hint and refresh displayed metrics when switching BFS / DFS / A*."""
        self._recompute_all_algorithm_stats()
        if self.hint_active and not self.won:
            self._update_hint_cells_for_selected_algo()
        self.redraw()

    def load_maze(self, n: int, use_default_4x4: bool = False) -> None:
        """Initialize a new n x n maze, fit to current canvas size, and reset player state."""
        self.n = n
        if use_default_4x4 and n == 4:
            self.grid: Grid = [row[:] for row in MAZE_4X4]
        else:
            self.grid = generate_nxn_maze(n, seed=None)

        start = find_marker(self.grid, "S")
        goal = find_marker(self.grid, "E")
        if start is None or goal is None:
            raise ValueError("Generated maze must include 'S' and 'E'.")

        self.start: Coord = start
        self.goal: Coord = goal
        self.player_pos: Coord = self.start
        self.moves: int = 0
        self.won: bool = False
        self.hint_cells.clear()

        self.root.update_idletasks()
        avail_w = max(1, self.canvas.winfo_width())
        avail_h = max(1, self.canvas.winfo_height())
        self.cell_px = max(MIN_CELL_PX, min(avail_w, avail_h) // self.n)

        self._recompute_all_algorithm_stats()
        if self.hint_active:
            self._update_hint_cells_for_selected_algo()
        self.redraw()

    def reset_player(self) -> None:
        """Reset player to start position 'S' and clear moves/win state."""
        self.player_pos = self.start
        self.moves = 0
        self.won = False
        self._recompute_all_algorithm_stats()
        if self.hint_active:
            self._update_hint_cells_for_selected_algo()
        else:
            self.hint_cells.clear()
        self.redraw()

    def attempt_move(self, d_row: int, d_col: int) -> None:
        """Move player by (d_row, d_col) if target cell is inside bounds and not a wall."""
        if self.won:
            return

        nr = self.player_pos[0] + d_row
        nc = self.player_pos[1] + d_col

        if not is_walkable(self.grid, nr, nc):
            return

        self.player_pos = (nr, nc)
        self.moves += 1

        if self.player_pos == self.goal:
            self.won = True
            self.hint_active = False
            self.hint_cells.clear()
            self.algo_stats = {algo: (0, 0) for algo in ALGORITHMS}
        else:
            self._recompute_all_algorithm_stats()
            if self.hint_active:
                self._update_hint_cells_for_selected_algo()

        self.redraw()

    def _recompute_all_algorithm_stats(self) -> None:
        """Run BFS, DFS, and A* from current `player_pos` to `goal` to compare visited counts."""
        if self.won:
            return

        stats: Dict[str, Tuple[int, int]] = {}
        for algo in ALGORITHMS:
            path, visited = solve_with_algorithm(self.grid, self.player_pos, self.goal, algo)
            steps = (len(path) - 1) if path else -1
            stats[algo] = (visited, steps)

        self.algo_stats = stats

    def _update_hint_cells_for_selected_algo(self) -> None:
        """Compute intermediate hint cells for the currently selected algorithm."""
        algo = self.selected_algo.get()
        path, _ = solve_with_algorithm(self.grid, self.player_pos, self.goal, algo)
        self.hint_cells = set(path[1:-1]) if len(path) > 2 else set()

    def toggle_hint(self) -> None:
        """Show or hide hint cells for the currently selected algorithm (BFS, DFS, or A*)."""
        if self.won:
            return
        self.hint_active = not self.hint_active
        if self.hint_active:
            self._recompute_all_algorithm_stats()
            self._update_hint_cells_for_selected_algo()
        else:
            self.hint_cells.clear()
        self.redraw()

    def _cell_fill_color(self, r: int, c: int) -> str:
        """Determine cell background color based on walls, markers, hints, and open paths."""
        if self.grid[r][c] == 1:
            return "#2B2D42"  # Wall
        if (r, c) == self.goal:
            return "#52B788"  # Exit 'E'
        if (r, c) in self.hint_cells:
            return "#FFE66D"  # Selected algorithm hint cell
        if (r, c) == self.start:
            return "#D8F3DC"  # Start 'S'
        return "#F8F9FA"  # Open path

    def redraw(self) -> None:
        """Draw the n x n maze grid, player token, and updated status/visited counters."""
        self.canvas.delete("all")
        cell_px = self.cell_px

        # Center the square n x n grid inside the expanded canvas
        canvas_w = max(self.n * cell_px, self.canvas.winfo_width())
        canvas_h = max(self.n * cell_px, self.canvas.winfo_height())
        offset_x = max(0, (canvas_w - self.n * cell_px) // 2)
        offset_y = max(0, (canvas_h - self.n * cell_px) // 2)

        for r in range(self.n):
            for c in range(self.n):
                x0 = offset_x + c * cell_px
                y0 = offset_y + r * cell_px
                x1 = x0 + cell_px
                y1 = y0 + cell_px

                fill = self._cell_fill_color(r, c)
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline="#ADB5BD", width=1)

                # Show S / E text when cells are large enough to read comfortably
                if cell_px >= 28:
                    font_sz = max(8, min(14, cell_px // 5))
                    if self.grid[r][c] == "S":
                        self.canvas.create_text(
                            x0 + cell_px / 2,
                            y0 + font_sz + 4,
                            text="S",
                            font=("Segoe UI", font_sz, "bold"),
                            fill="#333333",
                        )
                    elif self.grid[r][c] == "E":
                        self.canvas.create_text(
                            x0 + cell_px / 2,
                            y0 + font_sz + 4,
                            text="E",
                            font=("Segoe UI", font_sz, "bold"),
                            fill="#1B4332",
                        )

        # Draw player token
        pr, pc = self.player_pos
        pad = max(3, cell_px // 5)
        px0 = offset_x + pc * cell_px + pad
        py0 = offset_y + pr * cell_px + pad
        px1 = offset_x + (pc + 1) * cell_px - pad
        py1 = offset_y + (pr + 1) * cell_px - pad
        self.canvas.create_oval(
            px0,
            py0,
            px1,
            py1,
            fill="#2563EB",
            outline="#1D4ED8",
            width=2,
        )

        # Update status line
        active_algo = self.selected_algo.get()
        if self.won:
            self.status_var.set(
                f"Grid: {self.n}x{self.n}  |  Reached EXIT 'E' in {self.moves} moves! (Press N or R)"
            )
            self.stats_var.set("Visited Cells -> Goal reached (0 remaining)")
        else:
            _, active_steps = self.algo_stats.get(active_algo, (0, -1))
            steps_str = str(active_steps) if active_steps >= 0 else "None"
            hint_state = "ON" if self.hint_active else "OFF"
            self.status_var.set(
                f"Grid: {self.n}x{self.n}  |  Pos: {self.player_pos}  |  Moves: {self.moves}  |  "
                f"{active_algo} Hint: {hint_state} ({steps_str} steps)"
            )

            parts = []
            for algo in ALGORITHMS:
                visited, steps = self.algo_stats.get(algo, (0, -1))
                step_txt = f"{steps}m" if steps >= 0 else "no path"
                parts.append(f"{algo}: {visited} visited ({step_txt})")
            self.stats_var.set("Visited Cells -> " + "  |  ".join(parts))


def main() -> None:
    root = tk.Tk()
    MazeApp(root, initial_n=4)
    root.mainloop()


if __name__ == "__main__":
    main()