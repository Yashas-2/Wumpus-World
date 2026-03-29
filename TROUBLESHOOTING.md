## 🆘 Troubleshooting Guide

Solutions for common issues with the Wumpus World game.

---

## 💻 Installation Issues

### Python Not Installed

**Problem**: `'python' is not recognized as a command`

**Solutions**:
1. **Download Python** from https://www.python.org/downloads/
2. **During installation**:
   - ✅ Check "Add Python to PATH"
   - ✅ Check "Install py launcher"
   - ✅ Check "tcl/tk and IDLE"
3. **Restart** your command prompt/terminal
4. **Verify**: Run `python --version`

**Mac Fix**:
```bash
brew install python3
# Verify
python3 --version
```

**Linux Fix**:
```bash
sudo apt-get install python3 python3-tk
# Verify
python3 --version
```

---

### Tkinter Not Found

**Problem**: `ModuleNotFoundError: No module named 'tkinter'`

**Windows**:
- Reinstall Python with Tkinter selected
- Or: Use Microsoft Store Python

**macOS**:
```bash
brew install python-tk@3.11
# or
xcode-select --install
```

**Linux**:
```bash
sudo apt-get install python3-tk
```

---

### Virtual Environment Issues

**Problem**: Game won't run with `.venv`

**Solution 1**: Activate environment first
```bash
# Windows
.venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Then run
python wumpus_world_game.py
```

**Solution 2**: Run without environment
```bash
# Use system Python instead
python3 wumpus_world_game.py
```

**Solution 3**: Recreate environment
```bash
# Remove old environment
rm -r .venv  # or: rmdir /s .venv (Windows)

# Create new one
python -m venv .venv

# Activate
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Mac/Linux
```

---

## 🎮 Game Launch Issues

### "Command not found" or "python.exe not found"

**Windows**:
```bash
# Use absolute path
"C:\Users\YourName\AppData\Local\Programs\Python\Python311\python.exe" wumpus_world_game.py
```

**Better**: Use launcher script
```bash
launch.bat  # Double-click on Windows
```

---

### Window doesn't appear

**Possible causes**:
1. Window opened off-screen
2. Window hidden behind other apps
3. GPU driver issue
4. X11 server not running (Linux)

**Solutions**:
```bash
# Try with explicit window position
# Edit wumpus_world_game.py line:
root.geometry("+100+100")  # Add position offset
```

**Linux X11 Fix**:
```bash
export DISPLAY=:0
python wumpus_world_game.py
```

---

### Game freezes/hangs

**Problem**: Application becomes unresponsive

**Causes**:
1. Infinite loop in code
2. Missing event handling
3. Thread blocking GUI

**Solutions**:
- Force close: Alt+F4 (Windows), Cmd+Q (Mac), Alt+F4 (Linux)
- Run in terminal to see error messages
- Check if code modification introduced bug

---

## 🖱️ Input Issues

### Keyboard controls not responding

**Problem**: Arrow keys or letter keys don't work

**Solutions**:
1. **Click on game window** - Ensure it has focus
2. **Use mouse buttons** instead of keyboard
3. **Try different keys**:
   - Some keyboards have numpad delays
   - Some SSH terminals don't relay all keys
   
**Debugging**:
```python
# In setup_ui(), check keyboard bindings
print("Key bindings registered successfully")
```

---

### Mouse clicks not working

**Problem**: Buttons don't respond to clicks

**Solutions**:
1. Check if window is responsive (title bar moves?)
2. Try clicking button multiple times
3. Use keyboard shortcuts instead (G, S, C, N)
4. Verify button code isn't error-prone

---

## 🎨 Display Issues

### Graphics glitchy or corrupted

**Possible causes**:
- GPU driver outdated
- Display scaling issues (Windows High DPI)
- Terminal window too small

**Solutions**:

**Windows**:
- Right-click `wumpus_world_game.py` 
- Properties → Compatibility
- Check "Disable fullscreen optimizations"

**Resize window**:
```python
# In WumpusWorldUI.__init__()
self.root.geometry("1200x1000")  # Larger window
```

---

### Text is too small or too large

**Problem**: Hard to read game info

**Solution**: Modify font sizes
```python
# In setup_ui() method
title_label = tk.Label(
    title_frame,
    text="🗿 WUMPUS WORLD 🗿",
    font=("Arial", 28, "bold")  # Increase font size
)
```

---

### Emoji display issues

**Problem**: Icons show as boxes or wrong characters

**Causes**:
- Terminal doesn't support emoji
- Font missing emoji glyphs
- Terminal encoding issue

**Solutions**:

**Windows**:
- Update Windows Terminal
- Use Windows 10+ built-in Terminal

**Mac/Linux**:
```bash
# Verify UTF-8 encoding
echo $LANG
# Should show: en_US.UTF-8
```

**Fallback** (no emoji):
Edit `wumpus_world_game.py`, replace emoji symbols with ASCII:
```python
# Replace in draw_grid() method
# Instead of: self.canvas.create_text(..., text="🤖")
# Use: self.canvas.create_text(..., text="A")  # Agent
```

---

## 🎯 Gameplay Issues

### Game feels too easy or too hard

**Adjust difficulty**:

```python
# Wumpus World - Adjust constants

# EASIER (more forgiving)
GRID_SIZE = 3              # Smaller map
PIT_PROBABILITY = 0.1      # Fewer pits (10% instead of 20%)
MOVE_COST = 0              # Free movement
FALL_PENALTY = 100         # Smaller penalty

# HARDER (more challenging)
GRID_SIZE = 5              # Larger map
PIT_PROBABILITY = 0.3      # More pits (30%)
MOVE_COST = 5              # Expensive movement
FALL_PENALTY = 2000        # Harsh penalty
ARROW_COST = 50            # Expensive arrows
```

---

### Wumpus or Gold never appears

**Problem**: Game seems broken with missing elements

**Debugging**:
```python
# Add debug output after initialization
print(f"Wumpus at: {game.state.wumpus_pos}")
print(f"Gold at: {game.state.gold_pos}")
print(f"Pits at: {game.state.pits}")
```

**Verify**:
- Gold_pos shows coordinate outside [1,1]?
- Wumpus_pos same as gold_pos?
- Pits contain [1,1]?

---

### Score calculation seems wrong

**Common misunderstandings**:

```
Initial score: 0
Each move (↑←→): -1 point
Each turn: -1 point
Grab gold: +1000 points
Shoot arrow: -10 points
Fall/Eaten: -1000 points
Victory bonus: +1000 (if gold + at start)
```

**Example calculation**:
```
Total moves: 15
Each move costs: -1
Shooting: -10
Gold grab: +1000
Final escape: +0 (not automatic)
Score: 15 + 10 - 1000 = -975
```

---

### Can't find the gold

**Debugging**:
```python
# Add cheat code to reveal gold
# Temporarily modify sense_glitter() to always return true
def sense_glitter(self, pos):
    return True  # Reveals glitter everywhere while debugging
```

**Or manually place it**:
```python
# In _initialize_game()
gold_pos = (2, 2)  # Fixed position for testing
```

---

## 📝 File & Permission Issues

### "Permission denied" error

**Problem**: Can't run game on Linux/Mac

**Solution**:
```bash
# Make launcher executable
chmod +x launch.sh

# Run it
./launch.sh
```

---

### "File not found" error

**Problem**: Game file missing or in wrong location

**Verify**:
```bash
# Check current directory
pwd             # Mac/Linux
cd              # Windows

# List files
ls              # Mac/Linux
dir             # Windows

# Should see: wumpus_world_game.py
```

**Solution**: Navigate to correct folder
```bash
cd /path/to/"Wumpus World"
python wumpus_world_game.py
```

---

### Can't edit the file

**Windows/Mac/Linux**:
- Close game before editing
- Use admin/sudo if needed
- Verify antivirus isn't blocking

---

## 🔧 Code Modification Issues

### Error after modifying code

**Problem**: Game crashes after changes

**Debugging**:
```bash
# Run with error output visible
python wumpus_world_game.py

# Watch terminal for error messages
```

**Common mistakes**:
```python
# ❌ WRONG: Missing colon
def move_forward()  # No colon!
    pass

# ✅ CORRECT
def move_forward():
    pass

# ❌ WRONG: Indentation inconsistent
def grab_gold(self):
  x = 1        # 2 spaces
    y = 2      # 4 spaces

# ✅ CORRECT
def grab_gold(self):
    x = 1
    y = 2

# ❌ WRONG: Variable undefined
def test(self):
    print(undefined_var)  # Not defined

# ✅ CORRECT
def test(self):
    print(self.state.score)  # Use actual variable
```

---

### Game runs but behaves strangely

**Debug techniques**:

```python
# 1. Add print statements
print(f"Agent position: {self.game.state.agent_pos}")
print(f"Sensors: {self.game.get_sensor_data()}")

# 2. Use pdb debugger
import pdb
pdb.set_trace()  # Execution pauses; use 'n' to step

# 3. Log movements
self.position_history.append(self.game.state.agent_pos)
print(f"Position history: {self.position_history}")

# 4. Verify state consistency
assert self.game.state.agent_pos != self.game.state.wumpus_pos or not self.game.state.wumpus_alive
```

---

## 🐛 Common Bugs & Fixes

### Bug: Agent walks through walls

**Cause**: Bounds check missing
```python
# FIX: Add bounds validation
if not (1 <= new_pos[0] <= self.grid_size and 
        1 <= new_pos[1] <= self.grid_size):
    return False, "Bumped into wall"
```

---

### Bug: Wumpus doesn't die to arrow

**Cause**: Arrow stops at wumpus
```python
# Check code checks if Wumpus alive
if (x, y) == self.state.wumpus_pos and self.state.wumpus_alive:
    self.state.wumpus_alive = False  # Must set this!
    return True, "Arrow hit!"
```

---

### Bug: Gold can be grabbed multiple times

**Cause**: Check missing
```python
# FIX: Verify gold not already grabbed
def grab_gold(self):
    if self.state.agent_pos == self.state.gold_pos and not self.state.agent_has_gold:
        self.state.agent_has_gold = True  # Now prevents second grab
```

---

### Bug: Game doesn't end when should win

**Cause**: Victory condition wrong
```python
# Check climb_out() implementation
if self.state.agent_pos == (1, 1):
    if self.state.agent_has_gold:
        self.state.victory = True
        self.state.game_over = True  # Must set BOTH!
```

---

## 📞 Getting Help

### Information to gather:

1. Python version
   ```bash
   python --version
   ```

2. Error message (full text)
   - Screenshot or copy-paste

3. Operating system
   - Windows version / Mac version / Linux distro

4. What you were doing
   - Step-by-step reproduction

5. Modified any code?
   - Yes/No + what changes

---

### Where to find answers:

1. **This documentation**
   - README.md (overview)
   - QUICKSTART.md (getting started)
   - ARCHITECTURE.md (technical)
   - ADVANCED_AI_GUIDE.md (AI concepts)

2. **Code comments** - Read game code
3. **Error messages** - Python tells you what's wrong
4. **Stack Exchange** - Search similar error
5. **Official docs**:
   - Python: python.org
   - Tkinter: docs.python.org/3/library/tkinter
   - AI concepts: russel-norvig.com

---

## ✅ Verification Checklist

Before reporting bug:
- [ ] Python installed correctly?
- [ ] Tkinter available?
- [ ] File in correct location?
- [ ] No typos in command?
- [ ] Game window appeared?
- [ ] Keyboard focus on window?
- [ ] Error in terminal visible?
- [ ] Tried on different computer?
- [ ] Tried fresh Python install?
- [ ] Code modified? Reverted changes?

---

## 🎉 Success Indicators

Game working correctly if you see:
- ✅ Title bar shows "Wumpus World - Interactive Game"
- ✅ 4×4 grid visible with emojis
- ✅ Agent 🤖 appears at [1,1]
- ✅ Score panel on right
- ✅ Button clicks register
- ✅ Arrow keys move agent
- ✅ No error messages in terminal

---

**Still stuck? Don't give up!** 

Debugging is a skill. Practice makes perfect. Every error teaches you something about how systems work. Embrace the challenge! 🚀

