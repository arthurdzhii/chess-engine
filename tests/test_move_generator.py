from board import Board
from move_generator import MoveGenerator


def test_initial_position():
    """Test move generation from the starting position."""
    print("=" * 60)
    print("TEST 1: Initial Position")
    print("=" * 60)

    board = Board()
    board.display()

    mg = MoveGenerator(board)
    legal_moves = mg.generate_legal_moves()

    print(f"Total legal moves for White: {len(legal_moves)}")
    print("\nMoves by piece:")

    # Group moves by starting square
    moves_by_square = {}
    for move in legal_moves:
        files = 'abcdefgh'
        ranks = '87654321'
        start_square = files[move.start_col] + ranks[move.start_row]

        if start_square not in moves_by_square:
            moves_by_square[start_square] = []
        moves_by_square[start_square].append(str(move))

    for square in sorted(moves_by_square.keys()):
        piece = board.board[8 - int(square[1])][ord(square[0]) - ord('a')]
        print(f"  {square} ({piece}): {', '.join(moves_by_square[square])}")

    print()


def test_middle_game_position():
    """Test move generation from a middle game position."""
    print("=" * 60)
    print("TEST 2: Middle Game Position")
    print("=" * 60)

    board = Board()
    mg = MoveGenerator(board)

    # Set up a middle game position
    # Clear some pieces and make some moves
    from move import Move

    # 1. e4
    board.make_move(Move(6, 4, 4, 4))
    # 1... e5
    board.make_move(Move(1, 4, 3, 4))
    # 2. Nf3
    board.make_move(Move(7, 6, 5, 5))
    # 2... Nc6
    board.make_move(Move(0, 1, 2, 2))
    # 3. Bb5
    board.make_move(Move(7, 5, 4, 1))

    board.display()

    legal_moves = mg.generate_legal_moves()
    print(f"Total legal moves for Black: {len(legal_moves)}")
    print(f"Moves: {', '.join(str(m) for m in legal_moves[:20])}")
    if len(legal_moves) > 20:
        print(f"... and {len(legal_moves) - 20} more")
    print()


def test_check_detection():
    """Test that moves leaving king in check are filtered out."""
    print("=" * 60)
    print("TEST 3: Check Detection")
    print("=" * 60)

    board = Board()

    # Create a position where white is in check
    # Clear the board manually
    for row in range(8):
        for col in range(8):
            board.board[row][col] = None

    # Set up: White king on e1, Black rook on e8
    board.board[7][4] = 'K'  # White king on e1
    board.board[0][4] = 'r'  # Black rook on e8
    board.board[6][3] = 'P'  # White pawn on d2

    board.white_to_move = True

    board.display()

    mg = MoveGenerator(board)

    # Check if white is in check
    print(f"White in check: {mg.is_in_check(True)}")

    legal_moves = mg.generate_legal_moves()
    print(f"Legal moves for White (must deal with check): {len(legal_moves)}")
    print(f"Moves: {', '.join(str(m) for m in legal_moves)}")
    print()


def test_castling():
    """Test castling move generation."""
    print("=" * 60)
    print("TEST 4: Castling")
    print("=" * 60)

    board = Board()

    # Clear pieces between king and rooks
    board.board[7][1] = None  # Clear b1
    board.board[7][2] = None  # Clear c1
    board.board[7][3] = None  # Clear d1
    board.board[7][5] = None  # Clear f1
    board.board[7][6] = None  # Clear g1

    board.display()

    mg = MoveGenerator(board)
    legal_moves = mg.generate_legal_moves()

    print(f"Total legal moves for White: {len(legal_moves)}")

    # Find castling moves
    castling_moves = [m for m in legal_moves if m.is_castling]
    print(f"\nCastling moves available: {len(castling_moves)}")
    for move in castling_moves:
        print(f"  {move}")
    print()


def test_pawn_promotions():
    """Test pawn promotion move generation."""
    print("=" * 60)
    print("TEST 5: Pawn Promotions")
    print("=" * 60)

    board = Board()

    # Clear the board
    for row in range(8):
        for col in range(8):
            board.board[row][col] = None

    # Set up: White pawn on a7 (about to promote)
    board.board[1][0] = 'P'  # White pawn on a7
    board.board[7][4] = 'K'  # White king on e1
    board.board[0][4] = 'k'  # Black king on e8

    board.white_to_move = True

    board.display()

    mg = MoveGenerator(board)
    legal_moves = mg.generate_legal_moves()

    print(f"Total legal moves for White: {len(legal_moves)}")

    # Find promotion moves
    promotion_moves = [m for m in legal_moves if m.is_promotion]
    print(f"\nPromotion moves: {len(promotion_moves)}")
    for move in promotion_moves:
        print(f"  {move}")
    print()


def test_en_passant():
    """Test en passant move generation."""
    print("=" * 60)
    print("TEST 6: En Passant")
    print("=" * 60)

    board = Board()
    from move import Move

    # Set up en passant position
    # 1. e4
    board.make_move(Move(6, 4, 4, 4))
    # 1... Nf6
    board.make_move(Move(0, 6, 2, 5))
    # 2. e5
    board.make_move(Move(4, 4, 3, 4))
    # 2... d5 (double pawn push, sets en passant square)
    board.make_move(Move(1, 3, 3, 3))

    board.display()
    print(f"En passant square: {board.en_passant_square}")

    mg = MoveGenerator(board)
    legal_moves = mg.generate_legal_moves()

    print(f"\nTotal legal moves for White: {len(legal_moves)}")

    # Find en passant moves
    en_passant_moves = [m for m in legal_moves if m.is_en_passant]
    print(f"En passant moves: {len(en_passant_moves)}")
    for move in en_passant_moves:
        print(f"  {move}")
    print()


def test_checkmate():
    """Test a checkmate position (should have 0 legal moves)."""
    print("=" * 60)
    print("TEST 7: Checkmate Position (Fool's Mate)")
    print("=" * 60)

    board = Board()
    from move import Move

    # Set up fool's mate
    # 1. f3
    board.make_move(Move(6, 5, 5, 5))
    # 1... e5
    board.make_move(Move(1, 4, 3, 4))
    # 2. g4
    board.make_move(Move(6, 6, 4, 6))
    # 2... Qh4# (checkmate)
    board.make_move(Move(0, 3, 4, 7))

    board.display()

    mg = MoveGenerator(board)

    print(f"White in check: {mg.is_in_check(True)}")

    legal_moves = mg.generate_legal_moves()
    print(f"Legal moves for White: {len(legal_moves)}")

    if len(legal_moves) == 0:
        print("CHECKMATE! No legal moves available.")
    print()


def main():
    """Run all tests."""
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 15 + "MOVE GENERATOR TESTS" + " " * 23 + "║")
    print("╚" + "═" * 58 + "╝")
    print()

    test_initial_position()
    test_middle_game_position()
    test_check_detection()
    test_castling()
    test_pawn_promotions()
    test_en_passant()
    test_checkmate()

    print("=" * 60)
    print("ALL TESTS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
