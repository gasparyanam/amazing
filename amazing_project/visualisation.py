import matplotlib.pyplot as plt


def draw_maze(filename: str = "maze.txt") -> None:
    # Считываем строки из файла
    with open(filename, "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    height = len(lines)
    width = len(lines[0])

    fig, ax = plt.subplots(figsize=(width / 2, height / 2))

    for r_idx, row in enumerate(lines):
        for c_idx, char in enumerate(row):
            mask = int(char, 16)

            has_left = bool(mask & 8)
            has_bottom = bool(mask & 4)
            has_right = bool(mask & 2)
            has_top = bool(mask & 1)

            x = c_idx
            y = height - 1 - r_idx

            # Рисуем стены ячейки
            if has_top:
                ax.plot([x, x + 1], [y + 1, y + 1], color="black", linewidth=2)
            if has_bottom:
                ax.plot([x, x + 1], [y, y], color="black", linewidth=2)
            if has_left:
                ax.plot([x, x], [y, y + 1], color="black", linewidth=2)
            if has_right:
                ax.plot([x + 1, x + 1], [y, y + 1], color="black", linewidth=2)

    # Настройка отображения
    ax.set_aspect("equal")
    ax.axis("off")  # Скрываем оси с координатами
    plt.title("Generated Maze")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    draw_maze()
