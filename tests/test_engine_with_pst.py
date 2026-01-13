"""
Quick test to see how the engine plays with piece-square tables enabled.
Compare engine with PST vs without PST.
"""
from board import Board
from move_generator import MoveGenerator
from engine import Engine
from evaluator import Evaluator

def test_opening_moves():
    """Test that the engine makes sensible opening moves with piece-square tables."""
    print("=== Testing Engine Opening Moves ===\n")

    board = Board()

    # Engine WITH piece-square tables
    print("Engine WITH piece-square tables:")
    evaluator_with_pst = Evaluator()
    engine_with = Engine(evaluator_with_pst, search_depth=3)

    best_move_with = engine_with.find_best_move(board)
    print(f"Best move: {best_move_with}")
    print(f"Evaluation: {evaluator_with_pst.evaluate(board)}")

    # Engine WITHOUT piece-square tables
    print("\nEngine WITHOUT piece-square tables:")
    evaluator_without_pst = Evaluator({'enable_piece_square_tables': False})
    engine_without = Engine(evaluator_without_pst, search_depth=3)

    best_move_without = engine_without.find_best_move(board)
    print(f"Best move: {best_move_without}")
    print(f"Evaluation: {evaluator_without_pst.evaluate(board)}")

    print("\nNote: Both should prefer central pawn moves (e2-e4 or d2-d4)")
    print("The engine with PST should be more likely to develop pieces to good squares.")

def test_knight_development():
    """Test that engine develops knights to center squares."""
    print("\n=== Testing Knight Development ===\n")

    # Position after 1. e4
    board = Board()
    board.board[6][4] = None  # Remove pawn from e2
    board.board[4][4] = 'P'   # Place pawn on e4
    board.white_to_move = False

    evaluator = Evaluator()
    engine = Engine(evaluator, search_depth=3)

    print("Position after 1. e4, Black to move")
    best_move = engine.find_best_move(board)
    print(f"Black's best move: {best_move}")
    print("Expected: Develop knight or play central pawn move")

if __name__ == "__main__":
    print("Testing Engine with Piece-Square Tables\n")
    print("=" * 50)
    test_opening_moves()
    test_knight_development()
    print("\n" + "=" * 50)
    print("Tests completed!")
