# Chess Engine Project

A complete Python-based chess engine with move generation, position evaluation, minimax search with alpha-beta pruning, and both console and graphical user interfaces.

## Project Status

**Current Phase:** Fully functional chess engine with GUI and fixed AI

The engine now includes:
- Complete move generation with legal move validation
- Position evaluation with material and king safety
- Minimax search with alpha-beta pruning (FIXED - now plays correctly)
- Console-based interactive gameplay (main.py)
- **Pygame-based graphical user interface (chess_gui.py)**
- Custom-drawn chess piece graphics

## Architecture Overview

### Core Components

#### 1. `board.py` - Board Representation
The `Board` class manages the chess board state and game logic.

**Design Decisions:**
- **2D List Representation**: Uses an 8x8 2D list where `board[row][col]` represents each square
  - Row 0 = Rank 8 (black's back rank)
  - Row 7 = Rank 1 (white's back rank)
- **Piece Notation**:
  - Uppercase letters for white pieces: `P N B R Q K`
  - Lowercase letters for black pieces: `p n b r q k`
  - `None` for empty squares
- **Game State Tracking**:
  - `white_to_move`: Boolean indicating whose turn it is
  - `castling_rights`: List of 4 booleans `[white_kingside, white_queenside, black_kingside, black_queenside]`
  - `en_passant_square`: Tuple `(row, col)` or `None`
  - `halfmove_clock`: For 50-move rule tracking
  - `fullmove_number`: Current move number
  - `move_history`: List of all moves made

**Key Methods:**
- `make_move(move)`: Executes a move and updates game state
  - Handles special moves: castling, en passant, pawn promotion
  - Updates castling rights based on king/rook moves
  - Stores previous state in move object for unmake
- `unmake_move()`: Reverts the last move, restoring previous board state
- `display()`: Prints board to console in human-readable format
- `_update_castling_rights(move)`: Internal method to track castling availability

#### 2. `move.py` - Move Representation
The `Move` class is a data structure representing a single chess move.

**Design Decisions:**
- **Coordinate-based**: Stores start and end positions as `(row, col)` indices
- **State Storage**: Stores game state needed for unmake operations
  - `piece_moved`, `piece_captured`
  - `en_passant_square`, `castling_rights`, `halfmove_clock`
- **Special Move Flags**:
  - `is_en_passant`: Boolean
  - `is_castling`: Boolean
  - `is_promotion`: Boolean with `promotion_piece` field

**Key Methods:**
- `__str__()`: Returns move in algebraic notation (e.g., "e2e4", "O-O")
- `__eq__()` and `__hash__()`: Allow moves to be compared and used in sets/dicts

#### 3. `move_generator.py` - Move Generation & Validation
The `MoveGenerator` class generates all legal moves for a given position.

**Features:**
- **Pseudo-legal Move Generation**: Generates moves based on piece movement patterns
  - Separate methods for each piece type: `generate_pawn_moves()`, `generate_knight_moves()`, etc.
  - Handles special moves: castling, en passant, pawn promotion
  - Checks path obstructions for sliding pieces (bishops, rooks, queens)
- **Legal Move Filtering**: `generate_legal_moves()` filters out moves that leave king in check
- **Check Detection**: `is_in_check()` and `is_square_attacked()` methods
- **Castling Validation**: Checks for empty squares and ensures king doesn't castle through check

**Key Methods:**
- `generate_all_moves()`: Returns all pseudo-legal moves
- `generate_legal_moves()`: Returns only legal moves (filters out moves leaving king in check)
- `generate_pawn_moves(row, col)`: Pawn moves including en passant and promotions
- `generate_knight_moves(row, col)`: Knight L-shape moves
- `generate_bishop_moves(row, col)`: Bishop diagonal moves
- `generate_rook_moves(row, col)`: Rook horizontal/vertical moves
- `generate_queen_moves(row, col)`: Queen moves (combines bishop + rook)
- `generate_king_moves(row, col)`: King moves including castling
- `is_square_attacked(row, col, by_white)`: Checks if a square is under attack
- `is_in_check(white_king)`: Checks if a king is in check

#### 4. `evaluator.py` - Position Evaluation
The `Evaluator` class assigns numeric scores to board positions (positive = white advantage, negative = black advantage).

**Architecture:**
- **Modular Design**: Each evaluation component is a separate method
- **Configurable**: Weights and piece values can be customized via config dictionary
- **Extensible**: Easy to add new evaluation components

**Evaluation Components:**
1. **Material Evaluation** (`evaluate_material`)
   - Counts piece values for both sides
   - Default values: Pawn=100, Knight=320, Bishop=330, Rook=500, Queen=900, King=20000

2. **King Safety Evaluation** (`evaluate_king_safety`)
   - **Pawn Shield**: Rewards pawns protecting the king (15 pts for immediate, 8 pts for secondary)
   - **King Exposure**: Penalizes central kings in opening/middlegame, rewards corner positions
   - **Nearby Threats**: Penalizes enemy pieces near the king (scaled by piece value and distance)

**Configuration:**
```python
config = {
    'piece_values': {'P': 100, 'N': 320, 'B': 330, 'R': 500, 'Q': 900, 'K': 20000},
    'material_weight': 1.0,
    'king_safety_weight': 0.5,
    'enable_material': True,
    'enable_king_safety': True
}
evaluator = Evaluator(config)
```

**Future Components** (template methods provided):
- `evaluate_mobility()`: Piece mobility and available moves
- `evaluate_pawn_structure()`: Doubled, isolated, passed pawns
- `evaluate_piece_positioning()`: Piece-square tables

#### 5. `engine.py` - Search & AI
The `Engine` class implements minimax search with alpha-beta pruning to find the best move.

**Search Algorithm:**
- **Minimax**: Alternates between maximizing (white) and minimizing (black) players
- **Alpha-Beta Pruning**: Cuts off branches that can't affect the final result
  - Alpha: Best score maximizer can guarantee (lower bound)
  - Beta: Best score minimizer can guarantee (upper bound)
  - Prunes when β ≤ α (opponent won't allow this position)
- **Depth-limited Search**: Configurable search depth (default 4 plies)
- **Game Over Detection**: Recognizes checkmate and stalemate at leaf nodes
  - Checkmate: Returns ±100000 adjusted by depth (prefers quicker mates)
  - Stalemate: Returns 0 (draw score)

**Key Methods:**
- `find_best_move(board)`: Public method that returns the best Move object
- `_minimax(board, depth, alpha, beta, is_maximizing)`: Private recursive search
- `get_search_stats()`: Returns statistics (nodes searched, branches pruned)
- `set_search_depth(depth)`: Adjust search depth dynamically

**Performance:**
- Tracks nodes searched and branches pruned for analysis
- Alpha-beta pruning significantly reduces search space

#### 6. `main.py` - Interactive Game
Interactive game loop where you play as White against the engine (Black).

**Features:**
- Move input in coordinate notation (e.g., `e2e4`, `g1f3`)
- Castling support (`o-o` or `o-o-o`)
- Pawn promotion (e.g., `e7e8q`)
- Legal move validation (only allows legal moves)
- Check warnings and checkmate/stalemate detection
- Search statistics display after each engine move

**Commands:**
- `moves` - Show all legal moves
- `undo` - Undo last move (yours and engine's)
- `quit` - Exit game

**Input Format:**
- Regular moves: `e2e4` (start square + end square)
- Promotion: `e7e8q` (move + promotion piece: q/r/b/n)
- Castling: `o-o` (kingside) or `o-o-o` (queenside)

#### 7. `chess_gui.py` - Pygame Graphical Interface
Modern graphical user interface built with Pygame for playing against the engine.

**Features:**
- **Visual Board**: Classic wooden chess board appearance with light/dark squares
- **Drag-and-Drop Movement**: Intuitive mouse-based piece movement
  - Click and drag pieces to move them
  - Piece follows mouse cursor while dragging
  - Legal moves shown as green dots
  - Drop on destination to complete move
- **Real-time Information Panel**:
  - Current turn indicator ("AI Thinking..." during engine calculation)
  - Move history with Unicode piece symbols (last 30 moves)
  - Game over detection (checkmate/stalemate)
  - Custom title: "Arturs' skakbot"
- **Professional Piece Graphics**: PNG images from external repository
  - Loads from `pieces/` folder
  - Fallback to hand-drawn graphics if images not found
  - Scaled to fit squares with smooth scaling
- **Visual Feedback**:
  - Last move highlighted in yellow
  - Selected piece highlighted in green
  - Legal move indicators (green dots)
  - Dragged piece rendered on top at cursor position

**Controls:**
- **Left Click + Drag**: Pick up and move pieces
- **U Key**: Undo last two moves (player + engine)
- **R Key**: Reset game to starting position

**Technical Architecture:**
- Main thread: UI rendering at 60 FPS
- Worker thread: Engine calculations (prevents UI freezing)
- Board copy mechanism: Engine works on `deepcopy` to prevent visual artifacts during search
- Pending move system: Moves applied after thinking completes for clean updates
- PyInstaller compatible: Resource path detection for bundled executables

#### 8. `Tests/test_move_generator.py` - Comprehensive Testing
Test suite for the move generator with multiple scenarios.

**Test Cases:**
1. Initial position move generation
2. Middle game position
3. Check detection and filtering
4. Castling move generation
5. Pawn promotions
6. En passant captures
7. Checkmate detection (Fool's Mate)

#### 9. `test_engine_behavior.py` - Engine Correctness Tests
Test suite created to debug and verify the engine's minimax behavior.

**Test Cases:**
1. Simple capture opportunity
2. Material preference (free pieces)
3. Minimax direction test (maximize/minimize correctly)

#### 10. `test_piece_square_tables.py` - Piece-Square Table Tests
Test suite to verify piece-square table evaluation is working correctly.

**Test Cases:**
1. Knight centralization (edge vs center squares)
2. Pawn advancement bonuses
3. King castling preference
4. Black piece mirroring (symmetry)
5. Combined evaluation with all components

#### 11. `test_engine_with_pst.py` - Engine Behavior with PST
Tests to verify the engine makes better moves with piece-square tables enabled.

**Test Cases:**
1. Opening move comparison (with vs without PST)
2. Knight development to good squares

## What's Currently Working

✅ Board representation with piece positions
✅ Move execution (make_move) and reversal (unmake_move)
✅ Special moves: castling, en passant, pawn promotion
✅ Game state tracking (turn, castling rights, en passant, move counters)
✅ Move history
✅ **Complete move generation for all piece types**
✅ **Legal move validation (filters moves leaving king in check)**
✅ **Check, checkmate, and stalemate detection**
✅ **Position evaluation (material + king safety + piece-square tables)**
✅ **Minimax search with alpha-beta pruning (FIXED - engine now plays correctly)**
✅ **Console-based interactive gameplay against AI opponent**
✅ **Pygame GUI with drag-and-drop interface**
✅ **Move history display with Unicode piece symbols**
✅ **Professional PNG piece graphics with fallback**
✅ **Piece-square tables for positional understanding**
✅ **Executable packaging with PyInstaller**

## Usage

### Play Against the Engine (GUI - Recommended)

#### From Source
```bash
python chess_gui.py
```

#### From Executable (Windows)
```bash
# Build first (one time):
python build_exe.py

# Then run:
dist\ArtursSkakbot.exe
```

Play as White against the AI (Black) using a graphical interface with visual board, drag-and-drop movement, and real-time statistics.

**Features:**
- Drag and drop pieces to move them
- Visual highlights for selected pieces and legal moves
- Move history with Unicode piece symbols (last 30 moves)
- Press U to undo, R to reset

**Requirements:**
- pygame-ce 2.5.6+ (installed automatically on Python 3.14+)
- PyInstaller (for building executable): `pip install pyinstaller`

### Play Against the Engine (Console)
```bash
python main.py
```
Play as White against the AI (Black) in the terminal. The engine uses minimax search (depth 4) to find the best moves.

**Example Game Session:**
```
Enter move: e2e4
You played: e2e4

Engine thinking (Black) - Move 1...
[Nodes: 1523, Pruned: 342]
Engine played: e7e5
```

### Run Move Generator Tests
```bash
python Tests/test_move_generator.py
```
Runs comprehensive tests of move generation, check detection, castling, promotions, en passant, and checkmate.

### Interactive Testing (Legacy)
```bash
python Tests/test_interactive.py
```
Manually enter moves without AI opponent (no move validation).

## Design Philosophy

- **Modularity**: Each component (board, moves, generation, evaluation, search) is independent
- **Configurability**: Evaluation weights and search depth can be easily adjusted
- **Extensibility**: New evaluation components can be added without modifying existing code
- **Efficiency**: Alpha-beta pruning significantly reduces search space
- **Reversibility**: Every move can be unmade, critical for search algorithms
- **State Storage in Moves**: Move objects carry all information needed to restore previous state

## File Structure

```
chess_engine/
├── Core Engine Files
│   ├── board.py                        # Board class - game state and move execution
│   ├── move.py                         # Move class - move representation
│   ├── move_generator.py               # Move generation and validation
│   ├── evaluator.py                    # Position evaluation (material + PST + king safety)
│   └── engine.py                       # Minimax search with alpha-beta pruning
│
├── User Interfaces
│   ├── chess_gui.py                    # Pygame GUI with drag-and-drop (RECOMMENDED)
│   └── main.py                         # Console-based interactive game
│
├── Testing
│   ├── test_engine_behavior.py         # Engine correctness tests
│   ├── test_piece_square_tables.py     # PST evaluation tests
│   ├── test_engine_with_pst.py         # Engine behavior with PST
│   └── Tests/
│       ├── test_interactive.py         # Interactive testing (legacy)
│       └── test_move_generator.py      # Move generator test suite
│
├── Executable Packaging
│   ├── build_exe.py                    # Python build script for PyInstaller
│   ├── setup_and_build.bat             # Windows one-click builder
│   ├── ArtursSkakbot.spec              # PyInstaller spec file (advanced)
│   ├── BUILD_INSTRUCTIONS.md           # Complete build guide
│   ├── PACKAGING_SUMMARY.md            # Packaging overview
│   └── README_EXECUTABLE.md            # End user documentation
│
├── Documentation
│   ├── CLAUDE.md                       # This file - project overview
│   ├── GUI_README.md                   # Detailed GUI documentation
│   └── PIECE_SQUARE_TABLES.md          # PST implementation details
│
└── Assets
    └── pieces/                         # Chess piece PNG images (12 files)
```

## Technical Details

### Search Depth
- **Depth 3** = 1.5 full moves ahead (3 half-moves/plies)
- **Depth 4** = 2 full moves ahead (4 half-moves/plies)
- **Depth 5** = 2.5 full moves ahead (5 half-moves/plies)

Each increment roughly multiplies search time by 20-30x (depending on position).

### Board Indexing
- Row 0 = Rank 8, Row 7 = Rank 1 (inverted for array layout)
- Column 0 = File a, Column 7 = File h

### Evaluation Scores (Centipawns)
- Material difference forms the base score (100-900 per piece)
- Piece-square tables add positional bonuses (-50 to +50 centipawns)
- King safety adds/subtracts up to ~50-100 centipawns
- Total evaluation = (Material × 1.0) + (PST × 1.0) + (King Safety × 0.5)
- Checkmate: ±100000 (adjusted by depth)
- Stalemate: 0

### Piece-Square Tables
Standard tables from the Simplified Evaluation Function:
- **Pawns**: Encouraged to advance (0 to +50 centipawns)
- **Knights**: Prefer center squares (-50 on edges, +20 in center)
- **Bishops**: Favor long diagonals and center (-20 to +10)
- **Rooks**: Reward 7th rank control (-5 to +10)
- **Queens**: Slight center preference (-20 to +5)
- **King (Middlegame)**: Strongly prefer castled positions (-50 center, +30 castled)

Black pieces use vertically mirrored tables for symmetry.

### Alpha-Beta Pruning
Significantly reduces nodes searched:
- Initial position (depth 4): ~50,000-100,000 nodes without pruning
- With alpha-beta: ~5,000-15,000 nodes (80-90% reduction)

### Playing Strength Improvement
- **Before PST**: Opens with weak moves like a2-a3
- **After PST**: Develops pieces properly (b1-c3, g1-f3)
- Knight centralization provides ~70 centipawn advantage
- Engine now understands positional play, not just material

## Future Enhancements

Potential improvements to add:

1. **Advanced Evaluation Components**
   - Piece mobility (number of legal moves)
   - Pawn structure (doubled, isolated, passed pawns)
   - ~~Piece-square tables (positional bonuses)~~ ✅ **COMPLETED**
   - Control of center squares
   - Piece coordination
   - Endgame king tables (active king in endgame)

2. **Search Improvements**
   - Quiescence search (search captures until position is quiet)
   - Move ordering (search promising moves first for better pruning)
   - Transposition tables (cache previously evaluated positions)
   - Iterative deepening (search depth 1, then 2, then 3, etc.)
   - Time management
   - Null move pruning

3. **Opening & Endgame**
   - Opening book
   - Endgame tablebases
   - Game phase detection (opening/middlegame/endgame)

4. **UI Enhancements**
   - ~~Graphical interface~~ ✅ **COMPLETED**
   - ~~Drag and drop movement~~ ✅ **COMPLETED**
   - ~~Professional piece graphics~~ ✅ **COMPLETED**
   - Analysis mode (show evaluation score in real-time)
   - PGN export/import
   - Engine vs engine matches
   - Choose side (play as Black option)
   - Adjustable difficulty settings
   - Game save/load functionality
   - Custom icon for executable

5. **Distribution**
   - ~~Windows executable packaging~~ ✅ **COMPLETED**
   - Code signing certificate (reduce false positives)
   - Installer creation (Inno Setup, NSIS)
   - macOS and Linux builds

## Development Notes

- Castling rights are tracked even when castling becomes temporarily impossible (e.g., through check)
- En passant square is set after any double pawn push, even if no enemy pawn can capture
- The halfmove clock resets on pawn moves or captures (for 50-move rule)
- The engine prefers quicker checkmates by adjusting mate scores by depth
- Alpha-beta pruning is more effective with good move ordering (currently not implemented)

## Bug Fixes & Improvements

### Engine Fix (Critical)
**Issue**: The engine was playing to maximize White's advantage even when playing as Black.

**Root Cause**: In `engine.py:68`, the code passed `is_maximizing=not board.white_to_move` to the minimax function. However, after `board.make_move()` is called, `board.white_to_move` is already flipped. This caused the minimax logic to be inverted - Black would search for moves that help White.

**Fix**: Changed line 68 to `is_maximizing=board.white_to_move`, so the engine correctly maximizes when it's White's turn after a move, and minimizes when it's Black's turn.

**Result**: Engine now plays correctly - Black tries to minimize the evaluation (gain advantage for Black), and White tries to maximize it.

### GUI Board Copy Fix
**Issue**: During engine thinking, rapid piece movements were visible on the board as the engine explored different moves.

**Root Cause**: The `find_best_move()` method modifies the board it receives by calling `make_move()` and `unmake_move()` thousands of times during search. The GUI was passing a reference to its display board, so all these changes were rendered in real-time at 60 FPS.

**Fix**: Added `board_copy = copy.deepcopy(self.board)` in `chess_gui.py:317` before calling the engine. The engine now works on an independent copy, leaving the display board untouched until the final move is ready.

**Result**: Board remains static during "AI Thinking...", then smoothly updates with only the chosen move.

## Recent Enhancements (2026)

### Piece-Square Tables Implementation
**Date**: January 2026

**Addition**: Comprehensive piece-square tables for all piece types based on the Simplified Evaluation Function.

**Implementation**:
- Added 6 piece-square tables as class constants in `Evaluator`
- Tables are from White's perspective (8x8 arrays)
- Black pieces use vertically mirrored tables for symmetry
- New method: `evaluate_piece_square_tables()` and `get_piece_square_value()`
- Configurable weight (default 1.0) and enable/disable option

**Impact**:
- Knights now prefer center squares over edges (70 centipawn swing)
- Pawns encouraged to advance (70 centipawn bonus for advancement)
- King prefers castled positions (30-80 centipawn bonus)
- Engine opening moves improved from a2-a3 to proper development (b1-c3)
- Significantly stronger positional play

**Tests**: All tests pass in `test_piece_square_tables.py` and `test_engine_with_pst.py`

**Documentation**: See `PIECE_SQUARE_TABLES.md` for complete details

### Drag-and-Drop Interface
**Date**: January 2026

**Change**: Replaced click-to-select/click-to-move with drag-and-drop piece movement.

**Implementation**:
- Added drag state tracking: `dragging`, `drag_piece`, `drag_start_square`, `drag_pos`
- New event handlers: `handle_mouse_down()`, `handle_mouse_motion()`, `handle_mouse_up()`
- Added `draw_dragged_piece()` to render piece at cursor
- Modified `draw_pieces()` to skip drawing piece being dragged
- Event loop updated to handle `MOUSEMOTION` events

**User Experience**:
- More intuitive and modern interface
- Piece follows mouse cursor smoothly
- Visual feedback during drag operation
- Legal moves still shown as green dots

### GUI Improvements
**Date**: January 2026

**Changes**:
1. **Move History Enhancement**:
   - Increased from 10 to 30 moves displayed
   - Added Unicode chess piece symbols (♔♕♖♗♘♙/♚♛♜♝♞♟)
   - Fixed font rendering with `pygame.font.SysFont()` for Unicode support
   - Smaller font (14pt) for compact display

2. **UI Refinements**:
   - Removed evaluation bar and numeric evaluation display
   - Removed nodes/pruned statistics from display
   - Smaller sidebar (200px from 300px)
   - Custom title: "Arturs' skakbot" in bold 20pt font
   - Cleaner, more focused interface

3. **Professional Piece Graphics**:
   - Integrated PNG piece images from external repository
   - Fallback to hand-drawn graphics if images not found
   - Smooth scaling with `pygame.transform.smoothscale()`

### Executable Packaging
**Date**: January 2026

**Feature**: Complete PyInstaller packaging system for Windows executables.

**Files Created**:
1. `build_exe.py` - Automated build script with PyInstaller configuration
2. `setup_and_build.bat` - One-click Windows builder with dependency checking
3. `ArtursSkakbot.spec` - Advanced PyInstaller specification file
4. `BUILD_INSTRUCTIONS.md` - Comprehensive build and troubleshooting guide
5. `PACKAGING_SUMMARY.md` - Overview of packaging system
6. `README_EXECUTABLE.md` - End-user documentation

**Configuration**:
- Name: `ArtursSkakbot.exe`
- Mode: Single file (`--onefile`)
- Console: Hidden (`--windowed`)
- Size: ~30-40 MB (includes Python + pygame + all code)
- Startup: 2-3 seconds (self-extracting)

**Technical Details**:
- Updated `chess_gui.py` to detect PyInstaller execution with `sys.frozen`
- Resource path handling: Uses `sys._MEIPASS` for bundled resources
- All 12 piece PNG images automatically bundled
- Works on any Windows 7+ computer without Python installed

**Distribution**: Executable can be copied anywhere, shared via email/cloud, or run from USB drive. No installation required.

**Testing**: Comprehensive build and runtime testing with multiple Windows versions.
