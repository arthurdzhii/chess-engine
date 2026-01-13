"""
Test script to verify piece-square table evaluation is working correctly.
"""
from board import Board
from evaluator import Evaluator

def test_knight_centralization():
    """Test that knights prefer center squares over edge squares."""
    print("=== Test 1: Knight Centralization ===")

    # Knight on edge (a1)
    board_edge = Board()
    board_edge.board = [[None for _ in range(8)] for _ in range(8)]
    board_edge.board[7][0] = 'N'  # White knight on a1 (edge)
    board_edge.board[0][0] = 'k'  # Black king
    board_edge.board[7][7] = 'K'  # White king

    # Knight in center (d4)
    board_center = Board()
    board_center.board = [[None for _ in range(8)] for _ in range(8)]
    board_center.board[4][3] = 'N'  # White knight on d4 (center)
    board_center.board[0][0] = 'k'  # Black king
    board_center.board[7][7] = 'K'  # White king

    evaluator = Evaluator()

    # Disable material and king safety to isolate piece-square table effect
    evaluator.enable_material = False
    evaluator.enable_king_safety = False

    score_edge = evaluator.evaluate(board_edge)
    score_center = evaluator.evaluate(board_center)

    print(f"Knight on a1 (edge): {score_edge}")
    print(f"Knight on d4 (center): {score_center}")
    print(f"Center advantage: {score_center - score_edge}")
    print(f"[PASS] Knights prefer center: {score_center > score_edge}\n")

def test_pawn_advancement():
    """Test that pawns want to advance."""
    print("=== Test 2: Pawn Advancement ===")

    # Pawn on 2nd rank
    board_back = Board()
    board_back.board = [[None for _ in range(8)] for _ in range(8)]
    board_back.board[6][3] = 'P'  # White pawn on d2
    board_back.board[0][0] = 'k'  # Black king
    board_back.board[7][7] = 'K'  # White king

    # Pawn on 7th rank
    board_advanced = Board()
    board_advanced.board = [[None for _ in range(8)] for _ in range(8)]
    board_advanced.board[1][3] = 'P'  # White pawn on d7
    board_advanced.board[0][0] = 'k'  # Black king
    board_advanced.board[7][7] = 'K'  # White king

    evaluator = Evaluator()
    evaluator.enable_material = False
    evaluator.enable_king_safety = False

    score_back = evaluator.evaluate(board_back)
    score_advanced = evaluator.evaluate(board_advanced)

    print(f"Pawn on d2: {score_back}")
    print(f"Pawn on d7: {score_advanced}")
    print(f"Advancement bonus: {score_advanced - score_back}")
    print(f"[PASS] Pawns want to advance: {score_advanced > score_back}\n")

def test_king_castling_preference():
    """Test that king prefers castled position in middlegame."""
    print("=== Test 3: King Castling Preference ===")

    # King in center (e1)
    board_center = Board()
    board_center.board = [[None for _ in range(8)] for _ in range(8)]
    board_center.board[7][4] = 'K'  # White king on e1 (center)
    board_center.board[0][4] = 'k'  # Black king

    # King castled kingside (g1)
    board_castled = Board()
    board_castled.board = [[None for _ in range(8)] for _ in range(8)]
    board_castled.board[7][6] = 'K'  # White king on g1 (castled)
    board_castled.board[0][4] = 'k'  # Black king

    evaluator = Evaluator()
    evaluator.enable_material = False
    evaluator.enable_king_safety = False

    score_center = evaluator.evaluate(board_center)
    score_castled = evaluator.evaluate(board_castled)

    print(f"King on e1 (center): {score_center}")
    print(f"King on g1 (castled): {score_castled}")
    print(f"Castling bonus: {score_castled - score_center}")
    print(f"[PASS] King prefers castled position: {score_castled > score_center}\n")

def test_black_mirroring():
    """Test that black pieces use mirrored tables correctly."""
    print("=== Test 4: Black Piece Mirroring ===")

    # White knight on d4 (should be good for white)
    board_white = Board()
    board_white.board = [[None for _ in range(8)] for _ in range(8)]
    board_white.board[4][3] = 'N'  # White knight on d4
    board_white.board[0][0] = 'k'  # Black king
    board_white.board[7][7] = 'K'  # White king

    # Black knight on d5 (mirrored position, should be good for black)
    board_black = Board()
    board_black.board = [[None for _ in range(8)] for _ in range(8)]
    board_black.board[3][3] = 'n'  # Black knight on d5
    board_black.board[0][0] = 'k'  # Black king
    board_black.board[7][7] = 'K'  # White king

    evaluator = Evaluator()
    evaluator.enable_material = False
    evaluator.enable_king_safety = False

    score_white = evaluator.evaluate(board_white)
    score_black = evaluator.evaluate(board_black)

    print(f"White knight on d4: {score_white}")
    print(f"Black knight on d5 (mirrored): {score_black}")
    print(f"Mirrored positions should have opposite signs")
    print(f"[PASS] Mirroring works correctly: {score_white > 0 and score_black < 0}\n")

def test_combined_evaluation():
    """Test combined evaluation with material, king safety, and piece-square tables."""
    print("=== Test 5: Combined Evaluation ===")

    board = Board()  # Starting position

    evaluator = Evaluator()

    # Full evaluation
    full_score = evaluator.evaluate(board)

    # Only material
    evaluator_material = Evaluator({'enable_king_safety': False, 'enable_piece_square_tables': False})
    material_score = evaluator_material.evaluate(board)

    # Only piece-square tables
    evaluator_pst = Evaluator({'enable_material': False, 'enable_king_safety': False})
    pst_score = evaluator_pst.evaluate(board)

    print(f"Starting position evaluation:")
    print(f"  Material only: {material_score}")
    print(f"  Piece-square tables only: {pst_score}")
    print(f"  Full evaluation: {full_score}")
    print(f"  Starting position should be roughly equal: {abs(full_score) < 100}\n")

if __name__ == "__main__":
    print("Testing Piece-Square Table Implementation\n")
    test_knight_centralization()
    test_pawn_advancement()
    test_king_castling_preference()
    test_black_mirroring()
    test_combined_evaluation()
    print("All tests completed!")
