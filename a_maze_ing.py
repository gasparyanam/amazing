"""
A-Maze-ing — Main entry point.

Usage:
    python3 a_maze_ing.py config.txt

Reads the configuration file, generates a maze, saves it to the
output file, and launches the interactive ASCII visualizer.
"""

import sys

from config.config_parser import parse
from mazegen import MazeGenerator
from maze_visualizer import MazeVisualizer


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py <config_file>")
        sys.exit(1)

    config_path: str = sys.argv[1]

    config = parse(config_path)
    if config is None:
        sys.exit(1)

    try:
        generator: MazeGenerator = MazeGenerator(
            width=config.width,
            height=config.height,
            entry=config.entry,
            exit=config.exit,
            output_file=config.output_file,
            perfect=config.perfect,
            seed=config.seed,
            algorithm=config.algorithm,
        )
    except Exception as e:
        print(f"Error during maze generation: {e}")
        sys.exit(1)

    visualizer: MazeVisualizer = MazeVisualizer(
        output_file=config.output_file,
        width=config.width,
        height=config.height,
        entry=config.entry,
        exit_pos=config.exit,
        perfect=config.perfect,
        seed=config.seed,
        algorithm=config.algorithm,
    )

    visualizer.run_ui()


if __name__ == "__main__":
    main()
