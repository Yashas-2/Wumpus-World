## 🏗️ Architecture & Code Reference

Complete technical reference for the Wumpus World implementation.

---

## 📁 Project Structure

```
Wumpus World/
├── wumpus_world_game.py      # Main game file (all-in-one)
├── launch.bat                 # Windows launcher
├── launch.sh                  # Linux/macOS launcher
├── README.md                  # Complete documentation
├── QUICKSTART.md              # Quick start guide
├── ADVANCED_AI_GUIDE.md       # AI agent development guide
├── ARCHITECTURE.md            # This file
└── requirements.txt           # Dependencies (Tkinter built-in)
```

---

## 🔄 Class Hierarchy

```
Direction (Enum)
├── RIGHT = 0
├── UP = 1
├── LEFT = 2
└── DOWN = 3

CellContent (Enum)
├── EMPTY = 0
├── PIT = 1
├── WUMPUS = 2
└── GOLD = 3

GameState (Dataclass)
├── agent_pos: Tuple[int, int]
├── agent_direction: Direction
├── agent_has_gold: bool
├── agent_arrow_count: int
├── wumpus_alive: bool
├── wumpus_pos: Tuple[int, int]
├── gold_pos: Tuple[int, int]
├── pits: Set[Tuple[int, int]]
├── visited_cells: Set[Tuple[int, int]]
├── score: int
├── game_over: bool
├── victory: bool
└── death_reason: str

WumpusWorldGame (Main Logic Engine)
├── __init__()
├── _initialize_game()
├── get_adjacent_cells()
├── sense_breeze()
├── sense_stench()
├── sense_glitter()
├── move_forward()
├── turn_left()
├── turn_right()
├── grab_gold()
├── shoot_arrow()
├── climb_out()
└── get_sensor_data()

WumpusWorldUI (Tkinter Interface)
├── __init__()
├── setup_ui()
├── draw_grid()
├── update_display()
├── move_forward()
├── turn_left()
├── turn_right()
├── grab_gold()
├── shoot_arrow()
├── climb_out()
└── new_game()
```

---

## 🎮 Game Loop

```
Main Loop:
1. Initialize game (WumpusWorldGame)
2. Create UI (WumpusWorldUI)
3. Display initial state
4. Wait for user input
   └─> On action: Call corresponding game method
       └─> Update game state
           └─> Refresh display
5. Check win/lose conditions
6. Return to step 4
```

---

## 📊 State Transitions

```
Game Start
    ↓
PLAYING
├─ On move: Check bounds → Check danger → Update position
├─ On grab: Check location → Add to inventory → Update score
├─ On shoot: Find target in line → Kill Wumpus → Update score
└─ On climb: Check position → Check Gold → Victory/Defeat
    ↓
GAME_OVER
├─ Victory: Found gold + at start
└─ Defeat: Fell in pit OR Eaten by Wumpus
```

---

## 🔧 Core Methods Deep Dive

### 1. `__init__() - Game Initialization`

```python
def __init__(self):
    self.grid_size = self.GRID_SIZE  # 4
    self.state = self._initialize_game()
```

Creates initial game state with random element placement.

**Complexity**: O(n²) where n = grid size
**Variables determined**:
- Wumpus location (random, not at start)
- Gold location (random, not at start, not on Wumpus)
- Pits (20% probability per room except start)

---

### 2. `_initialize_game() - State Setup`

```python
def _initialize_game(self) -> GameState:
    # Generate available positions
    available_positions = [(x, y) for x in range(1, 5) for y in range(1, 5)]
    available_positions.remove((1, 1))  # Remove start
    
    # Place Wumpus
    wumpus_pos = random.choice(available_positions)
    available_positions.remove(wumpus_pos)
    
    # Place Gold
    gold_pos = random.choice(available_positions)
    available_positions.remove(gold_pos)
    
    # Generate Pits
    pits = set()
    for pos in available_positions:
        if random.random() < 0.2:  # 20% chance
            pits.add(pos)
    
    # Return initialized GameState
    return GameState(...)
```

**Random Elements**:
- Wumpus: `random.choice()` from non-start positions
- Gold: `random.choice()` from remaining positions  
- Pits: `random.random() < 0.2` per position

---

### 3. `get_adjacent_cells(pos) - Neighbor Detection`

```python
def get_adjacent_cells(self, pos: Tuple[int, int]) -> list:
    x, y = pos
    adjacent = []
    for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:  # N, E, S, W
        nx, ny = x + dx, y + dy
        if 1 <= nx <= self.grid_size and 1 <= ny <= self.grid_size:
            adjacent.append((nx, ny))
    return adjacent
```

**Returns**: List of valid adjacent cells (up to 4)
**Bounds**: Constrains to 4×4 grid
**Order**: North, East, South, West

---

### 4. `sense_*() - Sensor Methods`

```python
def sense_breeze(self, pos):
    """True if pit exists in adjacent cell"""
    for adj_pos in self.get_adjacent_cells(pos):
        if adj_pos in self.state.pits:
            return True
    return False

def sense_stench(self, pos):
    """True if live Wumpus is adjacent"""
    if not self.state.wumpus_alive:
        return False
    for adj_pos in self.get_adjacent_cells(pos):
        if adj_pos == self.state.wumpus_pos:
            return True
    return False

def sense_glitter(self, pos):
    """True if gold is in this cell"""
    return pos == self.state.gold_pos and not self.state.agent_has_gold
```

**Logic**: Check adjacent cells (for breeze/stench) or current cell (for glitter)

---

### 5. `move_forward() - Movement Logic`

```python
def move_forward(self) -> Tuple[bool, str]:
    """
    1. Calculate new position based on direction
    2. Check bounds
    3. Update position if valid
    4. Check for immediate death
    5. Return success and message
    """
    # Direction mapping
    if direction == Direction.RIGHT:
        new_pos = (x + 1, y)
    elif direction == Direction.LEFT:
        new_pos = (x - 1, y)
    elif direction == Direction.UP:
        new_pos = (x, y + 1)
    elif direction == Direction.DOWN:
        new_pos = (x, y - 1)
    
    # Bounds check
    if not (1 <= new_pos[0] <= self.grid_size and 
            1 <= new_pos[1] <= self.grid_size):
        return False, "Bumped into wall"
    
    # Update state
    self.state.agent_pos = new_pos
    self.state.visited_cells.add(new_pos)
    self.state.score -= self.MOVE_COST  # -1 point
    
    # Death check
    if new_pos in self.state.pits:
        self.state.game_over = True
        self.state.score -= self.FALL_PENALTY  # -1000 points
        return True, "Fell into a pit!"
    
    if new_pos == self.state.wumpus_pos and self.state.wumpus_alive:
        self.state.game_over = True
        self.state.score -= self.EATEN_PENALTY  # -1000 points
        return True, "Eaten by Wumpus!"
    
    return True, "Moved forward"
```

**Cost**: 1 point per move
**Penalty**: 1000 points for falling into pit or eaten

---

### 6. `shoot_arrow() - Arrow Logic`

```python
def shoot_arrow(self) -> Tuple[bool, str]:
    # Verify arrow available
    if self.state.agent_arrow_count <= 0:
        return False, "No arrows left"
    
    # Consume arrow
    self.state.agent_arrow_count -= 1
    self.state.score -= self.ARROW_COST  # -10 points
    
    # Trace arrow path
    x, y = self.state.agent_pos
    direction = self.state.agent_direction
    
    while 1 <= x <= self.grid_size and 1 <= y <= self.grid_size:
        # Check for Wumpus hit
        if (x, y) == self.state.wumpus_pos and self.state.wumpus_alive:
            self.state.wumpus_alive = False
            return True, "Arrow hit the Wumpus!"
        
        # Move arrow one cell
        if direction == Direction.RIGHT:
            x += 1
        elif direction == Direction.LEFT:
            x -= 1
        elif direction == Direction.UP:
            y += 1
        elif direction == Direction.DOWN:
            y -= 1
    
    # Arrow left grid without hitting
    return True, "Arrow fired but missed"
```

**Arrow Path**: Straight line until hitting wall or Wumpus
**One-time use**: Only 1 arrow per game

---

## 🎨 UI Rendering (Tkinter)

### Canvas Coordinates System

```
Grid Position [x,y] ↔ Canvas Pixel (px, py)

Grid:           Canvas:
[1,4] [1,4]     (50,50)   (200,50)
[1,2] [1,2]     (50,350)  (200,350)
```

Formula:
```python
px = MARGIN + (grid_x - 1) * CELL_SIZE
py = MARGIN + (4 - grid_y) * CELL_SIZE  # Y-axis inverted
```

---

### Drawing Order

```
1. Background rectangle (cell)
2. Visited indicator (small circle)
3. Cell content (pit, gold, wumpus)
4. Agent + direction arrow
5. Sensor indicators (if agent's cell)
6. Cell coordinates [x,y]
```

---

## 🎯 Common Modifications

### Change Grid Size (6×6 instead of 4×4)

```python
# In WumpusWorldGame class
GRID_SIZE = 6  # Change from 4

# In WumpusWorldUI class
# Update canvas size formula
```

### Adjust Scoring

```python
class WumpusWorldGame:
    MOVE_COST = 2           # More expensive movement
    ARROW_COST = 20         # Shooting costs more
    GOLD_REWARD = 2000      # Gold worth more
    FALL_PENALTY = 500      # Less harsh pit penalty
```

### Add New Sensors

```python
def sense_gloom(self, pos):
    """Example: Sense darkness near empty cells"""
    empty_nearby = 0
    for adj in self.get_adjacent_cells(pos):
        if adj not in self.state.pits and adj != self.state.wumpus_pos:
            empty_nearby += 1
    return empty_nearby > 2

def get_sensor_data(self):
    return {
        'breeze': self.sense_breeze(...),
        'stench': self.sense_stench(...),
        'glitter': self.sense_glitter(...),
        'gloom': self.sense_gloom(...)  # NEW
    }
```

### Custom Win Condition

```python
def custom_victory(self):
    """Win only by finding gold AND killing Wumpus"""
    return (self.state.agent_pos == (1, 1) and 
            self.state.agent_has_gold and 
            not self.state.wumpus_alive)
```

---

## 📈 Complexity Analysis

| Operation | Time | Space |
|-----------|------|-------|
| Initialize Game | O(n²) | O(n²) |
| Get Adjacent Cells | O(1) | O(1) |
| Sense Breeze/Stench | O(k) | O(1) |
| Move Forward | O(1) | O(1) |
| Shoot Arrow | O(n) | O(1) |
| Draw Grid | O(n²) | O(1) |

Where n = grid size (4), k = adjacent cells (≤4)

---

## 🧪 Testing Framework

### Unit Test Template

```python
import unittest

class TestWumpusWorld(unittest.TestCase):
    def setUp(self):
        self.game = WumpusWorldGame()
    
    def test_initial_position(self):
        self.assertEqual(self.game.state.agent_pos, (1, 1))
    
    def test_move_forward_valid(self):
        success, msg = self.game.move_forward()
        self.assertTrue(success)
        self.assertEqual(self.game.state.agent_pos, (2, 1))
    
    def test_pit_detection(self):
        # Place pit at (2,2) and test breeze at (2,1)
        pass
    
    def test_arrow_hit(self):
        # Verify arrow kills Wumpus
        pass

if __name__ == '__main__':
    unittest.main()
```

---

## 🔐 Error Handling

```python
try:
    game = WumpusWorldGame()
    game.move_forward()
except Exception as e:
    print(f"Game error: {e}")
    # Handle gracefully
```

---

## 📚 Constants Reference

```python
# Grid
GRID_SIZE = 4                    # Rooms per side
MAX_POSITIONS = 16               # Total rooms

# Scoring (points)
MOVE_COST = 1                    # Per move/turn
ARROW_COST = 10                  # Per shot
FALL_PENALTY = 1000              # Pit death
EATEN_PENALTY = 1000             # Wumpus death
GOLD_REWARD = 1000               # Grab gold

# Probabilities
PIT_PROBABILITY = 0.2            # 20% per room

# UI Dimensions (pixels)
CELL_SIZE = 150
MARGIN = 50
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 900
```

---

## 🔗 Integration Points

### For Custom AI Agent

```python
# Get current game state
position = game.state.agent_pos
direction = game.state.agent_direction
has_gold = game.state.agent_has_gold

# Get sensor data
sensors = game.get_sensor_data()
# sensors = {'breeze': bool, 'stench': bool, 'glitter': bool}

# Execute action
game.move_forward()
game.turn_left()
game.grab_gold()
game.shoot_arrow()

# Check game over
if game.state.game_over:
    if game.state.victory:
        print(f"Win! Score: {game.state.score}")
```

---

## 🎯 Extension Ideas

1. **Multi-level Caves** - Progressive difficulty
2. **Inventory System** - Carry multiple items
3. **Sound Effects** - Audio feedback
4. **Replay System** - Playback game moves
5. **Statistics** - Track game history
6. **Difficulty Modes** - Easy/Normal/Hard
7. **Network Play** - Multiplayer over network
8. **Save/Load** - Persist game state
9. **Customization** - Adjust game rules
10. **AI Competition** - Multiple agents racing

---

**Code is the blueprint of logic. Understand it, master it, extend it.** 🎯
