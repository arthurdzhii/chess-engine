from board import Board
from move import Move


def parse_square(square):
    """
    Parse a square in algebraic notation (e.g., 'e4') to (row, col).
    Returns (row, col) or None if invalid.
    """
    if len(square) != 2:
        return None

    file = square[0].lower()
    rank = square[1]

    if file not in 'abcdefgh' or rank not in '12345678':
        return None

    col = ord(file) - ord('a')
    row = 8 - int(rank)  # Convert rank to row index (rank 8 = row 0)

    return (row, col)


def parse_move(move_str):
    """
    Parse a move in simple algebraic notation (e.g., 'e2e4', 'e7e8q').
    Returns a Move object or None if invalid.
    """
    move_str = move_str.lower().strip()

    # Handle castling
    if move_str in ['o-o', '0-0']:  # Kingside
        return 'kingside-castle'
    elif move_str in ['o-o-o', '0-0-0']:  # Queenside
        return 'queenside-castle'

    # Parse regular move (e.g., 'e2e4' or 'e7e8q')
    if len(move_str) < 4:
        return None

    start_square = move_str[0:2]
    end_square = move_str[2:4]

    start_pos = parse_square(start_square)
    end_pos = parse_square(end_square)

    if start_pos is None or end_pos is None:
        return None

    move = Move(start_pos[0], start_pos[1], end_pos[0], end_pos[1])

    # Check for promotion
    if len(move_str) == 5:
        promotion_piece = move_str[4].upper()
        if promotion_piece in 'QRBN':
            move.is_promotion = True
            move.promotion_piece = promotion_piece
        else:
            return None

    return move


def make_castling_move(board, side):
    """Create and return a castling move."""
    if board.white_to_move:
        row = 7
        king_col = 4
    else:
        row = 0
        king_col = 4

    if side == 'kingside-castle':
        move = Move(row, king_col, row, 6)
        move.is_castling = True
    else:  # queenside-castle
        move = Move(row, king_col, row, 2)
        move.is_castling = True

    return move


def main():
    """Interactive chess testing."""
    board = Board()

    print("=== Interactive Chess Engine Test ===")
    print("\nCommands:")
    print("  - Enter moves like: e2e4, d7d5, e7e8q (promotion)")
    print("  - Castling: o-o (kingside) or o-o-o (queenside)")
    print("  - Type 'undo' to unmake last move")
    print("  - Type 'quit' or 'exit' to quit")
    print("  - Type 'help' for this message\n")

    board.display()

    while True:
        try:
            user_input = input("Enter move: ").strip().lower()

            if user_input in ['quit', 'exit', 'q']:
                print("Thanks for testing!")
                break

            elif user_input == 'help':
                print("\nCommands:")
                print("  - Enter moves like: e2e4, d7d5, e7e8q (promotion)")
                print("  - Castling: o-o (kingside) or o-o-o (queenside)")
                print("  - Type 'undo' to unmake last move")
                print("  - Type 'quit' or 'exit' to quit\n")
                continue

            elif user_input == 'undo':
                if board.move_history:
                    board.unmake_move()
                    print("\nMove undone!")
                    board.display()
                else:
                    print("No moves to undo!\n")
                continue

            # Parse and make move
            move = parse_move(user_input)

            if move is None:
                print("Invalid move format! Use format like: e2e4, d7d5, e7e8q\n")
                continue

            # Handle castling
            if isinstance(move, str) and 'castle' in move:
                move = make_castling_move(board, move)

            # Make the move
            board.make_move(move)
            print(f"\nMove made: {move}")
            board.display()

        except KeyboardInterrupt:
            print("\n\nThanks for testing!")
            break
        except Exception as e:
            print(f"Error: {e}")
            print("Try again or type 'help' for instructions.\n")


if __name__ == "__main__":
    main()
