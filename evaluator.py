class Evaluator:
    """
    Chess position evaluator that assigns a numeric score to a board position.
    Positive scores favor White, negative scores favor Black.

    The evaluator is modular and configurable:
    - Each evaluation component can be enabled/disabled
    - Each component has a tunable weight
    - Easy to add new evaluation components
    """

    # Piece-Square Tables (from White's perspective)
    # Based on the Simplified Evaluation Function
    # Row 0 = Rank 8 (black's back rank), Row 7 = Rank 1 (white's back rank)
    # Higher values = better squares for that piece

    # Pawn table: Encourage advancement, especially in center
    PAWN_TABLE = [
        [0,   0,   0,   0,   0,   0,   0,   0],   # Rank 8 (shouldn't be here)
        [50,  50,  50,  50,  50,  50,  50,  50],  # Rank 7
        [10,  10,  20,  30,  30,  20,  10,  10],  # Rank 6
        [5,   5,   10,  25,  25,  10,  5,   5],   # Rank 5
        [0,   0,   0,   20,  20,  0,   0,   0],   # Rank 4
        [5,  -5,  -10,  0,   0,  -10, -5,   5],   # Rank 3
        [5,   10,  10, -20, -20,  10,  10,  5],   # Rank 2
        [0,   0,   0,   0,   0,   0,   0,   0]    # Rank 1 (starting position)
    ]

    # Knight table: Prefer center, avoid edges
    KNIGHT_TABLE = [
        [-50, -40, -30, -30, -30, -30, -40, -50],  # Rank 8
        [-40, -20,   0,   0,   0,   0, -20, -40],  # Rank 7
        [-30,   0,  10,  15,  15,  10,   0, -30],  # Rank 6
        [-30,   5,  15,  20,  20,  15,   5, -30],  # Rank 5
        [-30,   0,  15,  20,  20,  15,   0, -30],  # Rank 4
        [-30,   5,  10,  15,  15,  10,   5, -30],  # Rank 3
        [-40, -20,   0,   5,   5,   0, -20, -40],  # Rank 2
        [-50, -40, -30, -30, -30, -30, -40, -50]   # Rank 1
    ]

    # Bishop table: Prefer center and long diagonals
    BISHOP_TABLE = [
        [-20, -10, -10, -10, -10, -10, -10, -20],  # Rank 8
        [-10,   0,   0,   0,   0,   0,   0, -10],  # Rank 7
        [-10,   0,   5,  10,  10,   5,   0, -10],  # Rank 6
        [-10,   5,   5,  10,  10,   5,   5, -10],  # Rank 5
        [-10,   0,  10,  10,  10,  10,   0, -10],  # Rank 4
        [-10,  10,  10,  10,  10,  10,  10, -10],  # Rank 3
        [-10,   5,   0,   0,   0,   0,   5, -10],  # Rank 2
        [-20, -10, -10, -10, -10, -10, -10, -20]   # Rank 1
    ]

    # Rook table: Prefer 7th rank and open files
    ROOK_TABLE = [
        [0,   0,   0,   0,   0,   0,   0,   0],    # Rank 8
        [5,  10,  10,  10,  10,  10,  10,   5],    # Rank 7 (powerful)
        [-5,  0,   0,   0,   0,   0,   0,  -5],    # Rank 6
        [-5,  0,   0,   0,   0,   0,   0,  -5],    # Rank 5
        [-5,  0,   0,   0,   0,   0,   0,  -5],    # Rank 4
        [-5,  0,   0,   0,   0,   0,   0,  -5],    # Rank 3
        [-5,  0,   0,   0,   0,   0,   0,  -5],    # Rank 2
        [0,   0,   0,   5,   5,   0,   0,   0]     # Rank 1
    ]

    # Queen table: Slight preference for center
    QUEEN_TABLE = [
        [-20, -10, -10,  -5,  -5, -10, -10, -20],  # Rank 8
        [-10,   0,   0,   0,   0,   0,   0, -10],  # Rank 7
        [-10,   0,   5,   5,   5,   5,   0, -10],  # Rank 6
        [-5,    0,   5,   5,   5,   5,   0,  -5],  # Rank 5
        [0,     0,   5,   5,   5,   5,   0,  -5],  # Rank 4
        [-10,   5,   5,   5,   5,   5,   0, -10],  # Rank 3
        [-10,   0,   5,   0,   0,   0,   0, -10],  # Rank 2
        [-20, -10, -10,  -5,  -5, -10, -10, -20]   # Rank 1
    ]

    # King middlegame table: Prefer castled position (corners)
    KING_MIDDLEGAME_TABLE = [
        [-30, -40, -40, -50, -50, -40, -40, -30],  # Rank 8
        [-30, -40, -40, -50, -50, -40, -40, -30],  # Rank 7
        [-30, -40, -40, -50, -50, -40, -40, -30],  # Rank 6
        [-30, -40, -40, -50, -50, -40, -40, -30],  # Rank 5
        [-20, -30, -30, -40, -40, -30, -30, -20],  # Rank 4
        [-10, -20, -20, -20, -20, -20, -20, -10],  # Rank 3
        [20,   20,   0,   0,   0,   0,  20,  20],  # Rank 2
        [20,   30,  10,   0,   0,  10,  30,  20]   # Rank 1 (castled position)
    ]

    def __init__(self, config=None):
        """
        Initialize the evaluator with configuration.

        Args:
            config: Dictionary with evaluation settings. If None, uses defaults.

        Configuration options:
            piece_values: Dict with piece values (e.g., {'P': 100, 'N': 320, ...})
            material_weight: Weight for material evaluation (default 1.0)
            king_safety_weight: Weight for king safety evaluation (default 0.5)
            piece_square_weight: Weight for piece-square tables (default 1.0)
            enable_material: Enable material evaluation (default True)
            enable_king_safety: Enable king safety evaluation (default True)
            enable_piece_square_tables: Enable piece-square table evaluation (default True)
        """
        if config is None:
            config = {}

        # Piece values (centipawns)
        self.piece_values = config.get('piece_values', {
            'P': 100,   # Pawn
            'N': 320,   # Knight
            'B': 330,   # Bishop
            'R': 500,   # Rook
            'Q': 900,   # Queen
            'K': 20000  # King (high value to prioritize king safety)
        })

        # Evaluation component weights
        self.material_weight = config.get('material_weight', 1.0)
        self.king_safety_weight = config.get('king_safety_weight', 0.5)
        self.piece_square_weight = config.get('piece_square_weight', 1.0)

        # Enable/disable evaluation components
        self.enable_material = config.get('enable_material', True)
        self.enable_king_safety = config.get('enable_king_safety', True)
        self.enable_piece_square_tables = config.get('enable_piece_square_tables', True)

        # Mapping from piece type to piece-square table
        self.piece_square_tables = {
            'P': self.PAWN_TABLE,
            'N': self.KNIGHT_TABLE,
            'B': self.BISHOP_TABLE,
            'R': self.ROOK_TABLE,
            'Q': self.QUEEN_TABLE,
            'K': self.KING_MIDDLEGAME_TABLE
        }

    def evaluate(self, board):
        """
        Evaluate the current board position.

        Args:
            board: Board instance to evaluate

        Returns:
            Score in centipawns (positive = white advantage, negative = black advantage)
        """
        score = 0

        # Material evaluation
        if self.enable_material:
            score += self.evaluate_material(board) * self.material_weight

        # King safety evaluation
        if self.enable_king_safety:
            score += self.evaluate_king_safety(board) * self.king_safety_weight

        # Piece-square table evaluation
        if self.enable_piece_square_tables:
            score += self.evaluate_piece_square_tables(board) * self.piece_square_weight

        # Future evaluation components can be added here:
        # if self.enable_mobility:
        #     score += self.evaluate_mobility(board) * self.mobility_weight
        # if self.enable_pawn_structure:
        #     score += self.evaluate_pawn_structure(board) * self.pawn_structure_weight

        return score

    def evaluate_material(self, board):
        """
        Evaluate material balance.
        Simply counts the value of pieces for each side.

        Args:
            board: Board instance

        Returns:
            Material score (positive = white ahead, negative = black ahead)
        """
        white_material = 0
        black_material = 0

        for row in range(8):
            for col in range(8):
                piece = board.board[row][col]
                if piece is None:
                    continue

                piece_type = piece.upper()
                piece_value = self.piece_values.get(piece_type, 0)

                if piece.isupper():  # White piece
                    white_material += piece_value
                else:  # Black piece
                    black_material += piece_value

        return white_material - black_material

    def evaluate_piece_square_tables(self, board):
        """
        Evaluate piece positioning using piece-square tables.
        Better positioned pieces get higher scores.

        Args:
            board: Board instance

        Returns:
            Piece positioning score (positive = white better positioned, negative = black better positioned)
        """
        white_position_score = 0
        black_position_score = 0

        for row in range(8):
            for col in range(8):
                piece = board.board[row][col]
                if piece is None:
                    continue

                # Get the position bonus from the piece-square table
                position_bonus = self.get_piece_square_value(piece, row, col)

                if piece.isupper():  # White piece
                    white_position_score += position_bonus
                else:  # Black piece
                    black_position_score += position_bonus

        return white_position_score - black_position_score

    def get_piece_square_value(self, piece, row, col):
        """
        Get the piece-square table value for a piece at a given position.
        Handles mirroring for black pieces (tables are from white's perspective).

        Args:
            piece: The piece character (e.g., 'P', 'p', 'N', 'n', etc.)
            row: Board row (0-7)
            col: Board column (0-7)

        Returns:
            Position bonus value from the appropriate piece-square table
        """
        piece_type = piece.upper()

        # Get the appropriate table for this piece type
        if piece_type not in self.piece_square_tables:
            return 0

        table = self.piece_square_tables[piece_type]

        # For black pieces, mirror the table vertically (flip rows)
        # White's perspective: row 0 = rank 8, row 7 = rank 1
        # Black's perspective: row 0 = rank 1, row 7 = rank 8
        if piece.islower():  # Black piece
            mirrored_row = 7 - row
            return table[mirrored_row][col]
        else:  # White piece
            return table[row][col]

    def evaluate_king_safety(self, board):
        """
        Evaluate king safety for both sides.
        Considers:
        - Pawn shield in front of king
        - King exposure (distance from corners in opening/middlegame)
        - Nearby enemy pieces (threats)

        Args:
            board: Board instance

        Returns:
            King safety score (positive = white safer, negative = black safer)
        """
        white_king_safety = self._evaluate_king_safety_for_side(board, True)
        black_king_safety = self._evaluate_king_safety_for_side(board, False)

        return white_king_safety - black_king_safety

    def _evaluate_king_safety_for_side(self, board, is_white):
        """
        Evaluate king safety for one side.

        Args:
            board: Board instance
            is_white: True for white, False for black

        Returns:
            King safety score for the given side
        """
        # Find the king
        king = 'K' if is_white else 'k'
        king_row, king_col = None, None

        for row in range(8):
            for col in range(8):
                if board.board[row][col] == king:
                    king_row, king_col = row, col
                    break
            if king_row is not None:
                break

        if king_row is None:
            # King not found (shouldn't happen)
            return -10000

        safety_score = 0

        # 1. Pawn shield evaluation
        safety_score += self._evaluate_pawn_shield(board, king_row, king_col, is_white)

        # 2. King exposure evaluation (penalize king in center in opening/middlegame)
        safety_score += self._evaluate_king_exposure(board, king_row, king_col, is_white)

        # 3. Nearby threats evaluation
        safety_score += self._evaluate_nearby_threats(board, king_row, king_col, is_white)

        return safety_score

    def _evaluate_pawn_shield(self, board, king_row, king_col, is_white):
        """
        Evaluate the pawn shield in front of the king.
        A good pawn shield protects the king from attacks.

        Args:
            board: Board instance
            king_row, king_col: King position
            is_white: True for white, False for black

        Returns:
            Pawn shield score (higher is better)
        """
        score = 0
        pawn = 'P' if is_white else 'p'

        # Direction to check (in front of king)
        direction = -1 if is_white else 1

        # Check squares in front and diagonally in front of king
        shield_positions = [
            (king_row + direction, king_col - 1),  # Front-left
            (king_row + direction, king_col),      # Front
            (king_row + direction, king_col + 1),  # Front-right
        ]

        # Check second rank in front as well
        shield_positions.extend([
            (king_row + 2 * direction, king_col - 1),  # Two squares front-left
            (king_row + 2 * direction, king_col),      # Two squares front
            (king_row + 2 * direction, king_col + 1),  # Two squares front-right
        ])

        for row, col in shield_positions:
            if 0 <= row < 8 and 0 <= col < 8:
                if board.board[row][col] == pawn:
                    # Bonus for each pawn in shield (more valuable closer to king)
                    distance_from_king = abs(row - king_row)
                    if distance_from_king == 1:
                        score += 15  # Immediate shield
                    else:
                        score += 8   # Secondary shield

        return score

    def _evaluate_king_exposure(self, board, king_row, king_col, is_white):
        """
        Evaluate king exposure based on position.
        Kings should generally stay in corners during opening/middlegame.

        Args:
            board: Board instance
            king_row, king_col: King position
            is_white: True for white, False for black

        Returns:
            Exposure penalty (negative for exposed kings)
        """
        # Check if we're in endgame (few pieces left)
        piece_count = 0
        for row in range(8):
            for col in range(8):
                if board.board[row][col] is not None:
                    piece_count += 1

        # If endgame (less than 12 pieces), king should be active (no penalty)
        if piece_count < 12:
            return 0

        # Otherwise, penalize central kings
        # King should be on back rank and near corners
        back_rank = 7 if is_white else 0

        score = 0

        # Penalize not being on back rank
        if king_row != back_rank:
            score -= 20

        # Penalize being in center files (d, e)
        if 3 <= king_col <= 4:
            score -= 15

        # Bonus for being on wing (a, b, c or f, g, h files)
        if king_col <= 2 or king_col >= 5:
            score += 10

        return score

    def _evaluate_nearby_threats(self, board, king_row, king_col, is_white):
        """
        Evaluate threats near the king.
        Penalize enemy pieces close to the king.

        Args:
            board: Board instance
            king_row, king_col: King position
            is_white: True for white, False for black

        Returns:
            Threat penalty (negative for nearby threats)
        """
        score = 0

        # Check squares around king (2-square radius)
        for row_offset in range(-2, 3):
            for col_offset in range(-2, 3):
                check_row = king_row + row_offset
                check_col = king_col + col_offset

                if not (0 <= check_row < 8 and 0 <= check_col < 8):
                    continue

                piece = board.board[check_row][check_col]
                if piece is None:
                    continue

                # Check if it's an enemy piece
                if piece.isupper() == is_white:
                    continue  # Same side, not a threat

                # Calculate threat value based on piece type and distance
                distance = max(abs(row_offset), abs(col_offset))
                piece_type = piece.upper()

                # Higher value pieces are bigger threats
                threat_value = 0
                if piece_type == 'Q':
                    threat_value = 30
                elif piece_type == 'R':
                    threat_value = 20
                elif piece_type == 'B':
                    threat_value = 15
                elif piece_type == 'N':
                    threat_value = 15
                elif piece_type == 'P':
                    threat_value = 10

                # Closer threats are worse
                if distance == 1:
                    score -= threat_value * 2
                elif distance == 2:
                    score -= threat_value

        return score

    # ========================================================================
    # TEMPLATE METHODS FOR FUTURE EVALUATION COMPONENTS
    # ========================================================================
    # Uncomment and implement these as needed:

    # def evaluate_mobility(self, board):
    #     """
    #     Evaluate piece mobility (number of legal moves available).
    #     More mobility is generally better.
    #
    #     Args:
    #         board: Board instance
    #
    #     Returns:
    #         Mobility score (positive = white more mobile, negative = black more mobile)
    #     """
    #     from move_generator import MoveGenerator
    #
    #     # Save current turn
    #     original_turn = board.white_to_move
    #
    #     # Count white's mobility
    #     board.white_to_move = True
    #     mg = MoveGenerator(board)
    #     white_moves = len(mg.generate_all_moves())
    #
    #     # Count black's mobility
    #     board.white_to_move = False
    #     black_moves = len(mg.generate_all_moves())
    #
    #     # Restore turn
    #     board.white_to_move = original_turn
    #
    #     return (white_moves - black_moves) * 2  # Each move worth 2 centipawns

    # def evaluate_pawn_structure(self, board):
    #     """
    #     Evaluate pawn structure quality.
    #     Considers: doubled pawns, isolated pawns, passed pawns, pawn chains.
    #
    #     Args:
    #         board: Board instance
    #
    #     Returns:
    #         Pawn structure score
    #     """
    #     pass  # Implement pawn structure evaluation

    # def evaluate_piece_positioning(self, board):
    #     """
    #     Evaluate piece positioning using piece-square tables.
    #     Different squares have different values for each piece type.
    #
    #     Args:
    #         board: Board instance
    #
    #     Returns:
    #         Positioning score
    #     """
    #     pass  # Implement piece-square table evaluation
