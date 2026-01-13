# Chess Engine GUI

A graphical interface for playing against the chess engine using Pygame.

## Running the GUI

```bash
python chess_gui.py
```

## How to Play

### Making Moves
1. **Click on a piece** (white pieces only - you play as White)
2. The piece will be highlighted in green
3. Legal move squares will show green dots
4. **Click on a destination square** to make the move
5. The AI (Black) will automatically respond after a short delay

### Controls
- **Left Click**: Select piece and make moves
- **U Key**: Undo the last two moves (yours and the AI's)
- **R Key**: Reset the game to starting position
- **X Button**: Close the window to exit

## GUI Features

### Board Display
- Classic wooden chess board appearance
- Light squares: Beige
- Dark squares: Brown
- Last move highlighted in yellow
- Selected piece highlighted in green
- Legal moves shown as green dots

### Information Panel (Right Side)
Shows real-time game information:

1. **Current Turn**: Displays whose turn it is
   - "AI Thinking..." appears when the engine is calculating

2. **Position Evaluation**: Numeric score
   - Positive values = White (you) is winning
   - Negative values = Black (AI) is winning
   - Values shown in centipawns (100 = 1 pawn advantage)

3. **Evaluation Bar**: Visual representation
   - White bar = White advantage
   - Dark bar = Black advantage
   - Middle = Equal position

4. **Engine Statistics** (after AI moves):
   - Nodes: Number of positions searched
   - Pruned: Number of branches pruned (efficiency indicator)

5. **Move History**: Last 10 moves displayed

6. **Game Over Message**: Shows checkmate or stalemate results

## Understanding the Engine

### Search Depth
The engine searches **4 moves ahead** (4 plies) by default:
- Typical search: 5,000-15,000 positions per move
- Alpha-beta pruning reduces search by 80-90%
- Deeper search = stronger play but slower

### Evaluation
The engine evaluates positions based on:
- **Material**: Piece values (Queen=9, Rook=5, etc.)
- **King Safety**: Pawn shield, king position, nearby threats
- Positive score = White advantage
- Negative score = Black advantage

### Playing Strength
With depth 4, the engine plays at approximately:
- Beginner to intermediate club level
- Can see 2 full moves ahead
- Makes tactical captures and threats
- May miss complex long-term strategies

## Tips for Playing

1. **The engine is now fixed!** It correctly tries to minimize your advantage as Black
2. **Look for tactics**: The engine will capture hanging pieces
3. **Watch the evaluation**: Sudden changes indicate mistakes or tactical shots
4. **Check move history**: Review what moves were played
5. **Use undo freely**: Experiment with different moves

## Technical Details

### Dependencies
- **pygame-ce 2.5.6+**: Used instead of pygame for Python 3.14 compatibility
- All other modules from the chess engine (board, move_generator, engine, evaluator)

### Architecture
- **Main Thread**: Handles UI rendering and user input (60 FPS)
- **Worker Thread**: Engine calculations run separately to prevent UI freezing
- **Thread Safety**: Move execution happens on main thread only

### Unicode Chess Pieces
The GUI uses Unicode symbols for chess pieces:
- White: ♔ ♕ ♖ ♗ ♘ ♙
- Black: ♚ ♛ ♜ ♝ ♞ ♟

These render cleanly on all platforms without needing external image files.

## Customization

You can edit [chess_gui.py](chess_gui.py) to customize:

### Board Colors
```python
WHITE = (240, 217, 181)  # Light squares
BLACK = (181, 136, 99)   # Dark squares
```

### Square Size
```python
SQUARE_SIZE = 80  # Pixels per square (default 80)
```

### Engine Strength
```python
self.engine = Engine(self.evaluator, search_depth=4)
# Increase search_depth for stronger play (4, 5, or 6)
# Each +1 increases calculation time by ~20-30x
```

### Evaluation Weights
```python
config = {
    'material_weight': 1.0,
    'king_safety_weight': 0.5
}
self.evaluator = Evaluator(config)
```

## Known Limitations

1. **Pawn Promotion**: Always promotes to Queen (most common choice)
2. **No takebacks during AI thinking**: Must wait for AI to finish
3. **No game saving**: Games exist only during the session
4. **Fixed color**: Player is always White, AI is always Black

## Future Enhancements

Possible additions:
- Choose side (play as Black)
- Adjustable difficulty settings
- Game save/load (PGN format)
- Analysis mode (review past games)
- Show best move hints
- Opening book integration
- Time controls

Enjoy playing against your chess engine!
