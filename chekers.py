import pygame
import sys

# Настройки окна и доски
WIDTH, HEIGHT = 600, 600
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH // COLS

# Цветовая палитра
WHITE = (245, 245, 245)
BLACK = (25, 25, 25)
BOARD_LIGHT = (238, 238, 210)
BOARD_DARK = (118, 150, 86)
HIGHLIGHT = (106, 170, 100)
SELECTED = (186, 202, 68)
GOLD = (255, 215, 0)

PLAYER_WHITE = 1
PLAYER_BLACK = 2

class Piece:
    def __init__(self, row, col, player):
        self.row = row
        self.col = col
        self.player = player
        self.is_king = False

    def make_king(self):
        self.is_king = True

    def draw(self, screen):
        radius = SQUARE_SIZE // 2 - 10
        center_x = self.col * SQUARE_SIZE + SQUARE_SIZE // 2
        center_y = self.row * SQUARE_SIZE + SQUARE_SIZE // 2

        color = WHITE if self.player == PLAYER_WHITE else BLACK
        border_color = (120, 120, 120) if self.player == PLAYER_WHITE else (80, 80, 80)

        pygame.draw.circle(screen, color, (center_x, center_y), radius)
        pygame.draw.circle(screen, border_color, (center_x, center_y), radius, 3)

        if self.is_king:
            pygame.draw.circle(screen, GOLD, (center_x, center_y), radius // 2)
            pygame.draw.circle(screen, (0, 0, 0), (center_x, center_y), radius // 2, 2)

 

class CheckersBoard:
    def __init__(self):
        self.board = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.turn = PLAYER_WHITE
        self.selected_piece = None
        self.valid_moves = {}
        self.init_board()

    def init_board(self):
        for r in range(ROWS):
            for c in range(COLS):
                if (r + c) % 2 == 1:
                    if r < 3:
                        self.board[r][c] = Piece(r, c, PLAYER_BLACK)
                    elif r > 4:
                        self.board[r][c] = Piece(r, c, PLAYER_WHITE)

    def draw_grid(self, screen):
        for r in range(ROWS):
            for c in range(COLS):
                color = BOARD_LIGHT if (r + c) % 2 == 0 else BOARD_DARK
                pygame.draw.rect(screen, color, (c * SQUARE_SIZE, r * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

    def draw(self, screen):
        self.draw_grid(screen)

        # Подсветка выбранной шашки
        if self.selected_piece:
            r, c = self.selected_piece.row, self.selected_piece.col
            pygame.draw.rect(screen, SELECTED, (c * SQUARE_SIZE, r * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

        # Подсветка доступных ходов
        for r, c in self.valid_moves:
            center = (c * SQUARE_SIZE + SQUARE_SIZE // 2, r * SQUARE_SIZE + SQUARE_SIZE // 2)
            pygame.draw.circle(screen, HIGHLIGHT, center, 14)

        # Отрисовка фигур
        for r in range(ROWS):
            for c in range(COLS):
                piece = self.board[r][c]
                if piece:
                    piece.draw(screen)

    def select(self, row, col):
        if self.selected_piece:
            moved = self._move(row, col)
            if not moved:
                self.selected_piece = None
                self.valid_moves = {}
                self.select(row, col)
        else:
            piece = self.board[row][col]
            if piece and piece.player == self.turn:
                self.selected_piece = piece
                self.valid_moves = self.calculate_moves(piece)

    def _move(self, row, col):
        if self.selected_piece and (row, col) in self.valid_moves:
            captured = self.valid_moves[(row, col)]
            old_r, old_c = self.selected_piece.row, self.selected_piece.col

            self.board[row][col] = self.selected_piece
            self.board[old_r][old_c] = None
            self.selected_piece.row = row
            self.selected_piece.col = col

            if captured:
                self.board[captured.row][captured.col] = None

            # Превращение в дамку
            if self.turn == PLAYER_WHITE and row == 0:
                self.selected_piece.make_king()
            elif self.turn == PLAYER_BLACK and row == ROWS - 1:
                self.selected_piece.make_king()

            self.change_turn()
            return True
        return False

    def change_turn(self):
        self.selected_piece = None
        self.valid_moves = {}
        self.turn = PLAYER_BLACK if self.turn == PLAYER_WHITE else PLAYER_WHITE

    def calculate_moves(self, piece):
        moves = {}
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)] if piece.is_king else (
            [(-1, -1), (-1, 1)] if piece.player == PLAYER_WHITE else [(1, -1), (1, 1)]
        )

        for dr, dc in directions:
            nr, nc = piece.row + dr, piece.col + dc
            if 0 <= nr < ROWS and 0 <= nc < COLS:
                # Обычный шаг
                if self.board[nr][nc] is None:
                    moves[(nr, nc)] = None
                # Взятие шашки противника
                elif self.board[nr][nc].player != piece.player:
                    jump_r, jump_c = nr + dr, nc + dc
                    if 0 <= jump_r < ROWS and 0 <= jump_c < COLS:
                        if self.board[jump_r][jump_c] is None:
                            moves[(jump_r, jump_c)] = self.board[nr][nc]

        return moves

 

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Шашки (Checkers)")
    clock = pygame.time.Clock()
    game_board = CheckersBoard()

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                row = pos[1] // SQUARE_SIZE
                col = pos[0] // SQUARE_SIZE
                game_board.select(row, col)

        game_board.draw(screen)
        pygame.display.flip()

 

if __name__ == "__main__":
    main()