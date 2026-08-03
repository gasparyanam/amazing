import sys
from mazegen import MazeGenerator
from config.config_parser import parse
from maze_visualizer import TerminalViewer
import os
import time


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt")
        sys.exit(1)
    try:
        config = parse(sys.argv[1])
    except Exception as e:
        print(f"[CONFIG ERROR] {e}")
        print("The program closes outside of time.")
        sys.exit(1)

    if config is None:
        print("[CONFIG ERROR] Config is None")
        sys.exit(1)

    maze = MazeGenerator(
        width=config.width,
        height=config.height,
        entry=config.entry,
        exit=config.exit,
        perfect=config.perfect,
        seed=config.seed,
        algorithm=config.algorithm,
        output_file=config.output_file
    )

    def create_new_maze():
        try:
            config = parse(sys.argv[1])
        except Exception as e:
            print(f"[CONFIG ERROR] {e}")
            print("The program closes outside of time.")
            sys.exit(1)

        if config is None:
            print("[CONFIG ERROR] Config is None")
            sys.exit(1)

        maze = MazeGenerator(
                width=config.width,
                height=config.height,
                entry=config.entry,
                exit=config.exit,
                perfect=config.perfect,
                seed=config.seed,
                algorithm=config.algorithm,
                output_file=config.output_file
            )

        path_str = maze.maze_solver()  # Ваш BFS
        return maze, path_str

    path_str = maze.maze_solver()
    viewer = TerminalViewer(maze_gen=maze, path_string=path_str)

    os.system("clear")
    viewer.draw()

    while True:
        # sys.stdin.seek(0)
        # Отрисовываем лабиринт в терминале
        viewer.draw()

        # Выводим текстовое меню
        print("\n=== A-Maze-ing ===")
        print("1. Re-generate a new maze")
        print("2. Show / Hide the shortest path")
        print("3. Rotate the wall colours")
        print("4. Quit")
        choice = input("Choice? (1-4): ").strip()

        if choice == "1":
            os.system("clear")
            maze, path_str = create_new_maze()
            viewer.maze_gen = maze
            viewer.path_coords = viewer._decode_path(path_str)

        elif choice == "2":
            os.system("clear")
            viewer.toggle_path()

        elif choice == "3":
            os.system("clear")
            viewer.rotate_colors()

        elif choice == "4":
            print("Goodbye!")
            break

        else:
            print("\033[31mEnter correct command\033[0m")
            time.sleep(0.5)
            sys.stdout.write("\033[2J")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
