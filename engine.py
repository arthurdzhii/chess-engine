from evaluator import Evaluator
from move_generator import MoveGenerator


class Engine:
    """
    Chess engine that uses minimax search with alpha-beta pruning
    to find the best move in a given position.
    """

    def __init__(self, evaluator=None, move_generator_class=MoveGenerator, search_depth=4):
        """
        Initialize the chess engine.

        Args:
            evaluator: Evaluator instance (if None, creates default)
            move_generator_class: MoveGenerator class to use
            search_depth: How many moves ahead to search (default 4)
        """
        self.evaluator = evaluator if evaluator is not None else Evaluator()
        self.move_generator_class = move_generator_class
        self.search_depth = search_depth

        # Statistics for analysis
        self.nodes_searched = 0
        self.pruned_branches = 0

    def find_best_move(self, board):
        """
        Find the best move for the current position using minimax search
        with alpha-beta pruning.

        Args:
            board: Board instance representing current position

        Returns:
            Move object representing the best move found
        """
        # Reset statistics
        self.nodes_searched = 0
        self.pruned_branches = 0

        mg = self.move_generator_class(board)
        legal_moves = mg.generate_legal_moves()

        if not legal_moves:
            return None  # No legal moves available

        best_move = None
        best_score = float('-inf') if board.white_to_move else float('inf')

        # Alpha-beta initial values
        alpha = float('-inf')
        beta = float('inf')

        # Search each legal move
        for move in legal_moves:
            # Make the move
            board.make_move(move)

            # Recursively search this position
            # After making a move, it's the opponent's turn, so flip is_maximizing
            score = self._minimax(
                board,
                depth=self.search_depth - 1,
                alpha=alpha,
                beta=beta,
                is_maximizing=board.white_to_move
            )

            # Unmake the move
            board.unmake_move()

            # Update best move based on whose turn it is
            if board.white_to_move:
                # White wants to maximize score
                if score > best_score:
                    best_score = score
                    best_move = move
                alpha = max(alpha, best_score)
            else:
                # Black wants to minimize score
                if score < best_score:
                    best_score = score
                    best_move = move
                beta = min(beta, best_score)

        return best_move

    def _minimax(self, board, depth, alpha, beta, is_maximizing):
        """
        Minimax algorithm with alpha-beta pruning.

        The algorithm works by:
        1. At leaf nodes (depth=0 or game over), evaluate the position
        2. At max nodes (white's turn), choose the move with highest score
        3. At min nodes (black's turn), choose the move with lowest score
        4. Alpha-beta pruning cuts off branches that can't affect the final result

        Alpha-beta pruning explanation:
        - Alpha: Best score maximizer can guarantee (lower bound)
        - Beta: Best score minimizer can guarantee (upper bound)
        - If beta <= alpha, the opponent would never allow this position,
          so we can prune (stop searching) this branch

        Args:
            board: Current board position
            depth: Remaining search depth
            alpha: Best score for maximizer (white) so far
            beta: Best score for minimizer (black) so far
            is_maximizing: True if current player is maximizing (white)

        Returns:
            Best score achievable from this position
        """
        self.nodes_searched += 1

        # Base case: reached search depth limit or game over
        if depth == 0:
            return self.evaluator.evaluate(board)

        mg = self.move_generator_class(board)
        legal_moves = mg.generate_legal_moves()

        # Check for game over (checkmate or stalemate)
        if not legal_moves:
            if mg.is_in_check():
                # Checkmate: return a very bad score for the losing side
                # The score is adjusted by depth to prefer quicker checkmates
                if is_maximizing:
                    return -100000 + depth  # White is mated (bad for white)
                else:
                    return 100000 - depth   # Black is mated (good for white)
            else:
                # Stalemate: return draw score
                return 0

        if is_maximizing:
            # Maximizing player (White) - wants highest score
            max_score = float('-inf')

            for move in legal_moves:
                board.make_move(move)

                # Recursively evaluate this position
                # After making a move, it's opponent's turn (minimizing)
                score = self._minimax(board, depth - 1, alpha, beta, False)

                board.unmake_move()

                max_score = max(max_score, score)

                # Alpha-beta pruning: update alpha
                alpha = max(alpha, score)

                # Beta cutoff: if our score is >= beta, the minimizing player
                # would have chosen a different move earlier to avoid this position
                if beta <= alpha:
                    self.pruned_branches += 1
                    break  # Prune remaining moves

            return max_score

        else:
            # Minimizing player (Black) - wants lowest score
            min_score = float('inf')

            for move in legal_moves:
                board.make_move(move)

                # Recursively evaluate this position
                # After making a move, it's opponent's turn (maximizing)
                score = self._minimax(board, depth - 1, alpha, beta, True)

                board.unmake_move()

                min_score = min(min_score, score)

                # Alpha-beta pruning: update beta
                beta = min(beta, score)

                # Alpha cutoff: if our score is <= alpha, the maximizing player
                # would have chosen a different move earlier to avoid this position
                if beta <= alpha:
                    self.pruned_branches += 1
                    break  # Prune remaining moves

            return min_score

    def get_search_stats(self):
        """
        Get statistics from the last search.

        Returns:
            Dictionary with search statistics
        """
        return {
            'nodes_searched': self.nodes_searched,
            'pruned_branches': self.pruned_branches
        }

    def set_search_depth(self, depth):
        """
        Set the search depth.

        Args:
            depth: Number of moves to search ahead
        """
        self.search_depth = depth
