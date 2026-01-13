"""
Test script to observe engine behavior and debug minimax logic
"""
from board import Board
from move_generator import MoveGenerator
from engine import Engine
from evaluator import Evaluator
from move import Move


def make_move_helper(board, from_square, to_square):
    """Helper to make a move using algebraic notation."""
    # Parse notation like "e2" to row, col
    start_col = ord(from_square[0]) - ord('a')
    start_row = 8 - int(from_square[1])
    end_col = ord(to_square[0]) - ord('a')
    end_row = 8 - int(to_square[1])

    # Find the legal move that matches
    mg = MoveGenerator(board)
    legal_moves = mg.generate_legal_moves()

    for move in legal_moves:
        if (move.start_row == start_row and move.start_col == start_col and
            move.end_row == end_row and move.end_col == end_col):
            board.make_move(move)
            return True

    print(f"ERROR: Move {from_square}{to_square} not found in legal moves!")
    return False


def test_simple_capture():
    """Test if engine sees simple captures."""
    print("\n" + "="*60)
    print("TEST 1: Simple Capture Opportunity")
    print("="*60)

    board = Board()

    # Set up a position where Black can capture a free pawn
    # White pawn on e4, Black queen can capture it
    make_move_helper(board, "e2", "e4")  # White pawn to e4
    make_move_helper(board, "d7", "d5")  # Black pawn
    make_move_helper(board, "g1", "f3")  # White knight

    # Now it's Black's turn
    # Black should want to capture on e4 with the pawn
    print("\nCurrent position:")
    board.display()

    evaluator = Evaluator()
    engine = Engine(evaluator, search_depth=3)

    # Evaluate current position
    score = evaluator.evaluate(board)
    print(f"\nCurrent evaluation: {score} (negative = Black ahead)")

    # Check what move the engine picks
    print("\nEngine searching for best move...")
    best_move = engine.find_best_move(board)

    print(f"Engine chose: {best_move}")
    print(f"Nodes searched: {engine.nodes_searched}")

    # Test a few candidate moves manually
    mg = MoveGenerator(board)
    legal_moves = mg.generate_legal_moves()

    print(f"\nTesting evaluation after different moves:")
    for move in legal_moves[:5]:  # Test first 5 moves
        board.make_move(move)
        eval_after = evaluator.evaluate(board)
        board.unmake_move()
        print(f"  {move}: eval = {eval_after}")


def test_material_preference():
    """Test if engine prefers gaining material."""
    print("\n" + "="*60)
    print("TEST 2: Material Preference")
    print("="*60)

    board = Board()

    # Set up a position where Black can take a free queen
    # Move white queen to dangerous spot
    make_move_helper(board, "e2", "e4")
    make_move_helper(board, "e7", "e5")
    make_move_helper(board, "d1", "h5")  # Queen moves forward dangerously

    # Now it's Black's turn - should Black take the queen or develop?
    print("\nCurrent position (White queen on h5, vulnerable):")
    board.display()

    evaluator = Evaluator()

    # Test: what does evaluation think of this position?
    current_eval = evaluator.evaluate(board)
    print(f"\nCurrent evaluation: {current_eval}")

    # What if Black takes with g6 pawn? (simulated)
    print("\nTesting different Black moves:")
    mg = MoveGenerator(board)
    legal_moves = mg.generate_legal_moves()

    for move in legal_moves[:8]:
        board.make_move(move)
        eval_after = evaluator.evaluate(board)
        board.unmake_move()
        print(f"  {move}: eval after = {eval_after}")

    engine = Engine(evaluator, search_depth=3)
    print("\nWhat move does engine choose?")
    best_move = engine.find_best_move(board)
    print(f"Engine chose: {best_move}")


def test_minimax_direction():
    """Test if minimax is maximizing/minimizing correctly."""
    print("\n" + "="*60)
    print("TEST 3: Minimax Direction Test")
    print("="*60)

    # Start from initial position
    board = Board()

    # Make one move so it's Black's turn
    make_move_helper(board, "e2", "e4")

    print("\nPosition after 1.e4 (Black to move):")
    board.display()

    evaluator = Evaluator()
    engine = Engine(evaluator, search_depth=2)

    # Check whose turn it is
    print(f"\nWhite to move: {board.white_to_move}")
    print(f"Should be Black's turn: {not board.white_to_move}")

    # Get legal moves and evaluate them
    mg = MoveGenerator(board)
    legal_moves = mg.generate_legal_moves()

    print(f"\nEvaluating Black's options (Black should want NEGATIVE scores):")

    scored_moves = []
    for move in legal_moves:
        board.make_move(move)

        # After Black moves, evaluate from White's perspective
        score = evaluator.evaluate(board)

        board.unmake_move()
        scored_moves.append((move, score))

    # Sort by score
    scored_moves.sort(key=lambda x: x[1])

    print("\nMoves sorted by evaluation (best for Black at top if working correctly):")
    for i, (move, score) in enumerate(scored_moves[:10]):
        print(f"  {i+1}. {move}: {score}")

    # What does engine choose?
    best_move = engine.find_best_move(board)
    print(f"\nEngine chose: {best_move}")

    # Find the score for that move
    for move, score in scored_moves:
        if str(move) == str(best_move):
            print(f"That move has evaluation: {score}")
            break


def main():
    """Run all tests."""
    print("\n" + "="*70)
    print(" "*20 + "ENGINE BEHAVIOR TESTS")
    print("="*70)

    test_minimax_direction()
    test_simple_capture()
    test_material_preference()

    print("\n" + "="*70)
    print("TESTS COMPLETED")
    print("="*70)


if __name__ == "__main__":
    main()
