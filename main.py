from board import Board
from move_generator import MoveGenerator
from engine import Engine
from evaluator import Evaluator


def parse_move_input(input_str, legal_moves):
    """
    Parse user input and return the corresponding legal move.

    Args:
        input_str: User input string (e.g., "e2e4", "o-o", "e7e8q")
        legal_moves: List of legal moves

    Returns:
        Move object if valid, None otherwise
    """
    input_str = input_str.lower().strip()

    # Handle castling notation
    if input_str in ["o-o", "0-0"]:
        # Find kingside castling move
        for move in legal_moves:
            if move.is_castling and move.end_col > move.start_col:
                return move
        return None

    elif input_str in ["o-o-o", "0-0-0"]:
        # Find queenside castling move
        for move in legal_moves:
            if move.is_castling and move.end_col < move.start_col:
                return move
        return None

    # Handle regular moves (e.g., "e2e4" or "e7e8q")
    if len(input_str) < 4:
        return None

    try:
        start_file = ord(input_str[0]) - ord('a')
        start_rank = 8 - int(input_str[1])
        end_file = ord(input_str[2]) - ord('a')
        end_rank = 8 - int(input_str[3])

        # Check for promotion piece
        promotion_piece = None
        if len(input_str) >= 5:
            promotion_piece = input_str[4].upper()

        # Find matching legal move
        for move in legal_moves:
            if (move.start_row == start_rank and
                move.start_col == start_file and
                move.end_row == end_rank and
                move.end_col == end_file):

                # Check promotion piece matches if applicable
                if move.is_promotion:
                    if promotion_piece and move.promotion_piece == promotion_piece:
                        return move
                else:
                    return move

        return None

    except (ValueError, IndexError):
        return None




def is_checkmate(mg):
    """Check if the current position is checkmate."""
    legal_moves = mg.generate_legal_moves()
    return len(legal_moves) == 0 and mg.is_in_check()


def is_stalemate(mg):
    """Check if the current position is stalemate."""
    legal_moves = mg.generate_legal_moves()
    return len(legal_moves) == 0 and not mg.is_in_check()


def main():
    """
    Main game loop - play chess against the engine.
    """
    print("\n" + "=" * 60)
    print(" " * 15 + "CHESS ENGINE - PLAY MODE")
    print("=" * 60)
    print("\nYou play as WHITE, engine plays as BLACK")
    print("\nCommands:")
    print("  - Enter moves in format: e2e4, g1f3, etc.")
    print("  - Castling: o-o (kingside) or o-o-o (queenside)")
    print("  - Promotion: e7e8q (move + piece: q/r/b/n)")
    print("  - 'moves' - show all legal moves")
    print("  - 'undo' - undo last move (yours and engine's)")
    print("  - 'quit' - exit game")
    print("=" * 60 + "\n")

    board = Board()
    mg = MoveGenerator(board)

    # Initialize the engine with evaluator
    evaluator = Evaluator()
    engine = Engine(evaluator, search_depth=4)
    print("Engine initialized (search depth: 4)\n")

    board.display()

    while True:
        # Generate legal moves for current player
        legal_moves = mg.generate_legal_moves()

        # Check for game over
        if len(legal_moves) == 0:
            if mg.is_in_check():
                if board.white_to_move:
                    print("CHECKMATE! Black wins!")
                else:
                    print("CHECKMATE! White wins!")
            else:
                print("STALEMATE! Draw.")
            break

        # Check for draw by 50-move rule
        if board.halfmove_clock >= 100:
            print("DRAW by 50-move rule!")
            break

        if board.white_to_move:
            # Human's turn (White)
            if mg.is_in_check(True):
                print(">>> WHITE IS IN CHECK! <<<")

            print(f"\nYour turn (White) - Move {board.fullmove_number}")
            print(f"Legal moves available: {len(legal_moves)}")

            while True:
                user_input = input("Enter move: ").strip().lower()

                if user_input == 'quit':
                    print("Thanks for playing!")
                    return

                elif user_input == 'undo':
                    if len(board.move_history) >= 2:
                        board.unmake_move()  # Undo engine's move
                        board.unmake_move()  # Undo your move
                        print("Undone last 2 moves (yours and engine's)")
                        board.display()
                        break
                    elif len(board.move_history) == 1:
                        board.unmake_move()
                        print("Undone your last move")
                        board.display()
                        break
                    else:
                        print("No moves to undo!")
                        continue

                elif user_input == 'moves':
                    print("\nLegal moves:")
                    for i, move in enumerate(legal_moves, 1):
                        piece = board.board[move.start_row][move.start_col]
                        print(f"  {i}. {move} ({piece})", end="")
                        if (i % 5 == 0):
                            print()
                        else:
                            print(", ", end="")
                    print("\n")
                    continue

                else:
                    # Try to parse the move
                    move = parse_move_input(user_input, legal_moves)

                    if move is None:
                        print("Invalid move! Try again (or type 'moves' to see legal moves)")
                        continue

                    # Make the move
                    board.make_move(move)
                    print(f"\nYou played: {move}")
                    board.display()
                    break

        else:
            # Engine's turn (Black)
            if mg.is_in_check(False):
                print(">>> BLACK IS IN CHECK! <<<")

            print(f"\nEngine thinking (Black) - Move {board.fullmove_number}...")

            # Use the minimax engine to find the best move
            engine_move = engine.find_best_move(board)

            if engine_move is None:
                print("Engine has no legal moves!")
                break

            # Display search statistics
            stats = engine.get_search_stats()
            print(f"[Nodes: {stats['nodes_searched']}, Pruned: {stats['pruned_branches']}]")

            board.make_move(engine_move)
            print(f"Engine played: {engine_move}")
            board.display()

    print("\nGame Over!")
    print("=" * 60)


if __name__ == "__main__":
    main()
