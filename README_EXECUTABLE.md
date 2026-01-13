# Arturs' Skakbot - Chess Engine

A chess engine with graphical interface where you play as White against the AI (Black).

## For End Users (Just Want to Play)

### Quick Start
1. Double-click `ArtursSkakbot.exe`
2. The chess board will appear
3. Drag and drop white pieces to make your moves
4. The AI will respond automatically

### System Requirements
- Windows 7 or later
- No Python or other software needed
- ~50 MB disk space
- No installation required

### How to Play

#### Making Moves
- **Click and drag** any white piece to move it
- Green dots show legal moves for the selected piece
- **Release the mouse** on a destination square to complete the move
- The AI (Black) will think and respond automatically

#### Controls
- **U Key**: Undo your last move and the AI's response
- **R Key**: Reset the game to the starting position
- **Close Window**: Exit the game

#### Side Panel Information
- **Current Turn**: Shows whose turn it is or "AI Thinking..."
- **Move History**: Last 30 moves with piece symbols
- **Game Over**: Displays checkmate or stalemate messages

### Game Features

#### Chess Rules
- All standard chess rules are implemented:
  - Castling (kingside and queenside)
  - En passant captures
  - Pawn promotion (automatically promotes to Queen)
  - Check detection
  - Checkmate and stalemate detection

#### AI Opponent
- **Search Depth**: 4 moves ahead (2 full moves)
- **Playing Strength**: Beginner to intermediate level
- **Search Algorithm**: Minimax with alpha-beta pruning
- **Evaluation**: Material, piece positioning, and king safety
- **Average Thinking Time**: 1-3 seconds per move

### Visual Feedback
- **Yellow highlight**: Shows the last move played
- **Green highlight**: Shows selected piece
- **Green dots**: Legal move destinations
- **Drag preview**: Piece follows your mouse cursor

### Tips
1. The engine plays reasonably strong chess - don't expect easy wins!
2. Use the undo feature (U key) to try different moves
3. Watch the move history to review the game
4. The engine prefers center control and piece development
5. In the opening, develop your knights and bishops
6. Try to castle early for king safety

### Common Questions

**Q: Can I play as Black?**
A: Currently only White is playable. This may be added in future versions.

**Q: Can I change the difficulty?**
A: The difficulty is fixed at search depth 4. This may be configurable in future versions.

**Q: Can I save my games?**
A: Currently no save/load feature. Games exist only during the session.

**Q: Why does pawn promotion only give a Queen?**
A: For simplicity, pawns always promote to Queens (the most common choice).

**Q: Can I use this offline?**
A: Yes! The executable works completely offline with no internet connection needed.

**Q: Is my data safe?**
A: The program doesn't collect, send, or store any data. Everything runs locally on your computer.

### Troubleshooting

**Problem: Program won't start**
- Make sure you're running on Windows 7 or later
- Try right-clicking and "Run as Administrator"
- Check that your antivirus isn't blocking it

**Problem: Pieces don't show up (checkerboard pattern only)**
- The piece images might not have loaded
- Try downloading the full package again

**Problem: AI takes too long to think**
- This is normal for complex positions
- Typical thinking time is 1-3 seconds
- Very complex positions may take 5-10 seconds

**Problem: Program freezes during AI thinking**
- The program is not frozen - the AI is calculating
- Wait for the "AI Thinking..." message to disappear
- Do not click rapidly or close the window

**Problem: Antivirus flags the program**
- This is a false positive (common with PyInstaller executables)
- The program is safe and contains no malware
- Add an exception in your antivirus if needed

### Performance

- **Startup Time**: 2-3 seconds
- **AI Response Time**: 1-3 seconds average
- **Memory Usage**: ~100-150 MB
- **CPU Usage**: High during AI thinking, low otherwise

### Version Information

**Version**: 1.0
**Engine Features**:
- Material evaluation
- Piece-square tables (positional understanding)
- King safety evaluation
- Minimax search with alpha-beta pruning
- Legal move generation for all pieces

### Credits

Developed using:
- Python 3.14
- Pygame Community Edition (pygame-ce)
- PyInstaller for executable packaging

### Feedback and Support

If you encounter issues or have suggestions:
1. Check the troubleshooting section above
2. Verify you're using the latest version
3. Make sure your Windows is up to date

### Legal

This software is provided "as is" without warranty of any kind.
Free for personal use and distribution.

---

**Enjoy playing chess!**
