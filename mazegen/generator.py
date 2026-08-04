"""
Module containing the core maze generation logic.

This module implements the MazeGenerator class which can generate
perfect or braided mazes using DFS or Prim's algorithm.
"""

from typing import Any, Optional

from enum import Enum
from random import randint, choice
from random import seed as seedok
from pydantic import BaseModel, Field, model_validator
from collections import deque
import sys


class Algorithm(str, Enum):
    """Enumeration of supported maze generation algorithms."""
    dfs = "DFS"
    prim = "PRIM"


class MazeConfig(BaseModel):
    """Pydantic model for maze configuration and validation."""
    width_p: int = Field(ge=2)
    height_p: int = Field(ge=2)
    entry_p: tuple[int, int]
    exit_p: tuple[int, int]
    output_file_p: str
    perfect_p: bool = Field(default=False)
    seed_p: Optional[str] = Field(default=None)
    algorithm_p: str = Field(default="dfs")

    @model_validator(mode='after')
    def check_bounds(self) -> 'MazeConfig':
        """Ensure entry and exit coordinates are within bounds.

        Returns:
            MazeConfig: The validated configuration object.
        
        Raises:
            ValueError: If entry or exit coordinates are outside maze bounds.
        """
        if not (0 <= self.entry_p[0] < self.width_p and
                0 <= self.entry_p[1] < self.height_p):
            raise ValueError("Entry is outside maze bounds")
        if not (0 <= self.exit_p[0] < self.width_p and
                0 <= self.exit_p[1] < self.height_p):
            raise ValueError("Exit is outside maze bounds")
        return self


class Cell:
    """Represents a single cell within the maze."""
    def __init__(self, i: int, j: int) -> None:
        """Initialize a new maze cell.

        Args:
            i (int): The row index of the cell.
            j (int): The column index of the cell.
        """
        self.bords: list[str] = ['1', '1', '1', '1']
        self.i = i
        self.j = j
        self.entry = False
        self.exit = False
        self.ft = False
        self.is_visited = False


class MazeGenerator():
    """Main class for maze generation using configurable algorithms."""
    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        output_file: str = "maze.txt",
        perfect: bool = True,
        seed: Optional[str] = None,
        algorithm: str = Algorithm.dfs 
    ) -> None:
        """Initialize the maze generator.

        Args:
            width (int): Width of the maze.
            height (int): Height of the maze.
            entry (tuple[int, int]): Coordinates of the entry.
            exit (tuple[int, int]): Coordinates of the exit.
            output_file (str): Output file name for the maze.
            perfect (bool): Whether the maze is perfect (single path).
            seed (Optional[str]): Random seed for reproducibility.
            algorithm (str): Algorithm to use ("dfs" or "prim").
        """

        self.pattern: list[list[int]] = [
                [1, 0, 0, 0, 1, 1, 1],
                [1, 0, 0, 0, 0, 0, 1],
                [1, 1, 1, 0, 1, 1, 1],
                [0, 0, 1, 0, 1, 0, 0],
                [0, 0, 1, 0, 1, 1, 1]
        ]

        self.seed = seed
        if self.seed == "None":
            self.seed = None
        if seed:
            seedok(seed)

        config = MazeConfig(width_p=width,
                            height_p=height,
                            entry_p=entry,
                            exit_p=exit,
                            output_file_p=output_file,
                            perfect_p=perfect,
                            seed_p=seed,
                            algorithm_p=algorithm
                            )

        self.width = config.width_p
        self.height = config.height_p
        self.entry = config.entry_p
        self.exit = config.exit_p
        self.output_file = output_file
        self.perfect = perfect
        self.algorithm = config.algorithm_p
        self.cells = [[Cell(i, j) for j in range(self.width)]
                      for i in range(self.height)]
        self.cells[self.entry[1]][self.entry[0]].entry = True
        self.cells[self.exit[1]][self.exit[0]].exit = True
        self.center_coordinats: tuple[int, int]

        if self.width % 2 == 0:
            self.center_coordinats = (self.height // 2,
                                      self.width // 2 - 1)
        else:
            self.center_coordinats = (self.height // 2,
                                      self.width // 2)

        if self.height >= 6 and self.width >= 8:
            self.pattern_coordinats = self.add_pattern()
            is_on_patter: bool = False
            if ((self.entry[1], self.entry[0]) in self.pattern_coordinats):
                print("Entry is on pattern 42!", file=sys.stderr)
                is_on_patter = True
            if ((self.exit[1], self.exit[0]) in self.pattern_coordinats):
                print("Exit is on pattern 42!", file=sys.stderr)
                is_on_patter = True
            if is_on_patter:
                sys.exit(1)

        else:
            print("Pattern 42 didn't fit into the maze.")

        if self.algorithm == "prim":
            self.prim()
        else:
            self.dfs()

        if not self.perfect:
            self.advanced_break()
        self.get_maze()

        self.solution: dict[tuple[Any], tuple[Any]] | None = dict()

    def _get_neighbours(self, coordinats: tuple[int, int]) -> list[Cell]:
        """Get unvisited neighbors for a given cell coordinate.

        Args:
            coordinats (tuple[int, int]): The (i, j) coordinates of the cell.

        Returns:
            list[Cell]: A list of valid unvisited neighboring cells.
        """
        i, j = coordinats
        neighbours = []
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]

        for dir_i, dir_j in directions:
            if 0 <= dir_i + i < self.height and 0 <= dir_j + j < self.width:
                cell = self.cells[dir_i + i][dir_j + j]
                if not (cell.ft or cell.is_visited):
                    neighbours.append(cell)
        return neighbours

    def _break_wall(self, current_dir: Cell, neighbour: Cell) -> None:
        """Break the wall between two adjacent cells.

        Args:
            current_dir (Cell): The current cell.
            neighbour (Cell): The neighboring cell.
        """
        if current_dir.i > neighbour.i:
            current_dir.bords[3] = '0'
            neighbour.bords[1] = '0'
        elif current_dir.i < neighbour.i:
            current_dir.bords[1] = '0'
            neighbour.bords[3] = '0'
        elif current_dir.j > neighbour.j:
            current_dir.bords[0] = '0'
            neighbour.bords[2] = '0'
        elif current_dir.j < neighbour.j:
            current_dir.bords[2] = '0'
            neighbour.bords[0] = '0'

    def _is_inside(self, i: int, j: int) -> bool:
        """Check if given coordinates are within the maze bounds.

        Args:
            i (int): Row index.
            j (int): Column index.

        Returns:
            bool: True if inside bounds, False otherwise.
        """
        return 0 <= i < self.height and 0 <= j < self.width

    def prim(self) -> None:
        """Generate the maze using Prim\'s algorithm."""
        start: Cell = self.cells[self.entry[1]][self.entry[0]]
        start.is_visited = True
        neighbours: list[Cell] = self._get_neighbours((start.i, start.j))

        while neighbours:
            cell: Cell = choice(neighbours)
            neighbours.remove(cell)
            visited_neighbours: list[Cell] = []
            directions: list[tuple[int, int]] = [
                (-1, 0), (0, -1), (1, 0), (0, 1)
            ]
            for dir_i, dir_j in directions:
                neighbours_i: int = cell.i + dir_i
                neighbours_j: int = cell.j + dir_j
                if self._is_inside(neighbours_i, neighbours_j):
                    neighbour: Cell = self.cells[neighbours_i][neighbours_j]
                    if neighbour.is_visited and not neighbour.ft:
                        visited_neighbours.append(neighbour)

            if visited_neighbours:
                chosen: Cell = choice(visited_neighbours)
                self._break_wall(chosen, cell)
                cell.is_visited = True
                for new in self._get_neighbours((cell.i, cell.j)):
                    if new not in neighbours:
                        neighbours.append(new)

    def dfs(self) -> None:
        """Generate the maze using Depth-First Search algorithm."""
        x = self.entry[1]
        y = self.entry[0]
        start = self.cells[x][y]
        start.is_visited = True
        stack: list[Cell] = [start]

        while stack:
            cell = stack[-1]
            neighbours = self._get_neighbours((cell.i, cell.j))

            if neighbours:
                step = neighbours[randint(0, len(neighbours) - 1)]
                self._break_wall(cell, step)
                step.is_visited = True
                stack.append(step)
            else:
                stack.pop()

    def add_pattern(self) -> set[tuple[int, int]]:
        """Embed the visual \'42\' pattern in the center of the maze.

        Returns:
            set[tuple[int, int]]: A set of coordinates occupied by the pattern.
        """
        patt: set[tuple[int, int]] = set()
        start: tuple[int, int] = (self.center_coordinats[0] - 3,
                                  self.center_coordinats[1] - 3)
        for i in range(5):
            for j in range(7):
                if self.pattern[i][j] == 1:
                    self.cells[i + start[0]][j + start[1]].ft = True
                    self.cells[i + start[0]][j + start[1]].is_visited = True
                    patt.add((self.cells[i + start[0]][j + start[1]].i,
                              self.cells[i + start[0]][j + start[1]].j))
        return patt

    def get_maze(self) -> None:
        """Write the generated maze structure and solution to the output file."""
        with open(self.output_file, "w", encoding="utf-8") as mz:
            for i in range(self.height):
                for j in range(self.width):
                    bit_mask = int("".join(self.cells[i][j].bords), 2)
                    hex_val = f"{bit_mask:x}"
                    mz.write(hex_val)
                mz.write("\n")
            mz.write("\n")
            mz.write(f"{self.entry[0]},{self.entry[1]}\n")
            mz.write(f"{self.exit[0]},{self.exit[1]}\n")
            mz.write(f"{self.maze_solver()}\n")

    def _open_wall_count(self, cell: Cell) -> int:
        """Count the number of open walls in a cell.

        Args:
            cell (Cell): The cell to evaluate.

        Returns:
            int: Number of open walls (0-4).
        """
        return cell.bords.count('0')

    def _wall_index_to(self, cell: Cell, neighbour: Cell) -> int:
        """Determine the wall index from one cell to its neighbor.

        Args:
            cell (Cell): The source cell.
            neighbour (Cell): The target neighbor cell.

        Returns:
            int: The index of the wall (0: West, 1: South, 2: East, 3: North).
        """
        if cell.i > neighbour.i:
            return 3  # North
        if cell.i < neighbour.i:
            return 1  # South
        if cell.j > neighbour.j:
            return 0  # West
        return 2  # East

    def _get_closed_neighbours(self, cell: Cell) -> list[Cell]:
        """Get all adjacent cells that are separated by a closed wall.

        Args:
            cell (Cell): The source cell.

        Returns:
            list[Cell]: A list of adjacent cells with a wall in between.
        """
        neighbours: list[Cell] = []
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        for dir_i, dir_j in directions:
            ni, nj = cell.i + dir_i, cell.j + dir_j
            if 0 <= ni < self.height and 0 <= nj < self.width:
                neighbour = self.cells[ni][nj]
                if neighbour.ft:
                    continue
                if cell.bords[self._wall_index_to(cell, neighbour)] == '1':
                    neighbours.append(neighbour)
        return neighbours

    def _window_fully_open(self, wi: int, wj: int) -> bool:
        """Check if a 2x3 or 3x2 window is fully open (forming a wide corridor).

        Args:
            wi (int): Row index of the window.
            wj (int): Column index of the window.

        Returns:
            bool: True if fully open, False otherwise.
        """
        for i in range(wi, wi + 2):
            for j in range(wj, wj + 3):
                if self.cells[i][j].bords[1] != '0':  # South
                    return False
        for i in range(wi, wi + 3):
            for j in range(wj, wj + 2):
                if self.cells[i][j].bords[2] != '0':  # East
                    return False
        return True

    def _creates_open_window(self) -> bool:
        """Check if the maze contains any 3x3 open spaces.

        Returns:
            bool: True if an open window is detected, False otherwise.
        """
        for wi in range(self.height - 2):
            for wj in range(self.width - 2):
                if self._window_fully_open(wi, wj):
                    return True
        return False

    def _try_break(self, cell: Cell, neighbour: Cell) -> bool:
        """Try breaking a wall between two cells without creating large open spaces.

        Args:
            cell (Cell): The first cell.
            neighbour (Cell): The second cell.

        Returns:
            bool: True if successful, False if the break was reverted.
        """
        cell_before = cell.bords.copy()
        neighbour_before = neighbour.bords.copy()
        self._break_wall(cell, neighbour)
        if self._creates_open_window():
            cell.bords = cell_before
            neighbour.bords = neighbour_before
            return False
        return True

    def _connect_to_random_neighbour(self, cell: Cell) -> bool:
        """Attempt to connect a cell to a random adjacent closed neighbor.

        Args:
            cell (Cell): The cell to connect.

        Returns:
            bool: True if successfully connected, False otherwise.
        """
        candidates = self._get_closed_neighbours(cell)
        while candidates:
            neighbour = candidates.pop(randint(0, len(candidates) - 1))
            if self._try_break(cell, neighbour):
                return True
        return False

    def advanced_break(self) -> None:
        """Create braided paths by breaking walls to remove dead ends."""
        routes_added = 0
        dead_end_budget = 0

        for row in self.cells:
            for cell in row:
                if cell.ft or self._open_wall_count(cell) != 1:
                    continue
                if dead_end_budget > 0 and randint(0, 3) == 0:
                    dead_end_budget -= 1
                    continue
                if self._connect_to_random_neighbour(cell):
                    routes_added += 1

        special_cells = [
            self.cells[0][0],
            self.cells[0][self.width - 1],
            self.cells[self.height - 1][0],
            self.cells[self.height - 1][self.width - 1],
            self.cells[self.height // 2][self.width // 2],
        ]
        for cell in special_cells:
            if self._open_wall_count(cell) == 1:
                if self._connect_to_random_neighbour(cell):
                    routes_added += 1

        attempts = 0
        max_attempts = self.width * self.height * 4
        while routes_added < 2 and attempts < max_attempts:
            attempts += 1
            r1 = randint(0, self.height - 1)
            r2 = randint(0, self.width - 1)
            cell = self.cells[r1][r2]
            if cell.ft:
                continue
            if self._connect_to_random_neighbour(cell):
                routes_added += 1

    def maze_solver(self) -> str:
        """Solve the maze using Breadth-First Search.

        Returns:
            str: The shortest path string composed of N, S, E, W.
        """
        start_i, start_j = self.entry[1], self.entry[0]
        exit_i, exit_j = self.exit[1], self.exit[0]

        start_cell = self.cells[start_i][start_j]
        queue = deque([(start_cell, "")])
        visited = set()
        visited.add((start_i, start_j))
        directions = [
            (-1, 0, 'N'),
            (1, 0, 'S'),
            (0, 1, 'E'),
            (0, -1, 'W')
        ]

        while queue:
            current, path = queue.popleft()
            if current.i == exit_i and current.j == exit_j:
                return path
            for dir_i, dir_j, dir_char in directions:
                ni, nj = current.i + dir_i, current.j + dir_j
                if 0 <= ni < self.height and 0 <= nj < self.width:
                    neighbour = self.cells[ni][nj]
                    if (ni, nj) not in visited:
                        wall_idx = self._wall_index_to(current, neighbour)
                        if current.bords[wall_idx] == '0':
                            visited.add((ni, nj))
                            queue.append((neighbour, path + dir_char))

        return ""
