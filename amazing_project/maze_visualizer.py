import sys
#  import time


class TerminalViewer:
    """
    Интерактивный терминальный визуализатор для MazeGenerator.

    Принимает сгенерированный лабиринт и предоставляет методы для
    анимированной отрисовки, смены цветовых тем и переключения пути решения.
    """
    def __init__(self, maze_gen, path_string: str = "") -> None:
        self.maze_gen = maze_gen
        self.width = maze_gen.width
        self.height = maze_gen.height

        # Преобразуем строку пути (например, "EESSW") в набор координат
        self.path_coords = self._decode_path(path_string)

        # Цветовые темы: (СТЕНА, ПУТЬ, ВХОД, ВЫХОД, ФОН_42, СТЕНА_42)
        self.colors = [
            ("\033[0m██\033[0m", "\033[44m  \033[0m", "\033[42m  \033[0m",
             "\033[41m  \033[0m", "\033[100m  \033[0m", "\033[93m██\033[0m"),
            ("\033[32m██\033[0m", "\033[43m  \033[0m", "\033[45m  \033[0m",
             "\033[41m  \033[0m", "\033[47m  \033[0m", "\033[35m██\033[0m"),
            ("\033[36m██\033[0m", "\033[45m  \033[0m", "\033[42m  \033[0m",
             "\033[41m  \033[0m", "\033[100m  \033[0m", "\033[31m██\033[0m")
        ]
        self.color_index = 0
        self.show_path = True
        self._frame_line_count = 0

    def _decode_path(self, path_str: str) -> set[tuple[int, int]]:
        """Конвертирует строку направлений
        N/S/E/W обратно в координаты ячеек."""
        coords = set()
        if not path_str:
            return coords

        current_i, current_j = self.maze_gen.entry[1], self.maze_gen.entry[0]
        coords.add((current_i, current_j))

        moves = {'N': (-1, 0), 'S': (1, 0), 'E': (0, 1), 'W': (0, -1)}
        for move in path_str:
            di, dj = moves[move]
            current_i += di
            current_j += dj
            coords.add((current_i, current_j))

        return coords

    def toggle_path(self) -> None:
        """Переключает видимость пути решения."""
        self.show_path = not self.show_path
        self._refresh_terminal(self.build_terminal_map())

    def rotate_colors(self) -> None:
        """Циклически переключает цветовые темы стен лабиринта."""
        self.color_index = (self.color_index + 1) % len(self.colors)
        self._refresh_terminal(self.build_terminal_map())

    def _refresh_terminal(self, content: str,
                          clear_screen: bool = False) -> None:
        """Обновляет экран терминала, перезаписывая только нужные строки."""
        if clear_screen:
            sys.stdout.write("\033[2J\033[H")

        lines = content.split("\n")
        for row, line in enumerate(lines, start=1):
            sys.stdout.write(f"\033[{row};1H\033[2K{line}")

        # Очистка оставшихся строк от предыдущего кадра, если новый меньше
        for row in range(len(lines) + 1, self._frame_line_count + 1):
            sys.stdout.write(f"\033[{row};1H\033[2K")

        self._frame_line_count = len(lines)
        sys.stdout.write("\n")
        sys.stdout.flush()

    def build_terminal_map(self) -> str:
        """
        Создает ASCII-карту лабиринта (масштаб 3x3 символа на одну ячейку),
        учитывая логику границ из MazeGenerator.
        """
        term_height = self.height * 3
        term_width = self.width * 3

        # Инициализируем карту глухими стенами
        term_map = [["#" for _ in range(term_width)]
                    for _ in range(term_height)]

        (WALL, PATH, ENTRY, EXIT,
         PATTERN_BG, PATTERN_WALL) = self.colors[self.color_index]
        EMPTY = "  "

        for i in range(self.height):
            for j in range(self.width):
                cell = self.maze_gen.cells[i][j]

                # Центр ячейки 3x3 на терминальной карте
                cx, cy = j * 3 + 1, i * 3 + 1

                # Отрисовка паттерна "42" (заливка стен вокруг центра)
                if cell.ft:
                    for dy in [-1, 0, 1]:
                        for dx in [-1, 0, 1]:
                            term_map[cy+dy][cx+dx] = "+"

                # Определение цвета центральной точки
                is_in_path = self.show_path and (i, j) in self.path_coords

                if (j, i) == self.maze_gen.entry:
                    # В вашем коде entry это (x, y) = (j, i)
                    center_char = ENTRY
                elif (j, i) == self.maze_gen.exit:
                    center_char = EXIT
                elif cell.ft:
                    center_char = PATTERN_BG
                elif is_in_path:
                    center_char = PATH
                else:
                    center_char = EMPTY

                term_map[cy][cx] = center_char

                # Прорубаем стены (у вас: 0 - Запад,
                # 1 - Юг, 2 - Восток, 3 - Север)
                # Западная стена
                if cell.bords[0] == '0':
                    if (is_in_path and (i, j-1) in self.path_coords):
                        term_map[cy][cx-1] = PATH
                    else:
                        term_map[cy][cx-1] = EMPTY
                # Южная стена
                if cell.bords[1] == '0':
                    if (is_in_path and (i+1, j) in self.path_coords):
                        term_map[cy+1][cx] = PATH
                    else:
                        term_map[cy+1][cx] = EMPTY
                # Восточная стена
                if cell.bords[2] == '0':
                    if (is_in_path and (i, j+1) in self.path_coords):
                        term_map[cy][cx+1] = PATH
                    else:
                        term_map[cy][cx+1] = EMPTY
                # Северная стена
                if cell.bords[3] == '0':
                    if (is_in_path and (i-1, j) in self.path_coords):
                        term_map[cy-1][cx] = PATH
                    else:
                        term_map[cy-1][cx] = EMPTY

        # Конвертация символов '#' и '+' в фактические ANSI-цвета
        final_output = []
        for row in term_map:
            line_chars = []
            for char in row:
                if char == "#":
                    line_chars.append(WALL)
                elif char == "+":
                    line_chars.append(PATTERN_WALL)
                else:
                    line_chars.append(char)
            final_output.append("".join(line_chars))

        return "\n".join(final_output)

    def draw(self) -> None:
        """Отрисовывает финальный результат лабиринта."""
        self._refresh_terminal(self.build_terminal_map(), clear_screen=False)
