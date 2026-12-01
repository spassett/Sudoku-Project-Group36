import sys
import pygame
from sudoku_generator import generate_sudoku


class Cell:
    CELL_SIZE = 60

    def __init__(self, value, row, col, screen):
        self.value = value
        self.sketched_value = 0
        self.row = row
        self.col = col
        self.screen = screen
        self.selected = False
        self.editable = value == 0

    def set_cell_value(self, value):
        self.value = value

    def set_sketched_value(self, value):
        self.sketched_value = value

    def draw(self):
        x = self.col * self.CELL_SIZE
        y = self.row * self.CELL_SIZE

        if self.value != 0:
            font = pygame.font.SysFont("arial", 34)
            color = (0, 0, 0) if not self.editable else (25, 90, 180)
            text_surf = font.render(str(self.value), True, color)
            text_rect = text_surf.get_rect(
                center=(x + self.CELL_SIZE // 2, y + self.CELL_SIZE // 2)
            )
            self.screen.blit(text_surf, text_rect)
        elif self.sketched_value != 0:
            sketch_font = pygame.font.SysFont("arial", 20)
            sketch_surf = sketch_font.render(
                str(self.sketched_value), True, (120, 120, 120)
            )
            self.screen.blit(sketch_surf, (x + 6, y + 4))

        if self.selected:
            pygame.draw.rect(
                self.screen,
                (220, 30, 30),
                (x, y, self.CELL_SIZE, self.CELL_SIZE),
                3,
            )


class Board:
    def __init__(self, width, height, screen, difficulty):
        self.width = width
        self.height = height
        self.screen = screen
        self.difficulty = difficulty

        removed_map = {"easy": 30, "medium": 40, "hard": 50}
        removed_cells = removed_map.get(difficulty, 30)

        self.board = generate_sudoku(9, removed_cells)
        self.original_board = [row[:] for row in self.board]
        self.cells = [
            [Cell(self.board[r][c], r, c, screen) for c in range(9)]
            for r in range(9)
        ]
        self.selected_cell = None

    def draw(self):
        cell_size = self.width // 9
        for r in range(9):
            for c in range(9):
                self.cells[r][c].draw()

        for i in range(10):
            thickness = 4 if i % 3 == 0 else 1
            pygame.draw.line(
                self.screen,
                (0, 0, 0),
                (0, i * cell_size),
                (self.width, i * cell_size),
                thickness,
            )
            pygame.draw.line(
                self.screen,
                (0, 0, 0),
                (i * cell_size, 0),
                (i * cell_size, self.height),
                thickness,
            )

    def select(self, row, col):
        if self.selected_cell is not None:
            self.selected_cell.selected = False
        self.selected_cell = self.cells[row][col]
        self.selected_cell.selected = True

    def click(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            cell_size = self.width // 9
            return (y // cell_size, x // cell_size)
        return None

    def clear(self):
        if self.selected_cell and self.selected_cell.editable:
            self.selected_cell.set_cell_value(0)
            self.selected_cell.set_sketched_value(0)
            self.update_board()

    def sketch(self, value):
        if self.selected_cell and self.selected_cell.editable:
            self.selected_cell.set_sketched_value(value)

    def place_number(self, value):
        if self.selected_cell and self.selected_cell.editable:
            self.selected_cell.set_cell_value(value)
            self.selected_cell.set_sketched_value(0)
            self.update_board()

    def reset_to_original(self):
        for r in range(9):
            for c in range(9):
                self.cells[r][c].set_cell_value(self.original_board[r][c])
                self.cells[r][c].set_sketched_value(0)
        self.update_board()

    def is_full(self):
        for r in range(9):
            for c in range(9):
                if self.cells[r][c].value == 0:
                    return False
        return True

    def update_board(self):
        for r in range(9):
            for c in range(9):
                self.board[r][c] = self.cells[r][c].value

    def find_empty(self):
        for r in range(9):
            for c in range(9):
                if self.cells[r][c].value == 0:
                    return (r, c)
        return None

    def check_board(self):
        self.update_board()
        target = set(range(1, 10))
        for i in range(9):
            if set(self.board[i]) != target:
                return False
            if {self.board[r][i] for r in range(9)} != target:
                return False
        for r in (0, 3, 6):
            for c in (0, 3, 6):
                box = {
                    self.board[r + dr][c + dc]
                    for dr in range(3)
                    for dc in range(3)
                }
                if box != target:
                    return False
        return True


def draw_button(screen, text, rect, bg_color=(230, 115, 30), text_color=(255, 255, 255)):
    pygame.draw.rect(screen, bg_color, rect, border_radius=6)
    pygame.draw.rect(screen, (40, 40, 40), rect, 2, border_radius=6)
    font = pygame.font.SysFont("arial", 22, bold=True)
    surf = font.render(text, True, text_color)
    screen.blit(surf, surf.get_rect(center=rect.center))


def main():
    pygame.init()
    BOARD_SIZE = 540
    WINDOW_HEIGHT = 620
    screen = pygame.display.set_mode((BOARD_SIZE, WINDOW_HEIGHT))
    pygame.display.set_caption("Sudoku")
    clock = pygame.time.Clock()

    state = "START"
    board = None

    easy_btn = pygame.Rect(70, 360, 115, 50)
    med_btn = pygame.Rect(212, 360, 115, 50)
    hard_btn = pygame.Rect(355, 360, 115, 50)

    reset_btn = pygame.Rect(60, 558, 120, 44)
    restart_btn = pygame.Rect(210, 558, 120, 44)
    exit_btn = pygame.Rect(360, 558, 120, 44)

    end_restart_btn = pygame.Rect(140, 360, 120, 50)
    end_exit_btn = pygame.Rect(280, 360, 120, 50)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if state == "START":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if easy_btn.collidepoint(event.pos):
                        board = Board(BOARD_SIZE, BOARD_SIZE, screen, "easy")
                        state = "PLAYING"
                    elif med_btn.collidepoint(event.pos):
                        board = Board(BOARD_SIZE, BOARD_SIZE, screen, "medium")
                        state = "PLAYING"
                    elif hard_btn.collidepoint(event.pos):
                        board = Board(BOARD_SIZE, BOARD_SIZE, screen, "hard")
                        state = "PLAYING"

            elif state == "PLAYING":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    clicked = board.click(*event.pos)
                    if clicked:
                        board.select(*clicked)
                    elif reset_btn.collidepoint(event.pos):
                        board.reset_to_original()
                    elif restart_btn.collidepoint(event.pos):
                        state = "START"
                    elif exit_btn.collidepoint(event.pos):
                        pygame.quit()
                        sys.exit()

                elif event.type == pygame.KEYDOWN and board.selected_cell:
                    r, c = board.selected_cell.row, board.selected_cell.col
                    if event.key == pygame.K_UP:
                        board.select(max(0, r - 1), c)
                    elif event.key == pygame.K_DOWN:
                        board.select(min(8, r + 1), c)
                    elif event.key == pygame.K_LEFT:
                        board.select(r, max(0, c - 1))
                    elif event.key == pygame.K_RIGHT:
                        board.select(r, min(8, c + 1))
                    elif pygame.K_1 <= event.key <= pygame.K_9:
                        board.sketch(event.key - pygame.K_0)
                    elif pygame.K_KP1 <= event.key <= pygame.K_KP9:
                        board.sketch(event.key - pygame.K_KP0)
                    elif event.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
                        board.clear()
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        if board.selected_cell.sketched_value != 0:
                            board.place_number(board.selected_cell.sketched_value)
                            if board.is_full():
                                state = "WIN" if board.check_board() else "GAME_OVER"

            elif state in ("WIN", "GAME_OVER"):
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if end_restart_btn.collidepoint(event.pos):
                        state = "START"
                    elif end_exit_btn.collidepoint(event.pos):
                        pygame.quit()
                        sys.exit()

        screen.fill((245, 247, 250))

        if state == "START":
            title_font = pygame.font.SysFont("arial", 48, bold=True)
            sub_font = pygame.font.SysFont("arial", 26)
            title = title_font.render("Welcome to Sudoku", True, (25, 35, 50))
            prompt = sub_font.render("Select Game Mode:", True, (60, 70, 85))
            screen.blit(title, title.get_rect(center=(BOARD_SIZE // 2, 180)))
            screen.blit(prompt, prompt.get_rect(center=(BOARD_SIZE // 2, 290)))

            draw_button(screen, "EASY", easy_btn)
            draw_button(screen, "MEDIUM", med_btn)
            draw_button(screen, "HARD", hard_btn)

        elif state == "PLAYING":
            board.draw()
            draw_button(screen, "RESET", reset_btn)
            draw_button(screen, "RESTART", restart_btn)
            draw_button(screen, "EXIT", exit_btn)

        elif state in ("WIN", "GAME_OVER"):
            msg = "Game Won!" if state == "WIN" else "Game Over :("
            end_font = pygame.font.SysFont("arial", 48, bold=True)
            surf = end_font.render(msg, True, (25, 35, 50))
            screen.blit(surf, surf.get_rect(center=(BOARD_SIZE // 2, 230)))

            if state == "WIN":
                end_exit_btn = pygame.Rect(210, 360, 120, 50)
                draw_button(screen, "EXIT", end_exit_btn)
            else:
                end_exit_btn = pygame.Rect(280, 360, 120, 50)
                draw_button(screen, "RESTART", end_restart_btn)
                draw_button(screen, "EXIT", end_exit_btn)

        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
