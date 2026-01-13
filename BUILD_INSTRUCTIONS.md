# Building ArtursSkakbot.exe - Complete Guide

This guide will help you create a standalone Windows executable for the chess engine that can run on any Windows computer without Python installed.

## Prerequisites

### 1. Install PyInstaller
```bash
pip install pyinstaller
```

### 2. Verify Dependencies
Make sure all required packages are installed:
```bash
pip install pygame-ce
```

You can verify the installation:
```bash
python -m pip list | findstr pygame
python -m pip show pyinstaller
```

## Build Options Selected

Based on your preferences:
- **Executable Name**: `ArtursSkakbot.exe`
- **Build Type**: Single file (`--onefile`)
- **Console Window**: Hidden (`--windowed`)
- **Icon**: Default PyInstaller icon

## Building the Executable

### Method 1: Using the Build Script (Recommended)

Simply run:
```bash
python build_exe.py
```

This automated script will:
1. Configure PyInstaller with all necessary options
2. Bundle the piece images
3. Include all dependencies (pygame-ce, etc.)
4. Create a single executable file
5. Show you where the executable is located

**Output Location**: `dist\ArtursSkakbot.exe`

### Method 2: Manual PyInstaller Command

If you prefer manual control:
```bash
pyinstaller --name=ArtursSkakbot --onefile --windowed --clean --add-data="pieces;pieces" --hidden-import=pygame --hidden-import=pygame.base --hidden-import=pygame.font --hidden-import=pygame.display --hidden-import=pygame.draw --hidden-import=pygame.event --hidden-import=pygame.image --hidden-import=pygame.transform --collect-all=pygame_ce chess_gui.py
```

### Method 3: Using Spec File (Advanced)

For maximum control, you can edit and use the spec file:
```bash
pyinstaller ArtursSkakbot.spec
```

## Build Process

When you run the build, PyInstaller will:
1. **Analyze** `chess_gui.py` and find all imports
2. **Collect** all dependencies (pygame-ce, board.py, move.py, etc.)
3. **Bundle** the 12 PNG piece images from the `pieces` folder
4. **Compile** everything into a single executable
5. Create two folders:
   - `build/` - Temporary build files (can be deleted)
   - `dist/` - Contains your final executable

**Build time**: Approximately 30-60 seconds

**Executable size**: Approximately 30-40 MB (includes Python interpreter + pygame + your code)

## After Building

### Testing the Executable

1. Navigate to the `dist` folder
2. Double-click `ArtursSkakbot.exe`
3. The chess GUI should open without any console window
4. Test the following:
   - Drag and drop pieces
   - Make a few moves
   - Wait for the AI to respond
   - Press U to undo
   - Press R to reset

### Distribution

The executable can now be:
- **Copied anywhere** on your computer and run
- **Shared with others** via email, USB drive, cloud storage, etc.
- **Run on any Windows PC** without Python installed
- No installation required - just double-click and play!

### Portable Application

Since it's a single file with no dependencies:
- Put it on a USB drive
- Run it from your Desktop
- Place it in a games folder
- No registry entries, no installation, completely portable

## Troubleshooting

### Issue: "Missing pieces" or fallback graphics appear

**Cause**: The piece images weren't bundled correctly

**Solution**:
1. Verify the `pieces` folder exists and contains all 12 PNG files
2. Rebuild with: `python build_exe.py`
3. Check the build output for warnings about missing files

### Issue: "Failed to execute script" error

**Cause**: Missing dependencies or incorrect build

**Solutions**:
1. Rebuild with `--clean` flag: `python build_exe.py`
2. Update PyInstaller: `pip install --upgrade pyinstaller`
3. Check that pygame-ce is installed: `pip install pygame-ce`

### Issue: Slow startup (2-3 seconds)

**Expected Behavior**: Single-file executables extract to a temp folder on startup

**If this is problematic**:
- Use `--onedir` mode instead (faster but creates a folder with multiple files)
- Edit `build_exe.py` and change `'--onefile'` to `'--onedir'`

### Issue: Antivirus flags the executable

**Cause**: PyInstaller executables can trigger false positives

**Solutions**:
1. Add an exception in your antivirus software
2. Use a code signing certificate (for professional distribution)
3. Upload to VirusTotal to verify it's a false positive

### Issue: Console window appears despite --windowed

**Cause**: Build might not have used the --windowed flag

**Solution**:
- Verify build script includes `'--windowed'`
- Or manually rebuild: Add `--noconsole` flag

## File Sizes

- **Source files**: ~50 KB (Python code)
- **Piece images**: ~200 KB (12 PNG files)
- **Build folder**: ~100 MB (temporary, can be deleted)
- **Final executable**: ~30-40 MB (includes Python + pygame + your code)

## Advanced Options

### Custom Icon

To add a custom icon:
1. Create or obtain a `.ico` file (icon file)
2. Edit `build_exe.py` and add: `'--icon=myicon.ico'`
3. Rebuild

### Version Information

To add version info (shows in Windows Properties):
1. Create a version info file: `version.txt`
2. Add `'--version-file=version.txt'` to build args
3. Rebuild

### Smaller Executable

To reduce size:
1. Use `--onedir` instead of `--onefile` (~15 MB smaller)
2. Use UPX compression: Install UPX and add `'--upx-dir=path/to/upx'`
3. Exclude unused pygame modules

### Debug Build

To see console output for debugging:
1. Remove `'--windowed'` from `build_exe.py`
2. Rebuild
3. Console window will show errors and print statements

## Clean Up

After successful build, you can delete:
- `build/` folder (temporary build files)
- `__pycache__/` folders (Python cache)
- `*.spec` file (unless you customized it)

**Keep**:
- `dist/ArtursSkakbot.exe` - Your final executable
- All source `.py` files - For future updates
- `pieces/` folder - Needed for running from source

## Updating the Executable

After making code changes:
1. Test your changes: `python chess_gui.py`
2. Rebuild: `python build_exe.py`
3. Test the new executable in `dist/`
4. Replace the old executable

## Build for Different Configurations

### Console Mode (for debugging)
```bash
pyinstaller --name=ArtursSkakbot --onefile --add-data="pieces;pieces" chess_gui.py
```
Shows console for error messages.

### Folder Mode (faster startup)
```bash
pyinstaller --name=ArtursSkakbot --onedir --windowed --add-data="pieces;pieces" chess_gui.py
```
Creates a folder instead of single file.

### With Custom Icon
```bash
pyinstaller --name=ArtursSkakbot --onefile --windowed --icon=chess.ico --add-data="pieces;pieces" chess_gui.py
```

## System Requirements

### For Building:
- Windows 7 or later
- Python 3.8+
- PyInstaller 5.0+
- pygame-ce 2.5.6+
- 500 MB free disk space (for build process)

### For Running (End Users):
- Windows 7 or later
- No Python installation required
- No other dependencies
- ~50 MB disk space
- No admin rights needed

## Performance

- **Startup Time**: 2-3 seconds (single-file mode extracts to temp)
- **Runtime Performance**: Identical to running from Python
- **Memory Usage**: ~100-150 MB
- **Engine Speed**: No difference from source code

## Distribution Checklist

Before sharing your executable:
- [ ] Test on a clean Windows PC without Python
- [ ] Verify all piece images load correctly
- [ ] Test all game functions (move, undo, reset)
- [ ] Check that AI responds correctly
- [ ] Ensure no console window appears
- [ ] Test on both Windows 10 and 11 if possible
- [ ] Scan with antivirus to check for false positives

## Support and Issues

If you encounter problems:
1. Check this troubleshooting guide
2. Verify all files are present in the source directory
3. Try rebuilding with `--clean` flag
4. Check PyInstaller documentation: https://pyinstaller.org/

## Summary

**Quick Start** (3 steps):
```bash
# 1. Install PyInstaller
pip install pyinstaller

# 2. Build the executable
python build_exe.py

# 3. Find your executable
cd dist
# Your ArtursSkakbot.exe is ready!
```

Your executable is now ready to share with friends, family, or anyone who wants to play chess against your engine!
