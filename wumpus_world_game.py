"""
Wumpus World - Interactive Game with 5 Senses
A Python/Tkinter implementation of the classic AI problem with:
- 5 PEAS Senses: Stench, Breeze, Glitter, Bump, Scream
- Immediate win/loss conditions
- Sound effects and animations
- Beautiful color-coded UI
"""

import tkinter as tk
from tkinter import messagebox
import random
from enum import Enum
from dataclasses import dataclass
from typing import Set, Tuple
import winsound
import threading


class Direction(Enum):
    """Directions the agent can face"""
    RIGHT = 0
    UP = 1
    LEFT = 2
    DOWN = 3


class CellContent(Enum):
    """Possible contents in a cell"""
    EMPTY = 0
    PIT = 1
    WUMPUS = 2
    GOLD = 3


@dataclass
class GameState:
    """Represents the game state"""
    agent_pos: Tuple[int, int]
    agent_direction: Direction
    agent_has_gold: bool
    agent_arrow_count: int
    grid_size: int
    pits: Set[Tuple[int, int]]
    wumpus_pos: Tuple[int, int]
    wumpus_alive: bool
    gold_pos: Tuple[int, int]
    game_over: bool
    victory: bool
    score: int
    last_feedback: str
    last_event_type: str
    death_reason: str


class WumpusWorldGame:
    """Main game logic"""
    
    def __init__(self):
        self.GRID_SIZE = 4
        self.FALL_PENALTY = 1000
        self.WUMPUS_PENALTY = 1000
        self.ARROW_REWARD = 500
        self.GOLD_REWARD = 1000
        self.MOVE_COST = 1
        
        self.state = GameState(
            agent_pos=(1, 1),
            agent_direction=Direction.RIGHT,
            agent_has_gold=False,
            agent_arrow_count=1,
            grid_size=self.GRID_SIZE,
            pits=set(),
            wumpus_pos=(1, 1),
            wumpus_alive=True,
            gold_pos=(1, 1),
            game_over=False,
            victory=False,
            score=0,
            last_feedback="Starting game...",
            last_event_type="start",
            death_reason=""
        )
        
        self._initialize_world()
    
    def _initialize_world(self):
        """Initialize the game world with random obstacles"""
        self.state.pits = set()
        for _ in range(3):
            while True:
                pit_pos = (random.randint(1, 4), random.randint(1, 4))
                if pit_pos != (1, 1) and pit_pos not in self.state.pits:
                    self.state.pits.add(pit_pos)
                    break
        
        while True:
            wumpus_pos = (random.randint(1, 4), random.randint(1, 4))
            if wumpus_pos != (1, 1) and wumpus_pos not in self.state.pits:
                self.state.wumpus_pos = wumpus_pos
                break
        
        while True:
            gold_pos = (random.randint(1, 4), random.randint(1, 4))
            if gold_pos != (1, 1) and gold_pos != self.state.wumpus_pos:
                self.state.gold_pos = gold_pos
                break
    
    def get_adjacent_cells(self, pos: Tuple[int, int]) -> list:
        """Get adjacent cells to a position"""
        x, y = pos
        adjacent = []
        for nx, ny in [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]:
            if 1 <= nx <= self.GRID_SIZE and 1 <= ny <= self.GRID_SIZE:
                adjacent.append((nx, ny))
        return adjacent
    
    def sense_breeze(self, pos: Tuple[int, int]) -> bool:
        """Check if there's a breeze (pit nearby)"""
        adjacent = self.get_adjacent_cells(pos)
        return any(cell in self.state.pits for cell in adjacent)
    
    def sense_stench(self, pos: Tuple[int, int]) -> bool:
        """Check if there's a stench (wumpus nearby)"""
        if not self.state.wumpus_alive:
            return False
        adjacent = self.get_adjacent_cells(pos)
        return self.state.wumpus_pos in adjacent
    
    def sense_glitter(self, pos: Tuple[int, int]) -> bool:
        """Check if there's glitter (gold in this cell)"""
        return pos == self.state.gold_pos and not self.state.agent_has_gold
    
    def get_all_sensors(self, pos: Tuple[int, int]) -> dict:
        """Get ALL 5 sensor readings (PEAS - Percepts)"""
        return {
            'stench': self.sense_stench(pos),
            'breeze': self.sense_breeze(pos),
            'glitter': self.sense_glitter(pos),
            'bump': False,  # Set separately
            'scream': False  # Set separately
        }
    
    def get_sensor_data(self) -> dict:
        """Get current sensor readings"""
        return self.get_all_sensors(self.state.agent_pos)
    
    def move_forward(self) -> Tuple[bool, str]:
        """Move agent forward in current direction"""
        x, y = self.state.agent_pos
        
        # Calculate new position
        if self.state.agent_direction == Direction.RIGHT:
            new_pos = (x + 1, y)
        elif self.state.agent_direction == Direction.LEFT:
            new_pos = (x - 1, y)
        elif self.state.agent_direction == Direction.UP:
            new_pos = (x, y + 1)
        elif self.state.agent_direction == Direction.DOWN:
            new_pos = (x, y - 1)
        
        # Check boundaries (BUMP)
        if not (1 <= new_pos[0] <= self.GRID_SIZE and 1 <= new_pos[1] <= self.GRID_SIZE):
            self.state.last_event_type = "bump"
            self.state.last_feedback = "Thud! Hit a wall."
            self.state.score -= 1
            return False, "Can't move there - Wall!"
        
        # Move to new position
        self.state.agent_pos = new_pos
        self.state.score -= self.MOVE_COST
        
        # Check for PIT (immediate death)
        if new_pos in self.state.pits:
            self.state.game_over = True
            self.state.victory = False
            self.state.score -= self.FALL_PENALTY
            self.state.last_feedback = "Aaaaaahh... You fell into a pit!"
            self.state.last_event_type = "death_pit"
            self.state.death_reason = "Fell into a pit"
            return False, "You fell into a pit!"
        
        # Check for WUMPUS (immediate death)
        if self.state.wumpus_alive and new_pos == self.state.wumpus_pos:
            self.state.game_over = True
            self.state.victory = False
            self.state.score -= self.WUMPUS_PENALTY
            self.state.last_feedback = "Grrrrowl! The Wumpus ate you!"
            self.state.last_event_type = "death_wumpus"
            self.state.death_reason = "Eaten by Wumpus"
            return False, "The Wumpus got you!"
        
        # Check for GOLD
        if new_pos == self.state.gold_pos and not self.state.agent_has_gold:
            self.state.last_event_type = "gold_spotted"
            self.state.last_feedback = "✨ You see gold glitter here!"
        else:
            self.state.last_feedback = "Moved forward"
            self.state.last_event_type = "move"
        
        return True, "Moved forward"
    
    def turn_left(self) -> Tuple[bool, str]:
        """Turn left"""
        directions = [Direction.RIGHT, Direction.UP, Direction.LEFT, Direction.DOWN]
        current_idx = directions.index(self.state.agent_direction)
        self.state.agent_direction = directions[(current_idx + 1) % 4]
        self.state.score -= 1
        self.state.last_feedback = "Turned left"
        self.state.last_event_type = "turn"
        return True, "Turned left"
    
    def turn_right(self) -> Tuple[bool, str]:
        """Turn right"""
        directions = [Direction.RIGHT, Direction.UP, Direction.LEFT, Direction.DOWN]
        current_idx = directions.index(self.state.agent_direction)
        self.state.agent_direction = directions[(current_idx - 1) % 4]
        self.state.score -= 1
        self.state.last_feedback = "Turned right"
        self.state.last_event_type = "turn"
        return True, "Turned right"
    
    def grab_gold(self) -> Tuple[bool, str]:
        """Grab gold if at gold location"""
        if self.state.agent_pos == self.state.gold_pos:
            if not self.state.agent_has_gold:
                self.state.agent_has_gold = True
                self.state.score += self.GOLD_REWARD
                self.state.last_feedback = "✨ Gold grabbed! Return to [1,1] and climb!"
                self.state.last_event_type = "gold_found"
                return True, "Gold grabbed!"
        self.state.last_feedback = "No gold here..."
        self.state.last_event_type = "grab_fail"
        return False, "No gold here"
    
    def shoot_arrow(self) -> Tuple[bool, str]:
        """Shoot arrow in current direction"""
        if self.state.agent_arrow_count == 0:
            self.state.last_feedback = "No arrows left!"
            self.state.last_event_type = "no_arrow"
            return False, "No arrows!"
        
        self.state.agent_arrow_count -= 1
        
        # Check if arrow hits Wumpus
        x, y = self.state.agent_pos
        if self.state.agent_direction == Direction.RIGHT:
            arrow_line = [(x + i, y) for i in range(1, self.GRID_SIZE)]
        elif self.state.agent_direction == Direction.LEFT:
            arrow_line = [(x - i, y) for i in range(1, self.GRID_SIZE)]
        elif self.state.agent_direction == Direction.UP:
            arrow_line = [(x, y + i) for i in range(1, self.GRID_SIZE)]
        elif self.state.agent_direction == Direction.DOWN:
            arrow_line = [(x, y - i) for i in range(1, self.GRID_SIZE)]
        
        if self.state.wumpus_alive and self.state.wumpus_pos in arrow_line:
            self.state.wumpus_alive = False
            self.state.score += self.ARROW_REWARD
            self.state.last_feedback = "🔊 Scream! Arrow hit the Wumpus!"
            self.state.last_event_type = "scream"
            return True, "Arrow hit the Wumpus!"
        
        self.state.last_feedback = "Arrow flew into darkness..."
        self.state.last_event_type = "arrow_miss"
        return False, "Arrow missed"
    
    def climb_out(self) -> Tuple[bool, str]:
        """Climb out if at starting position"""
        if self.state.agent_pos != (1, 1):
            self.state.last_feedback = "Can only climb from [1,1]!"
            self.state.last_event_type = "climb_fail"
            return False, "Can only climb from [1,1]"
        
        if self.state.agent_has_gold:
            self.state.victory = True
            self.state.game_over = True
            self.state.last_feedback = "🎉 Victory! Gold secured!"
            self.state.last_event_type = "victory"
            return True, "You won!"
        else:
            self.state.game_over = True
            self.state.last_feedback = "Exited without gold..."
            self.state.last_event_type = "escape_fail"
            self.state.death_reason = "Exited without gold"
            return False, "You escaped but without the gold!"


class WumpusWorldUI:
    """Tkinter GUI for Wumpus World"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Wumpus World - 5 Senses Edition")
        self.root.geometry("1400x850")
        self.root.configure(bg="#2c3e50")
        
        self.game = WumpusWorldGame()
        self.CELL_SIZE = 120
        self.MARGIN = 15
        
        # Resizable panel tracking
        self.left_panel_relwidth = 0.5  # 50% initially
        self.is_dragging = False
        self.drag_start_x = 0
        
        self.setup_ui()
        self.update_display()
    
    def setup_ui(self):
        """Setup the UI layout - 50/50 split"""
        # Main frame
        main_frame = tk.Frame(self.root, bg="#2c3e50")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Title
        title = tk.Label(main_frame, text="🗿 WUMPUS WORLD - 5 SENSES EDITION 🛡️", 
                        font=("Arial", 16, "bold"), bg="#2c3e50", fg="#f39c12")
        title.pack(pady=4)
        
        # Content frame - resizable layout
        self.content_frame = tk.Frame(main_frame, bg="#2c3e50")
        self.content_frame.pack(fill=tk.BOTH, expand=True)
        self.content_frame.bind("<Configure>", self._on_content_frame_resize)
        
        # ======================
        # LEFT SIDE - GAME BOARD (resizable)
        # ======================
        self.left_frame = tk.Frame(self.content_frame, bg="#2c3e50")
        self.left_frame.place(x=0, y=0, relwidth=self.left_panel_relwidth, relheight=1)
        
        tk.Label(self.left_frame, text="GAME BOARD", font=("Arial", 12, "bold"), 
                bg="#2c3e50", fg="#3498db").pack(pady=5)
        
        self.canvas = tk.Canvas(
            self.left_frame,
            width=self.CELL_SIZE * 4 + self.MARGIN * 2,
            height=self.CELL_SIZE * 4 + self.MARGIN * 2,
            bg="#1a1a1a",
            highlightthickness=0
        )
        self.canvas.pack(expand=True, pady=5)
        
        # ======================
        # DRAGGABLE DIVIDER
        # ======================
        self.divider = tk.Frame(self.content_frame, bg="#f39c12", cursor="sb_h_double_arrow", width=8, relief=tk.RAISED, bd=2)
        self.divider.place(relx=self.left_panel_relwidth, y=0, relheight=1, width=8)
        self.divider.bind("<Button-1>", self._start_drag)
        self.divider.bind("<Enter>", lambda e: self.divider.configure(bg="#ffb84d"))
        self.divider.bind("<Leave>", lambda e: self.divider.configure(bg="#f39c12"))
        # Bind motion to root for global tracking
        self.root.bind("<B1-Motion>", self._dragging)
        self.root.bind("<ButtonRelease-1>", self._end_drag)
        
        # ======================
        # RIGHT SIDE - INFO PANEL (resizable)
        # ======================
        right_frame = tk.Frame(self.content_frame, bg="#34495e", relief=tk.SUNKEN, bd=2)
        right_frame.place(x=0, y=0, relx=self.left_panel_relwidth, relwidth=1-self.left_panel_relwidth, relheight=1)
        self.right_frame_ref = right_frame
        
        # Scrollable info area
        self.canvas_info = tk.Canvas(right_frame, bg="#34495e", highlightthickness=0)
        scrollbar = tk.Scrollbar(right_frame, orient="vertical", command=self.canvas_info.yview)
        scrollable_frame = tk.Frame(self.canvas_info, bg="#34495e")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas_info.configure(scrollregion=self.canvas_info.bbox("all"))
        )
        
        self.canvas_window = self.canvas_info.create_window((0, 0), window=scrollable_frame, anchor="nw")
        self.canvas_info.configure(yscrollcommand=scrollbar.set)
        
        # Make the scrollable frame responsive to canvas width
        self.canvas_info.bind("<Configure>", self._on_canvas_configure)
        
        # Bind mouse wheel events for scrolling
        self.canvas_info.bind("<MouseWheel>", self._on_mousewheel)  # Windows
        self.canvas_info.bind("<Button-4>", self._on_mousewheel)    # Linux scroll up
        self.canvas_info.bind("<Button-5>", self._on_mousewheel)    # Linux scroll down
        scrollable_frame.bind("<MouseWheel>", self._on_mousewheel)  # Windows
        scrollable_frame.bind("<Button-4>", self._on_mousewheel)    # Linux scroll up
        scrollable_frame.bind("<Button-5>", self._on_mousewheel)    # Linux scroll down
        
        self.canvas_info.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Info labels
        self.info_labels = {}
        
        # GAME STATUS - 2 columns
        title_status = tk.Label(
            scrollable_frame,
            text="═ GAME STATUS ═",
            font=("Arial", 11, "bold"),
            bg="#34495e",
            fg="#2ecc71"
        )
        title_status.pack(fill=tk.X, padx=3, pady=2)
        
        status_frame = tk.Frame(scrollable_frame, bg="#34495e")
        status_frame.pack(fill=tk.X, padx=3, pady=3)
        
        # Left column
        left_col = tk.Frame(status_frame, bg="#34495e")
        left_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        for text, key in [("Score:", "score"), ("Position:", "position"), ("Direction:", "direction")]:
            frame = tk.Frame(left_col, bg="#34495e")
            frame.pack(fill=tk.X, pady=1)
            tk.Label(frame, text=text, font=("Arial", 10, "bold"), bg="#34495e", fg="#ecf0f1", anchor="w", width=11).pack(side=tk.LEFT)
            value = tk.Label(frame, text="", font=("Arial", 10), bg="#34495e", fg="#f39c12", anchor="w")
            value.pack(side=tk.LEFT, padx=(2, 0), fill=tk.X, expand=True)
            self.info_labels[key] = value
        
        # Right column
        right_col = tk.Frame(status_frame, bg="#34495e")
        right_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(3, 0))
        
        for text, key in [("Gold:", "gold"), ("Arrows:", "arrows"), ("Status:", "status")]:
            frame = tk.Frame(right_col, bg="#34495e")
            frame.pack(fill=tk.X, pady=4)
            tk.Label(frame, text=text, font=("Arial", 10, "bold"), bg="#34495e", fg="#ecf0f1", anchor="w", width=11).pack(side=tk.LEFT)
            value = tk.Label(frame, text="", font=("Arial", 10), bg="#34495e", fg="#f39c12", anchor="w")
            value.pack(side=tk.LEFT, padx=(2, 0), fill=tk.X, expand=True)
            self.info_labels[key] = value
        
        # 5 SENSES - 2 columns
        title_senses = tk.Label(
            scrollable_frame,
            text="═ 5 SENSES ═",
            font=("Arial", 11, "bold"),
            bg="#34495e",
            fg="#2ecc71"
        )
        title_senses.pack(fill=tk.X, padx=3, pady=2)
        
        senses_frame = tk.Frame(scrollable_frame, bg="#34495e")
        senses_frame.pack(fill=tk.X, padx=3, pady=3)
        
        # Left senses
        left_senses = tk.Frame(senses_frame, bg="#34495e")
        left_senses.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        for text, key in [("🔴 Stench:", "stench"), ("🟡 Breeze:", "breeze"), ("🟢 Glitter:", "glitter")]:
            frame = tk.Frame(left_senses, bg="#34495e")
            frame.pack(fill=tk.X, pady=1)
            tk.Label(frame, text=text, font=("Arial", 10, "bold"), bg="#34495e", fg="#ecf0f1", anchor="w", width=13).pack(side=tk.LEFT)
            value = tk.Label(frame, text="", font=("Arial", 10), bg="#34495e", fg="#f39c12", anchor="w")
            value.pack(side=tk.LEFT, padx=(2, 0), fill=tk.X, expand=True)
            self.info_labels[key] = value
        
        # Right senses
        right_senses = tk.Frame(senses_frame, bg="#34495e")
        right_senses.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(3, 0))
        
        for text, key in [("🟠 Bump:", "bump"), ("🟣 Scream:", "scream")]:
            frame = tk.Frame(right_senses, bg="#34495e")
            frame.pack(fill=tk.X, pady=1)
            tk.Label(frame, text=text, font=("Arial", 10, "bold"), bg="#34495e", fg="#ecf0f1", anchor="w", width=13).pack(side=tk.LEFT)
            value = tk.Label(frame, text="", font=("Arial", 10), bg="#34495e", fg="#f39c12", anchor="w")
            value.pack(side=tk.LEFT, padx=(2, 0), fill=tk.X, expand=True)
            self.info_labels[key] = value
        
        # LAST EVENT
        title_event = tk.Label(
            scrollable_frame,
            text="═ LAST EVENT ═",
            font=("Arial", 11, "bold"),
            bg="#34495e",
            fg="#2ecc71"
        )
        title_event.pack(fill=tk.X, padx=3, pady=2)
        
        event_frame = tk.Frame(scrollable_frame, bg="#34495e")
        event_frame.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)
        
        tk.Label(event_frame, text="Event:", font=("Arial", 10, "bold"), bg="#34495e", fg="#ecf0f1").pack(anchor="w")
        value = tk.Label(event_frame, text="", font=("Arial", 11), bg="#34495e", fg="#f39c12", justify=tk.LEFT)
        value.pack(fill=tk.BOTH, expand=True, pady=(2, 0))
        self.info_labels["feedback"] = value
        
        # CONTROLS TITLE
        title_controls = tk.Label(
            scrollable_frame,
            text="═ CONTROLS ═",
            font=("Arial", 11, "bold"),
            bg="#34495e",
            fg="#2ecc71"
        )
        title_controls.pack(fill=tk.X, padx=3, pady=2)
        
        # Control buttons frame
        button_frame = tk.Frame(scrollable_frame, bg="#34495e")
        button_frame.pack(fill=tk.BOTH, expand=True, padx=3, pady=(3, 3))
        
        # Movement
        tk.Button(
            button_frame,
            text="↑ Forward (↑)",
            command=self.move_forward,
            bg="#3498db",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=1,
            pady=2
        ).pack(pady=2, fill=tk.BOTH, expand=True)
        
        hori = tk.Frame(button_frame, bg="#34495e")
        hori.pack(pady=6, fill=tk.BOTH, expand=True)
        
        tk.Button(
            hori,
            text="← Left",
            command=self.turn_left,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=1,
            pady=2
        ).pack(side=tk.LEFT, padx=1, fill=tk.BOTH, expand=True)
        
        tk.Button(
            hori,
            text="Right →",
            command=self.turn_right,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=1,
            pady=2
        ).pack(side=tk.LEFT, padx=1, fill=tk.BOTH, expand=True)
        
        # Actions
        tk.Button(
            button_frame,
            text="💰 Grab Gold",
            command=self.grab_gold,
            bg="#27ae60",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=1,
            pady=2
        ).pack(pady=2, fill=tk.BOTH, expand=True)
        
        tk.Button(
            button_frame,
            text="🔊 Shoot Arrow",
            command=self.shoot_arrow,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=1,
            pady=2
        ).pack(pady=2, fill=tk.BOTH, expand=True)
        
        tk.Button(
            button_frame,
            text="🏃 Climb Out",
            command=self.climb_out,
            bg="#9b59b6",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=1,
            pady=2
        ).pack(pady=2, fill=tk.BOTH, expand=True)
        
        tk.Button(
            button_frame,
            text="🎮 New Game",
            command=self.new_game,
            bg="#f39c12",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=1,
            pady=2
        ).pack(pady=2, fill=tk.BOTH, expand=True)
        
        tk.Button(
            button_frame,
            text="❌ Quit",
            command=self.root.quit,
            bg="#c0392b",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=1,
            pady=2
        ).pack(pady=2, fill=tk.BOTH, expand=True)
        
        # Keyboard bindings
        self.root.bind('<Up>', lambda e: self.move_forward())
        self.root.bind('<Left>', lambda e: self.turn_left())
        self.root.bind('<Right>', lambda e: self.turn_right())
        self.root.bind('g', lambda e: self.grab_gold())
        self.root.bind('s', lambda e: self.shoot_arrow())
        self.root.bind('c', lambda e: self.climb_out())
        self.root.bind('n', lambda e: self.new_game())
        
        # Set focus to root window to ensure keyboard events are captured
        self.root.focus()
        self.root.focus_set()
    
    def _on_canvas_configure(self, event):
        """Update the width of the scrollable frame and its contents"""
        # 1. Update frame width to match canvas
        self.canvas_info.itemconfig(self.canvas_window, width=event.width)
        
        # 2. Update wrap length for feedback label (with some margin)
        if "feedback" in self.info_labels:
            self.info_labels["feedback"].configure(wraplength=event.width - 20)
    
    def _on_content_frame_resize(self, event):
        """Update divider position when content frame is resized"""
        if hasattr(self, 'divider'):
            self.divider.place(relx=self.left_panel_relwidth, y=0, relheight=1, width=8)
            if hasattr(self, 'right_frame_ref'):
                self.right_frame_ref.place(x=0, y=0, relx=self.left_panel_relwidth, 
                                          relwidth=1-self.left_panel_relwidth, relheight=1)
    
    def _start_drag(self, event):
        """Start dragging the divider"""
        self.is_dragging = True
        self.drag_start_x = event.x_root
    
    def _dragging(self, event):
        """Handle divider dragging"""
        if not self.is_dragging:
            return
        
        # Calculate new position
        delta_x = event.x_root - self.drag_start_x
        content_width = self.content_frame.winfo_width()
        
        if content_width <= 0:
            return
        
        # Calculate new relative width for left panel (min 20%, max 80%)
        new_relwidth = self.left_panel_relwidth + delta_x / content_width
        new_relwidth = max(0.2, min(0.8, new_relwidth))
        
        # Update positions
        self.left_panel_relwidth = new_relwidth
        self.left_frame.place(relwidth=self.left_panel_relwidth, relheight=1, x=0, y=0)
        self.divider.place(relx=self.left_panel_relwidth, y=0, relheight=1, width=8)
        self.right_frame_ref.place(x=0, y=0, relx=self.left_panel_relwidth, 
                                   relwidth=1-self.left_panel_relwidth, relheight=1)
        
        self.drag_start_x = event.x_root
    
    def _end_drag(self, event):
        """Stop dragging the divider"""
        self.is_dragging = False
    
    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling for the right panel"""
        # Determine scroll direction
        if event.num == 5 or event.delta < 0:
            # Scroll down
            self.canvas_info.yview_scroll(3, "units")
        elif event.num == 4 or event.delta > 0:
            # Scroll up
            self.canvas_info.yview_scroll(-3, "units")
        return "break"  # Prevent event from propagating
    
    def draw_grid(self):
        """Draw the game grid"""
        self.canvas.delete("all")
        
        # Draw grid cells
        for row in range(1, 5):
            for col in range(1, 5):
                x1 = self.MARGIN + (col - 1) * self.CELL_SIZE
                y1 = self.MARGIN + (4 - row) * self.CELL_SIZE
                x2 = x1 + self.CELL_SIZE
                y2 = y1 + self.CELL_SIZE
                
                # Color cell
                fill_color = "#444"
                if (col, row) == self.game.state.agent_pos:
                    fill_color = "#2ecc71"
                elif (col, row) in self.game.state.pits:
                    fill_color = "#34495e"
                elif (col, row) == self.game.state.wumpus_pos and self.game.state.wumpus_alive:
                    fill_color = "#c0392b"
                elif (col, row) == self.game.state.gold_pos:
                    fill_color = "#f39c12"
                
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill_color, outline="#7f8c8d", width=2)
                
                # Draw symbols
                text_x = x1 + self.CELL_SIZE // 2
                text_y = y1 + self.CELL_SIZE // 2
                
                if (col, row) == self.game.state.agent_pos:
                    # Draw robot (slightly smaller to fit indicator)
                    self.canvas.create_text(text_x, text_y, text="🤖", font=("Arial", 50))
                    
                    # Draw direction indicator arrow
                    direction = self.game.state.agent_direction
                    indicator_config = {
                        Direction.RIGHT: ("➤", text_x + 35, text_y),
                        Direction.UP:    ("▲", text_x, text_y - 35),
                        Direction.LEFT:  ("◄", text_x - 35, text_y),
                        Direction.DOWN:  ("▼", text_x, text_y + 35)
                    }
                    icon, arrow_x, arrow_y = indicator_config[direction]
                    self.canvas.create_text(arrow_x, arrow_y, text=icon, font=("Arial", 18, "bold"), fill="white")
                elif (col, row) in self.game.state.pits:
                    self.canvas.create_text(text_x, text_y, text="⚫", font=("Arial", 60))
                elif (col, row) == self.game.state.wumpus_pos and self.game.state.wumpus_alive:
                    self.canvas.create_text(text_x, text_y, text="🐉", font=("Arial", 60))
                elif (col, row) == self.game.state.gold_pos:
                    self.canvas.create_text(text_x, text_y, text="💰", font=("Arial", 60))
                
                # Cell coordinates
                coord_text = f"[{col},{row}]"
                self.canvas.create_text(x2 - 20, y2 - 12, text=coord_text, font=("Arial", 10), fill="#95a5a6")
    
    def update_display(self):
        """Update all display elements"""
        self.draw_grid()
        
        state = self.game.state
        
        # Update status
        self.info_labels['score'].config(text=str(state.score))
        self.info_labels['position'].config(text=f"[{state.agent_pos[0]}, {state.agent_pos[1]}]")
        
        direction_names = {
            Direction.RIGHT: "→ Right",
            Direction.LEFT: "← Left",
            Direction.UP: "↑ Up",
            Direction.DOWN: "↓ Down"
        }
        self.info_labels['direction'].config(text=direction_names[state.agent_direction])
        self.info_labels['gold'].config(text="✓ Have Gold" if state.agent_has_gold else "✗ No Gold")
        self.info_labels['arrows'].config(text=str(state.agent_arrow_count))
        
        if state.game_over:
            if state.victory:
                status_text = "🎉 VICTORY!"
                self.info_labels['status'].config(text=status_text, fg="#2ecc71")
            else:
                status_text = "💀 GAME OVER"
                self.info_labels['status'].config(text=status_text, fg="#e74c3c")
        else:
            self.info_labels['status'].config(text="🎮 Playing", fg="#3498db")
        
        # Get sensors
        sensors = self.game.get_sensor_data()
        
        # 1. STENCH
        stench_text = "🔴 YES - Wumpus nearby!" if sensors['stench'] else "✗ Safe"
        stench_color = "#e74c3c" if sensors['stench'] else "#95a5a6"
        self.info_labels['stench'].config(text=stench_text, fg=stench_color)
        
        # 2. BREEZE
        breeze_text = "🟡 YES - Pit nearby!" if sensors['breeze'] else "✗ Safe"
        breeze_color = "#f39c12" if sensors['breeze'] else "#95a5a6"
        self.info_labels['breeze'].config(text=breeze_text, fg=breeze_color)
        
        # 3. GLITTER
        glitter_text = "🟢 YES - Gold here!" if sensors['glitter'] else "✗ No"
        glitter_color = "#2ecc71" if sensors['glitter'] else "#95a5a6"
        self.info_labels['glitter'].config(text=glitter_text, fg=glitter_color)
        
        # 4. BUMP
        bump_detected = state.last_event_type == "bump"
        bump_text = "🟠 YES - Just hit!" if bump_detected else "✗ No"
        bump_color = "#e67e22" if bump_detected else "#95a5a6"
        self.info_labels['bump'].config(text=bump_text, fg=bump_color)
        
        # Play wall sound if bump
        if bump_detected:
            threading.Thread(target=self.play_wall_sound, daemon=True).start()
        
        # 5. SCREAM
        scream_detected = state.last_event_type == "scream"
        scream_text = "🟣 YES - Heard it!" if scream_detected else "✗ No"
        scream_color = "#9b59b6" if scream_detected else "#95a5a6"
        self.info_labels['scream'].config(text=scream_text, fg=scream_color)
        
        # Feedback
        feedback_text = state.last_feedback
        feedback_color = "#f39c12"
        if state.last_event_type in ["death_pit", "death_wumpus"]:
            feedback_color = "#e74c3c"
        elif state.last_event_type == "victory":
            feedback_color = "#2ecc71"
        elif state.last_event_type == "bump":
            feedback_color = "#e67e22"
        elif state.last_event_type == "scream":
            feedback_color = "#9b59b6"
        elif state.last_event_type == "gold_found":
            feedback_color = "#2ecc71"
        
        self.info_labels['feedback'].config(text=feedback_text, fg=feedback_color)
    
    def move_forward(self):
        """Handle move forward"""
        if self.game.state.game_over:
            return
        self.game.move_forward()
        self.update_display()
        
        # Show defeat animation if died
        if self.game.state.game_over and not self.game.state.victory:
            self.show_defeat_animation(self.game.state.death_reason)
    
    def turn_left(self):
        """Turn left"""
        if self.game.state.game_over:
            return
        self.game.turn_left()
        self.update_display()
    
    def turn_right(self):
        """Turn right"""
        if self.game.state.game_over:
            return
        self.game.turn_right()
        self.update_display()
    
    def grab_gold(self):
        """Grab gold"""
        if self.game.state.game_over:
            return
        success, message = self.game.grab_gold()
        if success:
            self.play_gold_grab_sound()
            self.show_gold_grabbed_animation()
        self.update_display()
    
    def shoot_arrow(self):
        """Shoot arrow"""
        if self.game.state.game_over:
            return
        success, message = self.game.shoot_arrow()
        if success:
            messagebox.showinfo("🔊 SCREAM!", message)
        else:
            messagebox.showinfo("Arrow", "Arrow flew into darkness...")
        self.update_display()
    
    def climb_out(self):
        """Climb out"""
        if self.game.state.game_over:
            return
        success, message = self.game.climb_out()
        self.update_display()
        
        if self.game.state.game_over:
            if self.game.state.victory:
                self.show_victory_animation()
            else:
                messagebox.showwarning("Exit", message)
    
    def play_wall_sound(self):
        """Play wall bump sound"""
        try:
            winsound.Beep(800, 200)
            winsound.Beep(600, 150)
        except:
            pass
    
    def play_victory_sound(self):
        """Play victory sound"""
        try:
            winsound.Beep(523, 150)
            winsound.Beep(659, 150)
            winsound.Beep(784, 300)
        except:
            pass
    
    def play_defeat_sound(self):
        """Play defeat sound"""
        try:
            winsound.Beep(400, 300)
            winsound.Beep(300, 300)
            winsound.Beep(200, 500)
        except:
            pass
    
    def show_victory_animation(self):
        """Show modern victory overlay"""
        self._show_modern_popup(
            title="🏆 VICTORY!",
            subtitle="YOU FOUND THE GOLD AND ESCAPED!",
            score=self.game.state.score,
            bg_color="#1e272e",
            accent_color="#2ecc71",
            icon="✨ 🏆 ✨",
            is_victory=True
        )
        threading.Thread(target=self.play_victory_sound, daemon=True).start()
    
    def show_defeat_animation(self, reason=""):
        """Show modern defeat overlay"""
        if "pit" in reason.lower():
            subtitle = "YOU FELL INTO A DARK PIT!"
        elif "wumpus" in reason.lower():
            subtitle = "THE WUMPUS ATE YOU!"
        else:
            subtitle = "BETTER LUCK NEXT TIME!"
            
        self._show_modern_popup(
            title="💀 GAME OVER",
            subtitle=subtitle,
            score=self.game.state.score,
            bg_color="#1b1b1b",
            accent_color="#e74c3c",
            icon="☠️ ☠️ ☠️",
            is_victory=False
        )
        threading.Thread(target=self.play_defeat_sound, daemon=True).start()
    
    def play_gold_grab_sound(self):
        """Play sound when grabbing gold"""
        try:
            winsound.Beep(784, 150)
            winsound.Beep(880, 150)
            winsound.Beep(988, 300)
        except:
            pass
    
    def show_gold_grabbed_animation(self):
        """Show modern gold grabbed overlay"""
        self._show_modern_popup(
            title="✨ GOLD FOUND!",
            subtitle="TREASURE SECURED! NOW ESCAPE!",
            score=self.game.state.score,
            bg_color="#1e272e",
            accent_color="#f39c12",
            icon="💰 💰 💰",
            is_victory=None # None means just an info popup
        )
        threading.Thread(target=self.play_gold_grab_sound, daemon=True).start()

    def _show_modern_popup(self, title, subtitle, score, bg_color, accent_color, icon, is_victory):
        """Helper to create a sleek, borderless modern popup"""
        popup = tk.Toplevel(self.root)
        popup.overrideredirect(True)
        popup.attributes('-topmost', True)
        popup.configure(bg=bg_color, highlightthickness=2, highlightbackground=accent_color)
        
        # Center the popup
        width, height = 500, 350
        x = self.root.winfo_x() + (self.root.winfo_width() - width) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - height) // 2
        popup.geometry(f"{width}x{height}+{x}+{y}")
        
        main_container = tk.Frame(popup, bg=bg_color)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title with bold modern font
        tk.Label(main_container, text=title, font=("Helvetica", 28, "bold"), 
                 bg=bg_color, fg=accent_color).pack(pady=(10, 5))
        
        # Icon/Emoji
        tk.Label(main_container, text=icon, font=("Arial", 40), 
                 bg=bg_color).pack(pady=10)
        
        # Subtitle/Reason
        tk.Label(main_container, text=subtitle, font=("Helvetica", 14), 
                 bg=bg_color, fg="#ecf0f1", wraplength=400).pack(pady=5)
        
        # Score readout
        tk.Label(main_container, text=f"CURRENT SCORE: {score}", font=("Courier", 12, "bold"), 
                 bg=bg_color, fg="#bdc3c7").pack(pady=10)
        
        # Buttons frame
        btn_frames = tk.Frame(main_container, bg=bg_color)
        btn_frames.pack(side=tk.BOTTOM, pady=20, fill=tk.X)
        
        def restart():
            popup.destroy()
            self.new_game()

        def close():
            popup.destroy()
            
        btn_restart = tk.Button(btn_frames, text="🎮 PLAY AGAIN", command=restart,
                                bg=accent_color, fg="white", font=("Arial", 11, "bold"),
                                relief=tk.FLAT, padx=20, pady=8, cursor="hand2")
        btn_restart.pack(side=tk.LEFT, expand=True, padx=10)
        
        btn_close = tk.Button(btn_frames, text="❌ CLOSE", command=close,
                             bg="#34495e", fg="#ecf0f1", font=("Arial", 11, "bold"),
                             relief=tk.FLAT, padx=20, pady=8, cursor="hand2")
        btn_close.pack(side=tk.LEFT, expand=True, padx=10)
        
        # Simple pop-in animation effect
        popup.attributes("-alpha", 0.0)
        def fade_in(alpha=0.0):
            if alpha < 1.0:
                alpha += 0.1
                popup.attributes("-alpha", alpha)
                popup.after(30, lambda: fade_in(alpha))
        fade_in()
    
    def new_game(self):
        """Start new game seamlessly"""
        self.game = WumpusWorldGame()
        self.update_display()


def main():
    """Main entry point"""
    root = tk.Tk()
    ui = WumpusWorldUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
