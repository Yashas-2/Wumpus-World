# 🗿 Wumpus World - Interactive Game

An interactive implementation of the classic **Wumpus World** AI problem using Python and Tkinter. This is a turn-based exploration game where an intelligent agent must navigate a cave, find gold, and escape while avoiding deadly dangers using logical reasoning and environmental clues.

## 📋 Overview

**Wumpus World** is a foundational AI problem used in academic courses to teach logical agents and decision-making under uncertainty. The agent must:
1. **Find the Gold** 💰 - Hidden somewhere in the cave
2. **Avoid Dangers** - Deadly pits and the dangerous Wumpus monster
3. **Escape** - Climb out safely back to the starting position
4. **Use Logic** - Make decisions based on sensor readings (breeze, stench, glitter)

## 🎮 Game Features

### Visual Interface
- **4×4 Grid Cave** - Dynamic visualization with emoji representations
- **Color-Coded Cells** - Different colors for safe areas, pits, and dangers
- **Real-time Sensors** - Visual indicators for breeze, stench, and glitter
- **Score Tracking** - Continuous tracking of your score and decisions
- **Status Panel** - Complete game state information on the right sidebar

### Game Elements
- 🤖 **Agent** - You control this; starts at bottom-left [1,1] facing right
- 💰 **Gold** - Your objective; randomly placed in the cave
- 👹 **Wumpus** - Dangerous monster; can be killed with an arrow
- 🕳️ **Pits** - Bottomless holes; 20% chance in each room
- 💨 **Breeze** - Sensed when adjacent to a pit
- 💨 **Stench** - Sensed when adjacent to a live Wumpus

### Controls

#### Movement (Arrow Keys or Buttons)
- **↑ Forward** - Move one step forward in current direction
- **← Left** - Turn 90° counter-clockwise
- **→ Right** - Turn 90° clockwise

#### Actions
- **G Key or Button** - Grab gold (when in same cell)
- **S Key or Button** - Shoot arrow (1 arrow per game, travels in straight line)
- **C Key or Button** - Climb out (only works at starting position [1,1])

#### Game Management
- **N Key or Button** - Start new game
- **Quit Button** - Exit the game

## 🎯 Game Rules

### Starting Position
- Always start at **[1,1]** (bottom-left corner)
- Always face **→ Right** at start
- Can perform actions immediately

### Danger Zones
- **Pits**: Instant death - lose 1000 points
- **Wumpus**: Instant death if alive - lose 1000 points
- Must use arrow wisely to kill Wumpus if needed

### Scoring System
| Action | Points |
|--------|--------|
| VICTORY (gold + escape) | +1000 |
| Game Over (pit or Wumpus) | -1000 |
| Each move or turn | -1 |
| Shooting arrow | -10 |
| Finding and grabbing gold | +1000 |

### Logical Sensors
The agent receives perceptions based on the current location:
- **Breeze 💨** - Indicates pit in adjacent cell(s)
- **Stench 💨** - Indicates live Wumpus in adjacent cell(s)
- **Glitter ✨** - Gold is in current cell
- **Bump** - Tried to move into wall

### Victory Conditions
- **Win** 🎉 - Grab gold AND climb out at [1,1]
- **Lose** 💀 - Fall into pit OR eaten by Wumpus

### Cave Layout
```
[1,4] [2,4] [3,4] [4,4]
[1,3] [2,3] [3,3] [4,3]
[1,2] [2,2] [3,2] [4,2]
[1,1] [2,1] [3,1] [4,1]  <- Start here (Agent)
```

## 🧠 Logical Reasoning Tips

The agent (you) can use logical inference to make safe decisions:

### Safe Navigation
```
If NO Breeze in [1,1]
  → Then NO PIT in [1,2] or [2,1]
  → Therefore move safely to those cells

If BREEZE in [2,2]
  → Pit exists in adjacent cells: [1,2], [2,1], [2,3], or [3,2]
  → Avoid these if possible
```

### Wumpus Strategy
```
If STENCH in current cell
  → Live Wumpus is adjacent
  → Consider using your arrow if safe location available

If NO STENCH in explored area
  → Wumpus is not adjacent to those cells
  → Safe zone identified
```

### Gold Finding
```
If GLITTER appears
  → Gold is in THIS cell
  → Use GRAB action immediately
  → Then safely navigate back to [1,1]
  → Use CLIMB to win
```

## 🚀 How to Run

### Prerequisites
- Python 3.7+ with Tkinter (usually included with Python)
- Windows, macOS, or Linux

### Installation & Execution

**Option 1: Direct Python**
```bash
cd "e:\Wumpus World"
python wumpus_world_game.py
```

**Option 2: Using Virtual Environment**
```bash
cd "e:\Wumpus World"
.venv\Scripts\python.exe wumpus_world_game.py
```

**Option 3: From IDE**
- Open `wumpus_world_game.py` in VS Code or PyCharm
- Click "Run" button
- Game window opens automatically

## 📊 Game Statistics

### Display Information
| Stat | Meaning |
|------|---------|
| Score | Current accumulated points |
| Position | Agent coordinates [x,y] |
| Direction | Which way agent is facing |
| Gold | Whether gold is in inventory |
| Arrows | Remaining arrow count |
| Status | Current game state |
| Breeze | Is there a pit nearby? |
| Stench | Is Wumpus nearby? |
| Glitter | Is gold here? |

## 🎨 Visual Elements

### Cell Colors
- 🟢 **Green** - Agent's current position
- 🟡 **Orange** - Gold location
- 🔴 **Red** - Live Wumpus
- ⚫ **Dark Gray** - Pit danger zone
- ⚪ **Gray** - Safe explored area
- ◯ **Small circle** - Previously visited cell

### Symbols
- 🤖 Robot = Agent
- 💰 Money = Gold
- 👹 Monster = Wumpus
- 🕳️ Hole = Pit
- 💨 Wind = Breeze/Stench
- ✨ Sparkle = Glitter
- ↑↓←→ Arrows = Agent direction

## 🧬 Code Architecture

### Main Components

**WumpusWorldGame** - Core game logic
- Manages game state (position, inventory, score)
- Handles all actions (movement, shooting, grabbing)
- Implements sensor logic (breeze, stench, glitter)
- Tracks victory/defeat conditions

**WumpusWorldUI** - Tkinter graphical interface
- Renders 4×4 grid with visual elements
- Displays game information panel
- Handles user input (buttons and keyboard)
- Updates display in real-time

**Direction** - Enum for agent orientation
- RIGHT, UP, LEFT, DOWN

**GameState** - Dataclass for game snapshot
- Stores all relevant game information

**CellContent** - Enum for cell contents
- EMPTY, PIT, WUMPUS, GOLD

## 🔧 Customization

You can modify these constants in the code:

```python
# Game parameters (in WumpusWorldGame class)
GRID_SIZE = 4              # Grid dimensions
MOVE_COST = 1              # Points per move
ARROW_COST = 10            # Points per shot
GOLD_REWARD = 1000         # Points for grabbing gold
FALL_PENALTY = 1000        # Points lost to pit
EATEN_PENALTY = 1000       # Points lost to Wumpus

# UI parameters (in WumpusWorldUI class)
CELL_SIZE = 150            # Pixels per grid cell
WINDOW_WIDTH = 1000        # Window width
WINDOW_HEIGHT = 900        # Window height
```

## 📚 Educational Value

This implementation teaches:
- **Logical Reasoning** - Use evidence to make decisions
- **Search Algorithms** - Navigate unknown environments
- **Knowledge Representation** - Model world state
- **Decision Making** - Choose actions under uncertainty
- **AI Planning** - Develop strategies to achieve goals
- **Game Development** - Build interactive simulations

## 🎓 Learning Exercises

1. **Implement an AI Agent** - Write code to automatically navigate the cave
2. **Optimize Pathfinding** - Find the shortest path to gold
3. **Probability Analysis** - Calculate pit locations from sensor data
4. **Risk Assessment** - Decide when to use the arrow
5. **State Space Search** - Explore all possible game solutions

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'tkinter'"
- **Windows**: Reinstall Python with Tcl/Tk checkbox enabled
- **Linux**: `sudo apt-get install python3-tk`
- **macOS**: `brew install python-tk`

### Game window doesn't appear
- Ensure Tkinter is installed (see above)
- Check if window is hidden; try clicking task bar icon
- Run in a terminal to see error messages

### Keyboard controls not responding
- Click on the game window to ensure focus
- Try using GUI buttons as alternative

## 📖 References

- **PEAS Analysis**: Agent environment specification
- **Knowledge Representation**: How agent models the world
- **Logical Inference**: Drawing conclusions from facts
- **Russell & Norvig "AI: A Modern Approach"** - Standard AI textbook

## 📝 License

This is an educational implementation of the classic Wumpus World problem.

## 🎮 Have Fun!

Can you navigate the cave, find the gold, and escape with the highest score possible? Use logic, reasoning, and careful observation of the environment.

**Challenge**: How low a score can you get while still winning?

---

**Made with ❤️ for AI Education**
