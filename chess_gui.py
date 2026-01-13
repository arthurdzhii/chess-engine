"""
Chess GUI using Pygame
Provides a graphical interface to play against the chess engine
"""
import pygame
import sys
import threading
from board import Board
from move_generator import MoveGenerator
from engine import Engine
from evaluator import Evaluator
from move import Move


# Colors
WHITE = (240, 217, 181)
BLACK = (181, 136, 99)
HIGHLIGHT = (246, 246, 105, 128)  # Yellow highlight with transparency
SELECTED = (130, 151, 105, 128)   # Green highlight for selected piece
LEGAL_MOVE = (0, 128, 0, 100)     # Green dot for legal moves
BG_COLOR = (48, 46, 43)
TEXT_COLOR = (220, 220, 220)
ENGINE_THINKING = (255, 200, 0)

# Piece colors
PIECE_WHITE = (255, 255, 255)
PIECE_BLACK = (0, 0, 0)
PIECE_OUTLINE = (50, 50, 50)

# Board settings
SQUARE_SIZE = 80
BOARD_SIZE = SQUARE_SIZE * 8
INFO_PANEL_WIDTH = 200
WINDOW_WIDTH = BOARD_SIZE + INFO_PANEL_WIDTH
WINDOW_HEIGHT = BOARD_SIZE


class ChessGUI:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Chess Engine - You (White) vs AI (Black)")

        # Game state
        self.board = Board()
        self.move_generator = MoveGenerator(self.board)
        self.evaluator = Evaluator()
        self.engine = Engine(self.evaluator, search_depth=4)

        # UI state
        self.selected_square = None
        self.legal_moves = []
        self.last_move = None
        self.engine_thinking = False
        self.pending_engine_move = None  # Store engine move to apply after thinking
        self.current_eval = 0.0
        self.engine_stats = {"nodes": 0, "pruned": 0}
        self.game_over = False
        self.game_over_message = ""

        # Drag and drop state
        self.dragging = False
        self.drag_piece = None
        self.drag_start_square = None
        self.drag_pos = (0, 0)

        # Fonts - use system font that supports Unicode
        try:
            # Try to use a system font that supports Unicode chess symbols
            self.info_font = pygame.font.SysFont('segoeuisymbol,arial,dejavusans', 24)
            self.title_font = pygame.font.SysFont('segoeuisymbol,arial,dejavusans', 20, bold=True)
            self.small_font = pygame.font.SysFont('segoeuisymbol,arial,dejavusans', 16)
            self.tiny_font = pygame.font.SysFont('segoeuisymbol,arial,dejavusans', 14)
        except:
            # Fallback to default font
            self.info_font = pygame.font.Font(None, 24)
            self.title_font = pygame.font.Font(None, 26)
            self.small_font = pygame.font.Font(None, 16)
            self.tiny_font = pygame.font.Font(None, 14)

        # Create piece surfaces
        self.piece_images = {}
        self._create_piece_images()

        # Generate all legal moves at start
        self.update_legal_moves()

    def _create_piece_images(self):
        """Load piece images from the pieces folder."""
        import os
        import sys

        piece_size = SQUARE_SIZE - 10

        # Handle PyInstaller bundled resources
        if getattr(sys, 'frozen', False):
            # Running as compiled executable
            base_path = sys._MEIPASS
        else:
            # Running as script
            base_path = os.path.dirname(os.path.abspath(__file__))

        pieces_folder = os.path.join(base_path, "pieces")

        # Mapping from our notation to file names
        piece_mapping = {
            'K': 'wK.png', 'Q': 'wQ.png', 'R': 'wR.png',
            'B': 'wB.png', 'N': 'wN.png', 'P': 'wP.png',
            'k': 'bK.png', 'q': 'bQ.png', 'r': 'bR.png',
            'b': 'bB.png', 'n': 'bN.png', 'p': 'bP.png'
        }

        for piece, filename in piece_mapping.items():
            filepath = os.path.join(pieces_folder, filename)
            try:
                # Load image and scale to fit square
                image = pygame.image.load(filepath)
                # Scale image to piece_size while maintaining aspect ratio
                image = pygame.transform.smoothscale(image, (piece_size, piece_size))
                self.piece_images[piece] = image
            except FileNotFoundError:
                print(f"Warning: Could not load {filepath}, using fallback graphics")
                # Fallback to hand-drawn if image not found
                is_white = piece.isupper()
                self.piece_images[piece] = self._draw_piece(piece.upper(), is_white, piece_size)

    def _draw_piece(self, piece_type, is_white, size):
        """Draw a single piece on a surface."""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        color = PIECE_WHITE if is_white else PIECE_BLACK
        outline = PIECE_BLACK if is_white else PIECE_WHITE
        center_x = size // 2
        center_y = size // 2

        if piece_type == 'P':  # Pawn
            # Simple circle on top of trapezoid
            pygame.draw.circle(surface, color, (center_x, center_y - size//4), size//6)
            pygame.draw.circle(surface, outline, (center_x, center_y - size//4), size//6, 2)
            points = [
                (center_x - size//5, center_y),
                (center_x + size//5, center_y),
                (center_x + size//4, center_y + size//3),
                (center_x - size//4, center_y + size//3)
            ]
            pygame.draw.polygon(surface, color, points)
            pygame.draw.polygon(surface, outline, points, 2)

        elif piece_type == 'N':  # Knight
            # Horse-like shape
            points = [
                (center_x - size//6, center_y + size//3),
                (center_x - size//6, center_y),
                (center_x, center_y - size//3),
                (center_x + size//4, center_y - size//5),
                (center_x + size//5, center_y + size//6),
                (center_x + size//4, center_y + size//3)
            ]
            pygame.draw.polygon(surface, color, points)
            pygame.draw.polygon(surface, outline, points, 2)

        elif piece_type == 'B':  # Bishop
            # Diamond with circle on top
            pygame.draw.circle(surface, color, (center_x, center_y - size//3), size//8)
            pygame.draw.circle(surface, outline, (center_x, center_y - size//3), size//8, 2)
            points = [
                (center_x, center_y - size//4),
                (center_x + size//6, center_y + size//8),
                (center_x + size//4, center_y + size//3),
                (center_x - size//4, center_y + size//3),
                (center_x - size//6, center_y + size//8)
            ]
            pygame.draw.polygon(surface, color, points)
            pygame.draw.polygon(surface, outline, points, 2)

        elif piece_type == 'R':  # Rook
            # Castle tower shape
            # Top crenellations
            rect_width = size // 2
            pygame.draw.rect(surface, color, (center_x - rect_width//2, center_y - size//3, rect_width//3, size//8))
            pygame.draw.rect(surface, color, (center_x + rect_width//6, center_y - size//3, rect_width//3, size//8))
            # Main body
            pygame.draw.rect(surface, color, (center_x - rect_width//2, center_y - size//4, rect_width, size//2))
            pygame.draw.rect(surface, color, (center_x - rect_width//1.5, center_y + size//5, int(rect_width*1.3), size//8))
            # Outlines
            pygame.draw.rect(surface, outline, (center_x - rect_width//2, center_y - size//3, rect_width//3, size//8), 2)
            pygame.draw.rect(surface, outline, (center_x + rect_width//6, center_y - size//3, rect_width//3, size//8), 2)
            pygame.draw.rect(surface, outline, (center_x - rect_width//2, center_y - size//4, rect_width, size//2), 2)
            pygame.draw.rect(surface, outline, (center_x - rect_width//1.5, center_y + size//5, int(rect_width*1.3), size//8), 2)

        elif piece_type == 'Q':  # Queen
            # Crown with multiple points
            pygame.draw.circle(surface, color, (center_x, center_y - size//4), size//7)
            pygame.draw.circle(surface, outline, (center_x, center_y - size//4), size//7, 2)
            # Body
            points = [
                (center_x, center_y - size//5),
                (center_x + size//4, center_y + size//8),
                (center_x + size//3, center_y + size//3),
                (center_x - size//3, center_y + size//3),
                (center_x - size//4, center_y + size//8)
            ]
            pygame.draw.polygon(surface, color, points)
            pygame.draw.polygon(surface, outline, points, 2)
            # Crown points
            for offset in [-size//6, 0, size//6]:
                pygame.draw.circle(surface, color, (center_x + offset, center_y - size//3), size//12)
                pygame.draw.circle(surface, outline, (center_x + offset, center_y - size//3), size//12, 1)

        elif piece_type == 'K':  # King
            # Cross on top
            pygame.draw.line(surface, color, (center_x, center_y - size//2.5), (center_x, center_y - size//4), 4)
            pygame.draw.line(surface, color, (center_x - size//12, center_y - size//3), (center_x + size//12, center_y - size//3), 4)
            pygame.draw.line(surface, outline, (center_x, center_y - size//2.5), (center_x, center_y - size//4), 2)
            pygame.draw.line(surface, outline, (center_x - size//12, center_y - size//3), (center_x + size//12, center_y - size//3), 2)
            # Body
            points = [
                (center_x, center_y - size//6),
                (center_x + size//4, center_y + size//8),
                (center_x + size//3, center_y + size//3),
                (center_x - size//3, center_y + size//3),
                (center_x - size//4, center_y + size//8)
            ]
            pygame.draw.polygon(surface, color, points)
            pygame.draw.polygon(surface, outline, points, 2)

        return surface

    def update_legal_moves(self):
        """Update the list of legal moves for current position."""
        self.move_generator = MoveGenerator(self.board)
        self.legal_moves = self.move_generator.generate_legal_moves()

        # Check for game over
        if len(self.legal_moves) == 0:
            if self.move_generator.is_in_check(self.board.white_to_move):
                winner = "Black" if self.board.white_to_move else "White"
                self.game_over_message = f"Checkmate! {winner} wins!"
            else:
                self.game_over_message = "Stalemate! Draw."
            self.game_over = True

    def board_coords_to_square(self, x, y):
        """Convert screen coordinates to board square (row, col)."""
        if x < 0 or x >= BOARD_SIZE or y < 0 or y >= BOARD_SIZE:
            return None
        col = x // SQUARE_SIZE
        row = y // SQUARE_SIZE
        return (row, col)

    def square_to_screen(self, row, col):
        """Convert board square to screen coordinates."""
        x = col * SQUARE_SIZE
        y = row * SQUARE_SIZE
        return (x, y)

    def draw_board(self):
        """Draw the chess board."""
        for row in range(8):
            for col in range(8):
                color = WHITE if (row + col) % 2 == 0 else BLACK
                x, y = self.square_to_screen(row, col)
                pygame.draw.rect(self.screen, color, (x, y, SQUARE_SIZE, SQUARE_SIZE))

        # Draw coordinates
        coord_font = pygame.font.Font(None, 20)
        for i in range(8):
            # Files (a-h) at bottom
            file_label = coord_font.render(chr(ord('a') + i), True,
                                          BLACK if i % 2 == 0 else WHITE)
            self.screen.blit(file_label, (i * SQUARE_SIZE + SQUARE_SIZE - 15,
                                         BOARD_SIZE - 15))

            # Ranks (1-8) on left
            rank_label = coord_font.render(str(8 - i), True,
                                          BLACK if i % 2 == 1 else WHITE)
            self.screen.blit(rank_label, (5, i * SQUARE_SIZE + 5))

    def draw_highlights(self):
        """Draw highlights for last move and selected square."""
        # Highlight last move
        if self.last_move:
            s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
            s.fill(HIGHLIGHT)
            x, y = self.square_to_screen(self.last_move.start_row, self.last_move.start_col)
            self.screen.blit(s, (x, y))
            x, y = self.square_to_screen(self.last_move.end_row, self.last_move.end_col)
            self.screen.blit(s, (x, y))

        # Highlight selected square
        if self.selected_square:
            s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
            s.fill(SELECTED)
            x, y = self.square_to_screen(self.selected_square[0], self.selected_square[1])
            self.screen.blit(s, (x, y))

            # Draw legal move indicators
            for move in self.legal_moves:
                if (move.start_row == self.selected_square[0] and
                    move.start_col == self.selected_square[1]):
                    x, y = self.square_to_screen(move.end_row, move.end_col)
                    center_x = x + SQUARE_SIZE // 2
                    center_y = y + SQUARE_SIZE // 2
                    pygame.draw.circle(self.screen, LEGAL_MOVE, (center_x, center_y), 12)

    def draw_pieces(self):
        """Draw all chess pieces on the board."""
        for row in range(8):
            for col in range(8):
                # Skip drawing the piece being dragged
                if self.dragging and self.drag_start_square == (row, col):
                    continue

                piece = self.board.board[row][col]
                if piece and piece in self.piece_images:
                    piece_img = self.piece_images[piece]
                    x, y = self.square_to_screen(row, col)
                    # Center the piece in the square
                    img_rect = piece_img.get_rect(center=(x + SQUARE_SIZE//2, y + SQUARE_SIZE//2))
                    self.screen.blit(piece_img, img_rect)

    def draw_dragged_piece(self):
        """Draw the piece being dragged at the mouse cursor."""
        if self.dragging and self.drag_piece and self.drag_piece in self.piece_images:
            piece_img = self.piece_images[self.drag_piece]
            img_rect = piece_img.get_rect(center=self.drag_pos)
            self.screen.blit(piece_img, img_rect)

    def draw_info_panel(self):
        """Draw the information panel on the right side."""
        panel_x = BOARD_SIZE

        # Background
        pygame.draw.rect(self.screen, BG_COLOR, (panel_x, 0, INFO_PANEL_WIDTH, WINDOW_HEIGHT))

        y_offset = 20

        # Title
        title = self.title_font.render("Arturs' skakbot", True, TEXT_COLOR)
        self.screen.blit(title, (panel_x + 20, y_offset))
        y_offset += 50

        # Current turn
        turn_text = "White's Turn" if self.board.white_to_move else "Black's Turn"
        if self.engine_thinking:
            turn_text = "AI Thinking..."
            turn_color = ENGINE_THINKING
        else:
            turn_color = TEXT_COLOR
        turn = self.small_font.render(turn_text, True, turn_color)
        self.screen.blit(turn, (panel_x + 20, y_offset))
        y_offset += 30

        # Move history (last 20 moves)
        history_title = self.small_font.render("Moves:", True, TEXT_COLOR)
        self.screen.blit(history_title, (panel_x + 20, y_offset))
        y_offset += 20

        # Piece symbols for display
        piece_symbols = {
            'K': '♔', 'Q': '♕', 'R': '♖', 'B': '♗', 'N': '♘', 'P': '♙',
            'k': '♚', 'q': '♛', 'r': '♜', 'b': '♝', 'n': '♞', 'p': '♟'
        }

        move_history = self.board.move_history[-30:]  # Last 20 moves
        for i, move in enumerate(reversed(move_history)):
            move_num = len(self.board.move_history) - i

            # Get piece symbol
            piece = move.piece_moved if move.piece_moved else ''
            piece_symbol = piece_symbols.get(piece, '')

            # Format move text with piece symbol
            if move.is_castling:
                move_text = f"{move_num}. {move}"
            else:
                move_text = f"{move_num}. {piece_symbol}{move}"

            move_label = self.tiny_font.render(move_text, True, TEXT_COLOR)
            self.screen.blit(move_label, (panel_x + 20, y_offset))
            y_offset += 14

        # Game over message
        if self.game_over:
            y_offset = WINDOW_HEIGHT - 100
            game_over_title = self.title_font.render("Game Over!", True, (255, 100, 100))
            self.screen.blit(game_over_title, (panel_x + 20, y_offset))
            y_offset += 40

            message = self.info_font.render(self.game_over_message, True, TEXT_COLOR)
            self.screen.blit(message, (panel_x + 20, y_offset))

    def handle_mouse_down(self, x, y):
        """Handle mouse button down - start dragging a piece."""
        if self.game_over or self.engine_thinking:
            return

        # Can only move on player's turn (White)
        if not self.board.white_to_move:
            return

        # Check if click is on the board
        if x >= BOARD_SIZE:
            return

        square = self.board_coords_to_square(x, y)
        if not square:
            return

        row, col = square
        piece = self.board.board[row][col]

        # Start dragging if clicking on a white piece
        if piece and piece.isupper():
            self.dragging = True
            self.drag_piece = piece
            self.drag_start_square = (row, col)
            self.drag_pos = (x, y)
            self.selected_square = (row, col)

    def handle_mouse_motion(self, x, y):
        """Handle mouse motion - update dragged piece position."""
        if self.dragging:
            self.drag_pos = (x, y)

    def handle_mouse_up(self, x, y):
        """Handle mouse button up - complete the move."""
        if not self.dragging:
            return

        self.dragging = False

        # Check if released on the board
        if x >= BOARD_SIZE or x < 0 or y < 0 or y >= BOARD_SIZE:
            self.selected_square = None
            return

        square = self.board_coords_to_square(x, y)
        if not square:
            self.selected_square = None
            return

        end_row, end_col = square
        start_row, start_col = self.drag_start_square

        # Find matching legal move
        move_to_make = None
        for move in self.legal_moves:
            if (move.start_row == start_row and move.start_col == start_col and
                move.end_row == end_row and move.end_col == end_col):
                move_to_make = move
                break

        if move_to_make:
            # Check for pawn promotion
            if move_to_make.piece_moved and move_to_make.piece_moved.lower() == 'p':
                if (move_to_make.piece_moved == 'P' and move_to_make.end_row == 0) or \
                   (move_to_make.piece_moved == 'p' and move_to_make.end_row == 7):
                    # Default to queen promotion
                    move_to_make.is_promotion = True
                    move_to_make.promotion_piece = 'Q'

            # Make the move
            self.make_move(move_to_make)
            self.selected_square = None

            # Engine makes its move after a short delay
            if not self.game_over:
                self.engine_thinking = True
                threading.Thread(target=self.engine_move, daemon=True).start()
        else:
            # Invalid move - just deselect
            self.selected_square = None

    def make_move(self, move):
        """Make a move and update game state."""
        self.board.make_move(move)
        self.last_move = move
        self.update_legal_moves()
        self.current_eval = self.evaluator.evaluate(self.board)

    def engine_move(self):
        """Let the engine make a move (runs in separate thread)."""
        import time
        import copy
        time.sleep(0.3)  # Small delay for better UX

        # Create a deep copy of the board so engine doesn't modify the display board
        board_copy = copy.deepcopy(self.board)
        best_move = self.engine.find_best_move(board_copy)
        stats = self.engine.get_search_stats()

        # Store the move and stats to apply on main thread during next draw cycle
        self.pending_engine_move = best_move
        self.engine_stats = {"nodes": stats['nodes_searched'], "pruned": stats['pruned_branches']}
        self.engine_thinking = False

    def draw(self):
        """Draw everything."""
        # Apply pending engine move if ready
        if self.pending_engine_move and not self.engine_thinking:
            self.make_move(self.pending_engine_move)
            self.pending_engine_move = None

        self.draw_board()
        self.draw_highlights()
        self.draw_pieces()
        self.draw_dragged_piece()  # Draw dragged piece on top
        self.draw_info_panel()
        pygame.display.flip()

    def run(self):
        """Main game loop."""
        clock = pygame.time.Clock()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        x, y = event.pos
                        self.handle_mouse_down(x, y)

                elif event.type == pygame.MOUSEMOTION:
                    x, y = event.pos
                    self.handle_mouse_motion(x, y)

                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:  # Left click release
                        x, y = event.pos
                        self.handle_mouse_up(x, y)

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_u:  # Undo
                        if len(self.board.move_history) >= 2 and not self.engine_thinking:
                            # Undo both player and engine moves
                            self.board.unmake_move()
                            self.board.unmake_move()
                            self.update_legal_moves()
                            self.selected_square = None
                            self.current_eval = self.evaluator.evaluate(self.board)
                            self.game_over = False

                    elif event.key == pygame.K_r:  # Reset
                        self.__init__()

            self.draw()
            clock.tick(60)  # 60 FPS


if __name__ == "__main__":
    game = ChessGUI()
    game.run()
