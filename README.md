*This project has been created as part of the 42 curriculum by agaspary, naremkrt.*

# A-Maze-ing

## Description
A-Maze-ing is a customizable maze generator and visualizer implemented in Python. It parses configuration files, generates potentially perfect or braided mazes using different algorithms (DFS, Prim), and displays them interactively in the terminal using ASCII rendering. This project provides a reusable `mazegen` package for future projects.

## Instructions
### Prerequisites
- Python 3.10+
- Poetry (for dependency management)

### Installation
Run the following command to install the project dependencies:
```bash
make install
```

### Usage
Run the maze generator with a configuration file:
```bash
make run
```
Or directly:
```bash
poetry run python a_maze_ing.py config/config.txt
```

### Building the Package
To build the reusable `mazegen` package:
```bash
make build
```

## Configuration File Format
The configuration file requires key-value pairs (e.g., `WIDTH=21`). Lines starting with `#` are comments.
- `WIDTH`: Maze width in cells.
- `HEIGHT`: Maze height in cells.
- `ENTRY`: Entry coordinates `x,y`.
- `EXIT`: Exit coordinates `x,y`.
- `OUTPUT_FILE`: Hexadecimal output file (e.g., `maze.txt`).
- `PERFECT`: Boolean indicating if the maze should be perfect (single path).
- `SEED`: Optional random seed for reproducibility.
- `ALGORITHM`: Optional algorithm to use (`dfs` or `prim`).

## Algorithms
- **DFS (Depth-First Search)**: Default algorithm. Creates long, winding corridors with fewer dead ends. It uses a recursive backtracker approach.
- **Prim's Algorithm**: Creates mazes with many short, branching dead ends. It grows a single spanning tree outward.

We chose these algorithms to provide contrasting maze textures. DFS is great for challenging, twisty puzzles, while Prim's creates a more uniform, branching structure.

## Reusable Code (`mazegen`)
The maze generation logic is isolated in the `mazegen` package, which can be reused in other projects. It can be built into a `.whl` or `.tar.gz` distribution via `make build`. 
To use the generator:
```python
from mazegen import MazeGenerator

generator = MazeGenerator(
    width=21,
    height=21,
    entry=(1, 1),
    exit=(20, 20),
    output_file="maze.txt",
    perfect=True,
    algorithm="dfs"
)
```

## Team and Project Management
- **agaspary**: Core maze generation logic, algorithmic implementation, and package structure.
- **naremkrt**: Visualizer, interactive terminal UI, configuration parsing, and error handling.
- **Project Management**: We iteratively developed the generator and visualizer in parallel, syncing on the output file format contract. We used regular syncs and code reviews to ensure everything integrated smoothly.
- **Tools**: Poetry for package management, flake8 and mypy for linting, and Python's built-in `termios` for terminal rendering.

## Resources
- [Maze generation algorithms](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- AI Usage: AI was used to assist in writing PEP 257-compliant docstrings for the `.py` files and drafting this README, without modifying core logic.
