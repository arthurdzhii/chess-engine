from move import Move


class Board:
    """
    Represents a chess board using a 2D list.
    Piece notation: uppercase for white (PNBRQK), lowercase for black (pnbrqk), None for empty
    """

    def __init__(self):
        # 8x8 board represented as 2D list [row][col]
        # row 0 = rank 8, row 7 = rank 1 (from white's perspective)
        self.board = [
            ['r', 'n', 'b', 'q', 'k', 'b', 'n', 'r'],  # rank 8
            ['p', 'p', 'p', 'p', 'p', 'p', 'p', 'p'],  # rank 7
            [None, None, None, None, None, None, None, None],  # rank 6
            [None, None, None, None, None, None, None, None],  # rank 5
            [None, None, None, None, None, None, None, None],  # rank 4
            [None, None, None, None, None, None, None, None],  # rank 3
            ['P', 'P', 'P', 'P', 'P', 'P', 'P', 'P'],  # rank 2
            ['R', 'N', 'B', 'Q', 'K', 'B', 'N', 'R']   # rank 1
        ]

        # Game state
        self.white_to_move = True
        self.move_history = []

        # Castling rights: [white_kingside, white_queenside, black_kingside, black_queenside]
        self.castling_rights = [True, True, True, True]

        # En passant target square (row, col) or None
        self.en_passant_square = None

        # Halfmove clock for 50-move rule
        self.halfmove_clock = 0

        # Fullmove number
        self.fullmove_number = 1

    def make_move(self, move):
        """
        Makes a move on the board and updates game state.
        Stores all necessary information in the move object for unmake_move.
        """
        # Store current state in move object for unmake
        move.piece_moved = self.board[move.start_row][move.start_col]
        move.piece_captured = self.board[move.end_row][move.end_col]
        move.en_passant_square = self.en_passant_square
        move.castling_rights = self.castling_rights.copy()
        move.halfmove_clock = self.halfmove_clock

        # Update halfmove clock
        if move.piece_captured or (move.piece_moved and move.piece_moved.lower() == 'p'):
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1

        # Handle special moves
        if move.is_en_passant:
            # Remove captured pawn
            captured_pawn_row = move.start_row
            self.board[captured_pawn_row][move.end_col] = None

        elif move.is_castling:
            # Move the rook
            if move.end_col > move.start_col:  # Kingside castling
                rook = self.board[move.start_row][7]
                self.board[move.start_row][7] = None
                self.board[move.start_row][5] = rook
            else:  # Queenside castling
                rook = self.board[move.start_row][0]
                self.board[move.start_row][0] = None
                self.board[move.start_row][3] = rook

        elif move.is_promotion:
            # Replace pawn with promotion piece
            if self.white_to_move:
                move.piece_moved = move.promotion_piece.upper()
            else:
                move.piece_moved = move.promotion_piece.lower()

        # Make the move
        self.board[move.end_row][move.end_col] = move.piece_moved
        self.board[move.start_row][move.start_col] = None

        # Update castling rights
        self._update_castling_rights(move)

        # Update en passant square
        self.en_passant_square = None
        if move.piece_moved and move.piece_moved.lower() == 'p':
            # Check for double pawn push
            if abs(move.end_row - move.start_row) == 2:
                self.en_passant_square = ((move.start_row + move.end_row) // 2, move.start_col)

        # Update turn
        if not self.white_to_move:
            self.fullmove_number += 1
        self.white_to_move = not self.white_to_move

        # Add move to history
        self.move_history.append(move)

    def unmake_move(self):
        """
        Unmakes the last move by restoring the board state from the move object.
        """
        if not self.move_history:
            return

        move = self.move_history.pop()

        # Restore board position
        self.board[move.start_row][move.start_col] = move.piece_moved
        self.board[move.end_row][move.end_col] = move.piece_captured

        # Restore special moves
        if move.is_en_passant:
            # Restore captured pawn
            captured_pawn_row = move.start_row
            captured_pawn = 'p' if self.white_to_move else 'P'
            self.board[captured_pawn_row][move.end_col] = captured_pawn

        elif move.is_castling:
            # Restore the rook
            if move.end_col > move.start_col:  # Kingside castling
                rook = self.board[move.start_row][5]
                self.board[move.start_row][5] = None
                self.board[move.start_row][7] = rook
            else:  # Queenside castling
                rook = self.board[move.start_row][3]
                self.board[move.start_row][3] = None
                self.board[move.start_row][0] = rook

        elif move.is_promotion:
            # Restore the pawn
            pawn = 'P' if not self.white_to_move else 'p'
            self.board[move.start_row][move.start_col] = pawn

        # Restore game state
        self.en_passant_square = move.en_passant_square
        self.castling_rights = move.castling_rights
        self.halfmove_clock = move.halfmove_clock

        # Restore turn
        self.white_to_move = not self.white_to_move
        if self.white_to_move:
            self.fullmove_number -= 1

    def _update_castling_rights(self, move):
        """Updates castling rights based on the move made."""
        piece = move.piece_moved
        if not piece:
            return

        # If king moves, lose both castling rights
        if piece == 'K':
            self.castling_rights[0] = False  # White kingside
            self.castling_rights[1] = False  # White queenside
        elif piece == 'k':
            self.castling_rights[2] = False  # Black kingside
            self.castling_rights[3] = False  # Black queenside

        # If rook moves from starting position, lose that side's castling
        if piece == 'R':
            if move.start_row == 7 and move.start_col == 7:
                self.castling_rights[0] = False  # White kingside
            elif move.start_row == 7 and move.start_col == 0:
                self.castling_rights[1] = False  # White queenside

        elif piece == 'r':
            if move.start_row == 0 and move.start_col == 7:
                self.castling_rights[2] = False  # Black kingside
            elif move.start_row == 0 and move.start_col == 0:
                self.castling_rights[3] = False  # Black queenside

        # If rook is captured, lose that side's castling
        if move.piece_captured:
            if move.end_row == 7 and move.end_col == 7:
                self.castling_rights[0] = False  # White kingside
            elif move.end_row == 7 and move.end_col == 0:
                self.castling_rights[1] = False  # White queenside
            elif move.end_row == 0 and move.end_col == 7:
                self.castling_rights[2] = False  # Black kingside
            elif move.end_row == 0 and move.end_col == 0:
                self.castling_rights[3] = False  # Black queenside

    def display(self):
        """Displays the board in a readable format."""
        print("\n  a b c d e f g h")
        for i, row in enumerate(self.board):
            rank = 8 - i
            print(f"{rank} ", end="")
            for piece in row:
                if piece is None:
                    print(". ", end="")
                else:
                    print(f"{piece} ", end="")
            print(f"{rank}")
        print("  a b c d e f g h\n")

        turn = "White" if self.white_to_move else "Black"
        print(f"Turn: {turn}")
        print(f"Castling: {'K' if self.castling_rights[0] else ''}"
              f"{'Q' if self.castling_rights[1] else ''}"
              f"{'k' if self.castling_rights[2] else ''}"
              f"{'q' if self.castling_rights[3] else ''}")
        print(f"En passant: {self.en_passant_square}")
        print(f"Halfmove clock: {self.halfmove_clock}")
        print(f"Fullmove: {self.fullmove_number}\n")
