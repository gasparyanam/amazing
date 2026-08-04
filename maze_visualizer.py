"""
A-Maze-ing ASCII Visualizer Module.

Handles parsing of the hex maze file, terminal rendering,
interactive menu, and animations.
"""

import shutil
import sys
import termios
import time
from collections.abc import Iterator
from typing import Any, ClassVar

from mazegen import MazeGenerator


# Direction deltas for path traversal: (row_delta, col_delta)
DIRECTIONS: dict[str, tuple[int, int]] = {
    "N": (-1, 0),
    "S": (1, 0),
    "E": (0, 1),
    "W": (0, -1),
}


class MazeVisualizer:
    """Interactive ASCII visualizer for generated mazes.

    Reads the hex-encoded maze output file, converts it to
    Unicode box-drawing characters, and provides an interactive
    terminal UI with animations.
    """

    COLORS: ClassVar[dict[str, str]] = {
        "reset": "\033[0m",
        "clear_home": "\033[2J\033[H",
        "hide_cursor": "\033[?25l",
        "show_cursor": "\033[?25h",
        "indigo": "\033[38;2;167;139;250m",
        "navy": "\033[38;2;96;165;250m",
        "khaki": "\033[38;2;253;224;71m",
        "anthracite": "\033[38;2;203;213;225m",
        "path": "\033[38;2;255;50;50m",
        "start": "\033[38;2;34;197;94;1m",
        "end": "\033[38;2;239;68;68;1m",
        "pattern_42": "\033[38;2;250;200;250m",
    }

    COLOR_NAMES: ClassVar[list[str]] = [
        "indigo",
        "navy",
        "khaki",
        "anthracite",
    ]

    BOX_CHARS: ClassVar[dict[tuple[bool, bool, bool, bool], str]] = {
        (True, True, True, True): "╋",
        (True, True, True, False): "┫",
        (True, True, False, True): "┣",
        (False, False, True, True): "━",
        (True, True, False, False): "┃",
        (True, False, True, True): "┻",
        (False, True, True, True): "┳",
        (True, False, False, True): "┗",
        (True, False, True, False): "┛",
        (False, True, False, True): "┏",
        (False, True, True, False): "┓",
        (True, False, False, False): "╹",
        (False, True, False, False): "╻",
        (False, False, True, False): "╸",
        (False, False, False, True): "╺",
        (False, False, False, False): " ",
    }

    DIR_CHARS: ClassVar[dict[str, str]] = {
        "N": "✦", "S": "✦", "E": "✦", "W": "✦"
    }

    def __init__(
        self,
        output_file: str,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit_pos: tuple[int, int],
        perfect: bool,
        seed: Any,
        algorithm: str,
    ) -> None:
        """Initialise the visualizer with maze parameters.

        Args:
            output_file: Path to the hex maze output file.
            width: Maze width in cells.
            height: Maze height in cells.
            entry: (x, y) coordinates of the entry cell.
            exit_pos: (x, y) coordinates of the exit cell.
            perfect: Whether the maze is perfect.
            seed: Random seed value (str or None).
            algorithm: Algorithm name ('dfs' or 'prim').
        """
        self.output_file: str = output_file
        self.width: int = width
        self.height: int = height
        self.entry: tuple[int, int] = entry
        self.exit_pos: tuple[int, int] = exit_pos
        self.perfect: bool = perfect
        self.seed: Any = seed
        self.algorithm: str = algorithm

    # ------------------------------------------------------------------
    # Terminal helpers
    # ------------------------------------------------------------------

    def set_echo(self, enable: bool) -> None:
        """Manage terminal cursor visibility and echo modes."""
        fd: int = sys.stdin.fileno()
        attr: list[Any] = termios.tcgetattr(fd)
        if enable:
            attr[3] |= termios.ECHO
            print(self.COLORS["show_cursor"], end="", flush=True)
        else:
            attr[3] &= ~termios.ECHO
            print(self.COLORS["hide_cursor"], end="", flush=True)
        termios.tcsetattr(fd, termios.TCSANOW, attr)

    def _flush_input(self) -> None:
        """Clear keyboard buffer."""
        termios.tcflush(sys.stdin, termios.TCIFLUSH)

    # ------------------------------------------------------------------
    # Maze file parsing
    # ------------------------------------------------------------------

    def parse_maze_file(
        self, filepath: str
    ) -> tuple[list[str], tuple[int, int], tuple[int, int], str]:
        """Read the hex maze file; return grid, entry, exit, and path.

        Args:
            filepath: Path to the maze output file.

        Returns:
            A tuple of (hex_grid_rows, entry, exit, path_string).
        """
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                content: str = f.read().strip()
        except FileNotFoundError:
            print(f"Error: Maze output file '{filepath}' not found.")
            sys.exit(1)

        parts: list[str] = content.replace("\r", "").split("\n\n")
        if len(parts) < 2:
            print(f"Error: Invalid maze file format in '{filepath}'.")
            sys.exit(1)

        hex_grid: list[str] = parts[0].splitlines()
        footer_lines: list[str] = parts[1].splitlines()

        try:
            entry_x, entry_y = map(int, footer_lines[0].split(","))
            exit_x, exit_y = map(int, footer_lines[1].split(","))
            path: str = footer_lines[2] if len(footer_lines) > 2 else ""
        except (IndexError, ValueError) as e:
            print(f"Error parsing maze footer data: {e}")
            sys.exit(1)

        return hex_grid, (entry_x, entry_y), (exit_x, exit_y), path

    # ------------------------------------------------------------------
    # ASCII grid construction
    # ------------------------------------------------------------------

    def build_ascii_grid(self, hex_grid: list[str]) -> list[list[str]]:
        """Convert the hexadecimal grid into a box-drawing matrix.

        Each maze cell occupies a 4-wide × 2-tall area in the ASCII
        grid, plus one extra row/column for boundaries.

        Args:
            hex_grid: List of hex-encoded row strings.

        Returns:
            2-D list of single-character strings.
        """
        height: int = len(hex_grid)
        width: int = len(hex_grid[0]) if height > 0 else 0

        grid_h: int = height * 2 + 1
        grid_w: int = width * 4 + 1

        ascii_grid: list[list[str]] = [
            [" " for _ in range(grid_w)] for _ in range(grid_h)
        ]

        # Place corner placeholders
        for y in range(height + 1):
            for x in range(width + 1):
                ascii_grid[y * 2][x * 4] = "+"

        # Draw walls from hex values
        for y in range(height):
            for x in range(width):
                val: int = int(hex_grid[y][x], 16)

                # bit 0 — North
                if val & 1:
                    for i in range(1, 4):
                        ascii_grid[y * 2][x * 4 + i] = "-"
                # bit 1 — East
                if val & 2:
                    ascii_grid[y * 2 + 1][x * 4 + 4] = "|"
                # bit 2 — South
                if val & 4:
                    for i in range(1, 4):
                        ascii_grid[y * 2 + 2][x * 4 + i] = "-"
                # bit 3 — West
                if val & 8:
                    ascii_grid[y * 2 + 1][x * 4] = "|"
                # Fully walled cell → pattern-42 fill
                if val == 15:
                    for i in range(1, 4):
                        ascii_grid[y * 2 + 1][x * 4 + i] = "#"

        # Replace placeholders with proper box-drawing characters
        final_grid: list[list[str]] = [
            [" " for _ in range(grid_w)] for _ in range(grid_h)
        ]
        for y in range(grid_h):
            for x in range(grid_w):
                char: str = ascii_grid[y][x]
                if char == "-":
                    final_grid[y][x] = "━"
                elif char == "|":
                    final_grid[y][x] = "┃"
                elif char == "#":
                    final_grid[y][x] = "╬"
                elif char == "+":
                    up: bool = (
                        y > 0 and ascii_grid[y - 1][x] == "|"
                    )
                    down: bool = (
                        y < grid_h - 1 and ascii_grid[y + 1][x] == "|"
                    )
                    left: bool = (
                        x > 0 and ascii_grid[y][x - 1] == "-"
                    )
                    right: bool = (
                        x < grid_w - 1 and ascii_grid[y][x + 1] == "-"
                    )

                    state: tuple[bool, bool, bool, bool] = (
                        up, down, left, right
                    )
                    final_grid[y][x] = self.BOX_CHARS.get(state, " ")
                else:
                    final_grid[y][x] = " "

        return final_grid

    # ------------------------------------------------------------------
    # Path iteration
    # ------------------------------------------------------------------

    def _iter_path(
        self, entry: tuple[int, int], path: str
    ) -> Iterator[tuple[int, int, int, int, str]]:
        """Yield (ascii_x, ascii_y, cell_x, cell_y, arrow) per step.

        Args:
            entry: (x, y) entry coordinates in cell space.
            path: String of N/S/E/W moves.

        Yields:
            Tuple of (terminal_col, terminal_row, cell_x, cell_y, char).
        """
        cx, cy = entry
        for move in path:
            char: str = self.DIR_CHARS.get(move, "")
            yield cx * 4 + 2, cy * 2 + 1, cx, cy, char
            dy, dx = DIRECTIONS[move]
            cy += dy
            cx += dx

    # ------------------------------------------------------------------
    # Rendering helpers
    # ------------------------------------------------------------------

    def _render_row(self, row: list[str], wall_color: str) -> str:
        """Apply ANSI colours to a single grid row.

        Args:
            row: List of single characters for one screen row.
            wall_color: Key into COLORS for the wall colour.

        Returns:
            Coloured string ready for printing.
        """
        row_str: str = ""
        color_code: str = self.COLORS[wall_color]
        reset: str = self.COLORS["reset"]

        for char in row:
            if char == "S":
                row_str += f"{self.COLORS['start']}✦{reset}"
            elif char == "E":
                row_str += f"{self.COLORS['end']}✦{reset}"
            elif char == "╬":
                row_str += f"{self.COLORS['pattern_42']}╬{reset}"
            elif char in self.DIR_CHARS.values():
                p_color: str = self.COLORS["path"]
                row_str += f"\033[1m{p_color}{char}{reset}"
            elif char != " ":
                row_str += f"{color_code}{char}{reset}"
            else:
                row_str += char
        return row_str

    def get_rendered_lines(
        self,
        ascii_grid: list[list[str]],
        entry: tuple[int, int],
        exit_pos: tuple[int, int],
        path: str,
        show_path: bool,
        wall_color: str,
    ) -> list[str]:
        """Return coloured grid lines, optionally with the path overlay.

        Args:
            ascii_grid: The box-drawing matrix.
            entry: Entry cell coordinates (x, y).
            exit_pos: Exit cell coordinates (x, y).
            path: Path string of N/S/E/W moves.
            show_path: Whether to overlay the path arrows.
            wall_color: Key into COLORS for the wall colour.

        Returns:
            List of ANSI-coloured strings (one per screen row).
        """
        grid_copy: list[list[str]] = [row[:] for row in ascii_grid]

        cx_s, cy_s = entry
        cx_e, cy_e = exit_pos

        if cy_s * 2 + 1 < len(grid_copy):
            grid_copy[cy_s * 2 + 1][cx_s * 4 + 2] = "S"
        if cy_e * 2 + 1 < len(grid_copy):
            grid_copy[cy_e * 2 + 1][cx_e * 4 + 2] = "E"

        if show_path:
            for tx, ty, _, _, char in self._iter_path(entry, path):
                if (
                    ty < len(grid_copy)
                    and grid_copy[ty][tx] not in ("S", "E")
                ):
                    grid_copy[ty][tx] = char

        return [self._render_row(row, wall_color) for row in grid_copy]

    def draw_screen(self, lines: list[str], menu_text: str) -> None:
        """Draw the screen cleanly using ANSI codes.

        Args:
            lines: Pre-rendered coloured lines.
            menu_text: Menu string appended below the maze.
        """
        print(
            "\033[H" + "\n".join(lines) + "\n" + menu_text + "\033[J",
            end="",
            flush=True,
        )

    # ------------------------------------------------------------------
    # Animation
    # ------------------------------------------------------------------

    def animate_maze(
        self,
        ascii_grid: list[list[str]],
        entry: tuple[int, int],
        exit_pos: tuple[int, int],
        color_name: str,
    ) -> None:
        """Animate the maze generation line by line.

        Args:
            ascii_grid: The box-drawing matrix.
            entry: Entry cell coordinates.
            exit_pos: Exit cell coordinates.
            color_name: Wall colour name.
        """
        lines: list[str] = self.get_rendered_lines(
            ascii_grid, entry, exit_pos, "", False, color_name
        )
        print(self.COLORS["clear_home"], end="", flush=True)
        for line in lines:
            print(line)
            time.sleep(0.04)

    # ------------------------------------------------------------------
    # Terminal size guard
    # ------------------------------------------------------------------

    def check_terminal_size(
        self, grid_w: int, grid_h: int
    ) -> bool:
        """Check whether the terminal is large enough for the maze.

        Args:
            grid_w: ASCII grid width in characters.
            grid_h: ASCII grid height in rows.

        Returns:
            True if the terminal is large enough, False otherwise.
        """
        cols, lines = shutil.get_terminal_size()
        needed_h: int = grid_h + 8
        needed_w: int = grid_w

        if cols < needed_w or lines < needed_h:
            print(self.COLORS["clear_home"], end="", flush=True)
            print("ERROR: Terminal window is too small for this maze!")
            print(
                f"Required size : {needed_w}x{needed_h} "
                f"(Width x Height)"
            )
            print(f"Current size  : {cols}x{lines}\n")
            return False
        return True

    # ------------------------------------------------------------------
    # Re-generation helper
    # ------------------------------------------------------------------

    def _regenerate(self) -> MazeGenerator:
        """Create a new MazeGenerator with the stored parameters.

        Returns:
            A freshly-generated MazeGenerator instance.
        """
        return MazeGenerator(
            width=self.width,
            height=self.height,
            entry=self.entry,
            exit=self.exit_pos,
            output_file=self.output_file,
            perfect=self.perfect,
            seed=None,
            algorithm=self.algorithm,
        )

    # ------------------------------------------------------------------
    # Main interactive loop
    # ------------------------------------------------------------------

    def run_ui(self) -> None:
        """Launch the interactive terminal UI with animations."""
        show_path: bool = False
        color_idx: int = 0

        parsed_data: tuple[
            list[str], tuple[int, int], tuple[int, int], str
        ] = self.parse_maze_file(self.output_file)
        hex_grid, entry, exit_pos, path = parsed_data

        ascii_grid: list[list[str]] = self.build_ascii_grid(hex_grid)

        grid_h: int = len(ascii_grid)
        grid_w: int = len(ascii_grid[0]) if grid_h > 0 else 0

        if not self.check_terminal_size(grid_w, grid_h):
            return

        try:
            self.set_echo(False)
            self.animate_maze(
                ascii_grid, entry, exit_pos,
                self.COLOR_NAMES[color_idx],
            )

            menu_text: str = (
                "\n=== A-Maze-ing ===\n"
                "1. Re-generate a new maze\n"
                "2. Show/Hide the shortest path\n"
                "3. Change wall colours\n"
                "4. Quit\n"
                "Choice? (1-4): "
            )

            while True:
                lines: list[str] = self.get_rendered_lines(
                    ascii_grid,
                    entry,
                    exit_pos,
                    path if show_path else "",
                    show_path,
                    self.COLOR_NAMES[color_idx],
                )
                self.draw_screen(lines, menu_text)

                self._flush_input()
                self.set_echo(True)

                try:
                    choice: str = input().strip()
                except KeyboardInterrupt:
                    print("\nExiting gracefully...")
                    break

                print(
                    self.COLORS["clear_home"], end="", flush=True
                )

                if choice == "1":
                    self.set_echo(False)
                    self._regenerate()

                    parsed_data = self.parse_maze_file(
                        self.output_file
                    )
                    hex_grid, entry, exit_pos, path = parsed_data

                    ascii_grid = self.build_ascii_grid(hex_grid)
                    show_path = False

                    self.animate_maze(
                        ascii_grid, entry, exit_pos,
                        self.COLOR_NAMES[color_idx],
                    )

                elif choice == "2":
                    show_path = not show_path
                    if show_path:
                        self.set_echo(False)
                        lines = self.get_rendered_lines(
                            ascii_grid,
                            entry,
                            exit_pos,
                            "",
                            False,
                            self.COLOR_NAMES[color_idx],
                        )
                        self.draw_screen(lines, menu_text)

                        p_color: str = self.COLORS["path"]
                        reset: str = self.COLORS["reset"]

                        path_iter: Iterator[
                            tuple[int, int, int, int, str]
                        ] = self._iter_path(entry, path)
                        for tx, ty, gx, gy, char in path_iter:
                            if (gx, gy) not in (entry, exit_pos):
                                print(
                                    f"\033[{ty + 1};{tx + 1}H"
                                    f"\033[1m{p_color}{char}{reset}",
                                    end="",
                                    flush=True,
                                )
                                time.sleep(0.09)

                elif choice == "3":
                    color_idx = (
                        (color_idx + 1) % len(self.COLOR_NAMES)
                    )

                elif choice == "4":
                    break
        finally:
            self.set_echo(True)
