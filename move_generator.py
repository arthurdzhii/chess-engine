from move import Move


class MoveGenerator:
    """
    Generates all legal moves for a given board position.
    Handles piece movement patterns, path obstructions, and special moves.
    """

    def __init__(self, board):
        """
        Initialize the move generator with a board instance.

        Args:
            board: Board instance to generate moves for
        """
        self.board = board

    def generate_all_moves(self):
        """
        Generate all pseudo-legal moves for the current position.
        Pseudo-legal means moves that are legal by piece movement rules
        but may leave the king in check.

        Returns:
            List of Move objects
        """
        moves = []

        for row in range(8):
            for col in range(8):
                piece = self.board.board[row][col]
                if piece is None:
                    continue

                # Check if piece belongs to the current player
                is_white_piece = piece.isupper()
                if is_white_piece != self.board.white_to_move:
                    continue

                # Generate moves based on piece type
                piece_type = piece.lower()
                if piece_type == 'p':
                    moves.extend(self.generate_pawn_moves(row, col))
                elif piece_type == 'n':
                    moves.extend(self.generate_knight_moves(row, col))
                elif piece_type == 'b':
                    moves.extend(self.generate_bishop_moves(row, col))
                elif piece_type == 'r':
                    moves.extend(self.generate_rook_moves(row, col))
                elif piece_type == 'q':
                    moves.extend(self.generate_queen_moves(row, col))
                elif piece_type == 'k':
                    moves.extend(self.generate_king_moves(row, col))

        return moves

    def generate_pawn_moves(self, row, col):
        """
        Generate all pawn moves from the given position.
        Handles: single push, double push, captures, en passant, promotions.

        Args:
            row, col: Position of the pawn

        Returns:
            List of Move objects
        """
        moves = []
        piece = self.board.board[row][col]
        is_white = piece.isupper()

        # Direction: white pawns move up (row decreases), black pawns move down
        direction = -1 if is_white else 1
        start_row = 6 if is_white else 1
        promotion_row = 0 if is_white else 7

        # Single push forward
        new_row = row + direction
        if 0 <= new_row < 8 and self.board.board[new_row][col] is None:
            if new_row == promotion_row:
                # Promotion moves
                for promotion_piece in ['Q', 'R', 'B', 'N']:
                    move = Move(row, col, new_row, col)
                    move.is_promotion = True
                    move.promotion_piece = promotion_piece
                    moves.append(move)
            else:
                moves.append(Move(row, col, new_row, col))

            # Double push from starting position
            if row == start_row:
                new_row_double = row + 2 * direction
                if self.board.board[new_row_double][col] is None:
                    moves.append(Move(row, col, new_row_double, col))

        # Captures (diagonal)
        for col_offset in [-1, 1]:
            new_col = col + col_offset
            new_row = row + direction

            if 0 <= new_row < 8 and 0 <= new_col < 8:
                target_piece = self.board.board[new_row][new_col]

                # Regular capture
                if target_piece is not None and target_piece.isupper() != is_white:
                    if new_row == promotion_row:
                        # Capture with promotion
                        for promotion_piece in ['Q', 'R', 'B', 'N']:
                            move = Move(row, col, new_row, new_col)
                            move.is_promotion = True
                            move.promotion_piece = promotion_piece
                            moves.append(move)
                    else:
                        moves.append(Move(row, col, new_row, new_col))

                # En passant capture
                elif self.board.en_passant_square == (new_row, new_col):
                    move = Move(row, col, new_row, new_col)
                    move.is_en_passant = True
                    moves.append(move)

        return moves

    def generate_knight_moves(self, row, col):
        """
        Generate all knight moves from the given position.
        Knights move in an L-shape: 2 squares in one direction, 1 in perpendicular.

        Args:
            row, col: Position of the knight

        Returns:
            List of Move objects
        """
        moves = []
        piece = self.board.board[row][col]
        is_white = piece.isupper()

        # All 8 possible knight moves
        knight_moves = [
            (-2, -1), (-2, 1), (-1, -2), (-1, 2),
            (1, -2), (1, 2), (2, -1), (2, 1)
        ]

        for row_offset, col_offset in knight_moves:
            new_row = row + row_offset
            new_col = col + col_offset

            if 0 <= new_row < 8 and 0 <= new_col < 8:
                target_piece = self.board.board[new_row][new_col]

                # Can move to empty square or capture opponent's piece
                if target_piece is None or target_piece.isupper() != is_white:
                    moves.append(Move(row, col, new_row, new_col))

        return moves

    def generate_bishop_moves(self, row, col):
        """
        Generate all bishop moves from the given position.
        Bishops move diagonally any number of squares until blocked.

        Args:
            row, col: Position of the bishop

        Returns:
            List of Move objects
        """
        moves = []
        piece = self.board.board[row][col]
        is_white = piece.isupper()

        # Four diagonal directions
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        for row_dir, col_dir in directions:
            for distance in range(1, 8):
                new_row = row + row_dir * distance
                new_col = col + col_dir * distance

                if not (0 <= new_row < 8 and 0 <= new_col < 8):
                    break

                target_piece = self.board.board[new_row][new_col]

                if target_piece is None:
                    # Empty square, can move here
                    moves.append(Move(row, col, new_row, new_col))
                elif target_piece.isupper() != is_white:
                    # Opponent's piece, can capture
                    moves.append(Move(row, col, new_row, new_col))
                    break
                else:
                    # Own piece, blocked
                    break

        return moves

    def generate_rook_moves(self, row, col):
        """
        Generate all rook moves from the given position.
        Rooks move horizontally or vertically any number of squares until blocked.

        Args:
            row, col: Position of the rook

        Returns:
            List of Move objects
        """
        moves = []
        piece = self.board.board[row][col]
        is_white = piece.isupper()

        # Four straight directions (up, down, left, right)
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        for row_dir, col_dir in directions:
            for distance in range(1, 8):
                new_row = row + row_dir * distance
                new_col = col + col_dir * distance

                if not (0 <= new_row < 8 and 0 <= new_col < 8):
                    break

                target_piece = self.board.board[new_row][new_col]

                if target_piece is None:
                    # Empty square, can move here
                    moves.append(Move(row, col, new_row, new_col))
                elif target_piece.isupper() != is_white:
                    # Opponent's piece, can capture
                    moves.append(Move(row, col, new_row, new_col))
                    break
                else:
                    # Own piece, blocked
                    break

        return moves

    def generate_queen_moves(self, row, col):
        """
        Generate all queen moves from the given position.
        Queens move like bishops and rooks combined (all 8 directions).

        Args:
            row, col: Position of the queen

        Returns:
            List of Move objects
        """
        moves = []

        # Queen moves are combination of bishop and rook moves
        moves.extend(self.generate_bishop_moves(row, col))
        moves.extend(self.generate_rook_moves(row, col))

        return moves

    def generate_king_moves(self, row, col):
        """
        Generate all king moves from the given position.
        Handles: regular moves (one square in any direction) and castling.

        Args:
            row, col: Position of the king

        Returns:
            List of Move objects
        """
        moves = []
        piece = self.board.board[row][col]
        is_white = piece.isupper()

        # Eight possible directions (one square each)
        directions = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]

        for row_dir, col_dir in directions:
            new_row = row + row_dir
            new_col = col + col_dir

            if 0 <= new_row < 8 and 0 <= new_col < 8:
                target_piece = self.board.board[new_row][new_col]

                # Can move to empty square or capture opponent's piece
                if target_piece is None or target_piece.isupper() != is_white:
                    moves.append(Move(row, col, new_row, new_col))

        # Castling moves
        moves.extend(self.generate_castling_moves(row, col))

        return moves

    def generate_castling_moves(self, row, col):
        """
        Generate castling moves for the king at the given position.
        Checks: castling rights, empty squares between king and rook, not castling through check.

        Args:
            row, col: Position of the king

        Returns:
            List of Move objects
        """
        moves = []
        piece = self.board.board[row][col]
        is_white = piece.isupper()

        if is_white:
            if self.board.castling_rights[0]:  # White kingside
                # Check if squares between king and rook are empty
                if (self.board.board[7][5] is None and
                    self.board.board[7][6] is None):
                    # Check if king is not in check and doesn't castle through check
                    # We check if squares are attacked by opponent (not is_white)
                    if (not self.is_square_attacked(7, 4, not is_white) and
                        not self.is_square_attacked(7, 5, not is_white) and
                        not self.is_square_attacked(7, 6, not is_white)):
                        move = Move(7, 4, 7, 6)
                        move.is_castling = True
                        moves.append(move)

            if self.board.castling_rights[1]:  # White queenside
                # Check if squares between king and rook are empty
                if (self.board.board[7][1] is None and
                    self.board.board[7][2] is None and
                    self.board.board[7][3] is None):
                    # Check if king is not in check and doesn't castle through check
                    # We check if squares are attacked by opponent (not is_white)
                    if (not self.is_square_attacked(7, 4, not is_white) and
                        not self.is_square_attacked(7, 3, not is_white) and
                        not self.is_square_attacked(7, 2, not is_white)):
                        move = Move(7, 4, 7, 2)
                        move.is_castling = True
                        moves.append(move)
        else:  # Black
            if self.board.castling_rights[2]:  # Black kingside
                # Check if squares between king and rook are empty
                if (self.board.board[0][5] is None and
                    self.board.board[0][6] is None):
                    # Check if king is not in check and doesn't castle through check
                    # We check if squares are attacked by opponent (not is_white = True = white)
                    if (not self.is_square_attacked(0, 4, not is_white) and
                        not self.is_square_attacked(0, 5, not is_white) and
                        not self.is_square_attacked(0, 6, not is_white)):
                        move = Move(0, 4, 0, 6)
                        move.is_castling = True
                        moves.append(move)

            if self.board.castling_rights[3]:  # Black queenside
                # Check if squares between king and rook are empty
                if (self.board.board[0][1] is None and
                    self.board.board[0][2] is None and
                    self.board.board[0][3] is None):
                    # Check if king is not in check and doesn't castle through check
                    # We check if squares are attacked by opponent (not is_white = True = white)
                    if (not self.is_square_attacked(0, 4, not is_white) and
                        not self.is_square_attacked(0, 3, not is_white) and
                        not self.is_square_attacked(0, 2, not is_white)):
                        move = Move(0, 4, 0, 2)
                        move.is_castling = True
                        moves.append(move)

        return moves

    def is_square_attacked(self, row, col, by_white):
        """
        Check if a square is attacked by the given color.
        Used for determining check and castling legality.

        Args:
            row, col: Square to check
            by_white: True if checking for white attacks, False for black

        Returns:
            True if square is attacked, False otherwise
        """
        # Check for pawn attacks
        pawn_direction = 1 if by_white else -1
        pawn = 'P' if by_white else 'p'

        for col_offset in [-1, 1]:
            attack_row = row + pawn_direction
            attack_col = col + col_offset
            if 0 <= attack_row < 8 and 0 <= attack_col < 8:
                if self.board.board[attack_row][attack_col] == pawn:
                    return True

        # Check for knight attacks
        knight = 'N' if by_white else 'n'
        knight_moves = [
            (-2, -1), (-2, 1), (-1, -2), (-1, 2),
            (1, -2), (1, 2), (2, -1), (2, 1)
        ]

        for row_offset, col_offset in knight_moves:
            attack_row = row + row_offset
            attack_col = col + col_offset
            if 0 <= attack_row < 8 and 0 <= attack_col < 8:
                if self.board.board[attack_row][attack_col] == knight:
                    return True

        # Check for bishop/queen diagonal attacks
        bishop = 'B' if by_white else 'b'
        queen = 'Q' if by_white else 'q'

        diagonal_directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        for row_dir, col_dir in diagonal_directions:
            for distance in range(1, 8):
                attack_row = row + row_dir * distance
                attack_col = col + col_dir * distance

                if not (0 <= attack_row < 8 and 0 <= attack_col < 8):
                    break

                piece = self.board.board[attack_row][attack_col]
                if piece is not None:
                    if piece == bishop or piece == queen:
                        return True
                    break

        # Check for rook/queen straight attacks
        rook = 'R' if by_white else 'r'

        straight_directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        for row_dir, col_dir in straight_directions:
            for distance in range(1, 8):
                attack_row = row + row_dir * distance
                attack_col = col + col_dir * distance

                if not (0 <= attack_row < 8 and 0 <= attack_col < 8):
                    break

                piece = self.board.board[attack_row][attack_col]
                if piece is not None:
                    if piece == rook or piece == queen:
                        return True
                    break

        # Check for king attacks
        king = 'K' if by_white else 'k'
        king_directions = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]

        for row_dir, col_dir in king_directions:
            attack_row = row + row_dir
            attack_col = col + col_dir
            if 0 <= attack_row < 8 and 0 <= attack_col < 8:
                if self.board.board[attack_row][attack_col] == king:
                    return True

        return False

    def is_in_check(self, white_king=None):
        """
        Check if the current player's king is in check.

        Args:
            white_king: True to check white's king, False for black's king.
                       If None, uses current turn.

        Returns:
            True if king is in check, False otherwise
        """
        if white_king is None:
            white_king = self.board.white_to_move

        # Find the king
        king = 'K' if white_king else 'k'
        king_row, king_col = None, None

        for row in range(8):
            for col in range(8):
                if self.board.board[row][col] == king:
                    king_row, king_col = row, col
                    break
            if king_row is not None:
                break

        if king_row is None:
            # King not found (shouldn't happen in valid position)
            return False

        # Check if king's square is attacked by opponent
        return self.is_square_attacked(king_row, king_col, not white_king)

    def generate_legal_moves(self):
        """
        Generate all legal moves for the current position.
        Filters out pseudo-legal moves that would leave the king in check.

        Returns:
            List of Move objects
        """
        pseudo_legal_moves = self.generate_all_moves()
        legal_moves = []

        for move in pseudo_legal_moves:
            # Make the move
            self.board.make_move(move)

            # Check if our king is in check after the move
            # Note: after make_move, it's the opponent's turn, so we check opponent's perspective
            if not self.is_in_check(not self.board.white_to_move):
                legal_moves.append(move)

            # Unmake the move
            self.board.unmake_move()

        return legal_moves
