class Move:
    """
    Represents a chess move with all necessary information for making and unmaking moves.
    """

    def __init__(self, start_row, start_col, end_row, end_col):
        self.start_row = start_row
        self.start_col = start_col
        self.end_row = end_row
        self.end_col = end_col

        # State storage for unmake_move
        self.piece_moved = None
        self.piece_captured = None

        # Special move flags
        self.is_en_passant = False
        self.is_castling = False
        self.is_promotion = False
        self.promotion_piece = None  # 'Q', 'R', 'B', 'N'

        # Additional state to restore
        self.en_passant_square = None  # Store previous en passant square
        self.castling_rights = None    # Store previous castling rights
        self.halfmove_clock = None     # Store previous halfmove clock (for 50-move rule)

    def __str__(self):
        """String representation using algebraic notation."""
        files = 'abcdefgh'
        ranks = '87654321'

        start = files[self.start_col] + ranks[self.start_row]
        end = files[self.end_col] + ranks[self.end_row]

        if self.is_promotion:
            return f"{start}{end}={self.promotion_piece}"
        elif self.is_castling:
            return "O-O" if self.end_col > self.start_col else "O-O-O"
        else:
            return f"{start}{end}"

    def __eq__(self, other):
        """Compare moves for equality."""
        if not isinstance(other, Move):
            return False
        return (self.start_row == other.start_row and
                self.start_col == other.start_col and
                self.end_row == other.end_row and
                self.end_col == other.end_col and
                self.promotion_piece == other.promotion_piece)

    def __hash__(self):
        """Hash function for using moves in sets/dicts."""
        return hash((self.start_row, self.start_col, self.end_row, self.end_col, self.promotion_piece))
