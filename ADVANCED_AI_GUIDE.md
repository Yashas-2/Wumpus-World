## 🚀 Advanced: Building an AI Agent for Wumpus World

This guide explains how to extend the Wumpus World game with autonomous AI agents that can make intelligent decisions.

---

## 📚 Concepts

### 1. The PEAS Model (Agent Specification)

**P**erformance Measure
```python
# Score = Gold retrieved + Escape bonus - Action costs - Penalties
score = 0
score += 1000 if (has_gold and at_start) else 0  # Victory bonus
score -= pit_penalty if fell_in_pit else 0       # Pit penalty
score -= move_cost * moves_made                   # Action cost
```

**E**nvironment
```python
# Partially Observable: Agent doesn't know full cave
# Stochastic: Pits placed randomly
# Sequential: Actions have consequences
# Static: World doesn't change without agent action
# Discrete: Grid-based positions and actions
```

**A**ctuators (Agent Actions)
```python
actions = [
    'move_forward',
    'turn_left',
    'turn_right',
    'grab',
    'shoot',
    'climb'
]
```

**S**ensors (Perceptions)
```python
percepts = {
    'breeze': bool,      # Pit nearby
    'stench': bool,      # Wumpus nearby
    'glitter': bool,     # Gold here
    'bump': bool,        # Hit wall
    'scream': bool       # Arrow hit Wumpus
}
```

---

## 🧠 Agent Types

### Type 1: Reactive Agent (Simple Rule-Based)

Responds to current percepts without memory:

```python
class ReactiveAgent:
    def decide_action(self, percepts):
        if percepts['glitter']:
            return 'grab'
        
        if percepts['stench']:
            return 'shoot'
        
        if percepts['breeze']:
            return 'turn_right'  # Avoid
        
        return 'move_forward'    # Explore
```

**Pros**: Simple, fast
**Cons**: Gets stuck, repeats mistakes

---

### Type 2: Reflex Agent with State (Logic-Based)

Maintains a knowledge base and uses logical inference:

```python
class LogicalAgent:
    def __init__(self):
        self.safe_cells = set()
        self.dangerous_cells = set()
        self.explored = set()
        self.wumpus_locations = set()
        self.pit_locations = set()
    
    def update_knowledge(self, position, percepts):
        """Update knowledge base with new data"""
        self.explored.add(position)
        
        # Logical inference
        if not percepts['breeze']:
            # No breeze: adjacent cells are safe
            for adj in self.get_adjacent(position):
                if adj not in self.dangerous_cells:
                    self.safe_cells.add(adj)
        else:
            # Breeze: pit in adjacent cells
            for adj in self.get_adjacent(position):
                self.dangerous_cells.add(adj)
        
        if not percepts['stench']:
            # No stench: no wumpus adjacent
            for adj in self.get_adjacent(position):
                if adj not in self.wumpus_locations:
                    # Mark as wumpus-free
                    pass
        else:
            # Stench: wumpus in adjacent cells
            for adj in self.get_adjacent(position):
                self.wumpus_locations.add(adj)
    
    def decide_action(self, position, percepts):
        """Make inferred decision"""
        self.update_knowledge(position, percepts)
        
        if percepts['glitter']:
            return 'grab'
        
        # Find safest adjacent move
        adjacent = self.get_adjacent(position)
        safe_adjacent = [a for a in adjacent if a in self.safe_cells]
        
        if safe_adjacent:
            return 'move_to_safest'
        elif not percepts['stench'] and not percepts['breeze']:
            return 'move_forward'
        else:
            return 'turn_rotate'
```

**Pros**: Learns from mistakes, logical
**Cons**: Limited reasoningcapability

---

### Type 3: Goal-Based Agent (Planning)

Uses pathfinding to reach goal:

```python
class PlanningAgent:
    def __init__(self, game_state):
        self.game = game_state
        self.knowledge_base = KnowledgeBase()
        self.goal = 'escape_with_gold'
        self.plan = []
    
    def search_for_gold(self, current_pos):
        """A* search to find gold"""
        # Use heuristic: Manhattan distance to gold
        visited = set()
        queue = [(current_pos, [])]
        
        while queue:
            pos, path = queue.pop(0)
            
            if pos == self.game.gold_pos:
                return path
            
            if pos in visited:
                continue
            
            visited.add(pos)
            
            for next_pos in self.get_safe_adjacent(pos):
                if next_pos not in visited:
                    new_path = path + [next_pos]
                    queue.append((next_pos, new_path))
        
        return []
    
    def search_back_to_start(self):
        """Plan route back to [1,1]"""
        # Similar A* search with goal = [1,1]
        pass
    
    def decide_action(self, position):
        """Execute planned path"""
        if not self.plan:
            if not self.game.has_gold:
                self.plan = self.search_for_gold(position)
            else:
                self.plan = self.search_back_to_start()
        
        if self.plan:
            next_pos = self.plan.pop(0)
            return self.move_to(next_pos)
        
        if self.game.has_gold and position == (1, 1):
            return 'climb'
```

**Pros**: Optimal pathfinding, goal-oriented
**Cons**: More complex, computationally expensive

---

## 🔧 Implementation Example

### Creating a Custom Agent Class

```python
class MySmartAgent:
    def __init__(self):
        self.position = (1, 1)
        self.direction = Direction.RIGHT
        self.knowledge = {
            'safe': set([(1, 1)]),
            'dangerous': set(),
            'unexplored': set([(i,j) for i in range(1,5) for j in range(1,5)])
        }
        self.has_arrow = True
    
    def perceive(self, percepts):
        """Process sensor data"""
        self.current_percepts = percepts
    
    def reason(self):
        """Make logical decision"""
        # 1. Check immediate threats
        if self.current_percepts['stench'] and self.has_arrow:
            return 'shoot'
        
        # 2. Grab gold if available
        if self.current_percepts['glitter']:
            return 'grab'
        
        # 3. Avoid danger
        if self.current_percepts['breeze']:
            return 'turn_right'  # Explore different direction
        
        # 4. Explore safe areas
        return 'move_forward'
    
    def act(self, game):
        """Execute decided action"""
        decision = self.reason()
        
        if decision == 'move_forward':
            game.move_forward()
        elif decision == 'turn_right':
            game.turn_right()
        elif decision == 'grab':
            game.grab_gold()
        elif decision == 'shoot':
            game.shoot_arrow()
            self.has_arrow = False
```

---

## 📊 Decision Tree vs. FSM vs. Planning

### Decision Tree (Reactive)
```
              START
               |
        Is glitter?
         /         \
       YES          NO
        |            |
      GRAB      Is stench?
                 /      \
               YES       NO
                |         |
             SHOOT   Is breeze?
                      /      \
                    YES      NO
                     |        |
                 TURN RT   MOVE FWD
```

### Finite State Machine (Stateful)
```
         [EXPLORE]
          /  |  \
         /   |   \
    SAFE  FOUND THREAT
     |      |      |
     |    [GRAB]  [SHOOT]
     |      |      |
     └──────┴──────┘
          |
        [RETURN]
          |
        [WIN]
```

### Hierarchical Planning
```
        MAIN_GOAL: Escape with Gold
        |
        ├─ SUB_GOAL_1: Find Gold
        │  ├─ Explore safe cells
        │  ├─ Detect glitter
        │  └─ Navigate to gold
        │
        ├─ SUB_GOAL_2: Grab Gold
        │  └─ Execute grab action
        │
        └─ SUB_GOAL_3: Return & Escape
           ├─ Navigate back to [1,1]
           └─ Climb out
```

---

## 🎤 Knowledge Representation

### Propositional Logic

```python
class KnowledgeBase:
    def __init__(self):
        self.facts = set()
    
    def add_fact(self, fact):
        self.facts.add(fact)
    
    def query(self, fact):
        return fact in self.facts
    
    # Examples:
    kb.add_fact("Safe(1,1)")
    kb.add_fact("HasGold(Agent)")
    kb.add_fact("Adjacent((1,1), (1,2))")
    
    # Inference rules
    if kb.query("Breeze(1,1)"):
        # Then: Pit(1,2) OR Pit(2,1)
        kb.add_fact("Pit(1,2) OR Pit(2,1)")
```

### First-Order Logic

```python
# For all X: If Stench(X) and not Killed(Wumpus):
#   Then Wumpus in Adjacent(X)

# Rules:
# ∀x: Breeze(x) → ∃y: Pit(y) ∧ Adjacent(x,y)
# ∀x: Stench(x) → ∃y: Wumpus(y) ∧ Adjacent(x,y) ∧ Alive(y)
```

---

## 🔍 Pathfinding Algorithms

### Breadth-First Search (BFS)

```python
def bfs_find_gold(start, target):
    """Find shortest path to gold"""
    from collections import deque
    
    queue = deque([(start, [start])])
    visited = {start}
    
    while queue:
        current, path = queue.popleft()
        
        if current == target:
            return path
        
        for neighbor in get_safe_adjacent(current):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))
    
    return None  # No path found
```

### A* Search (Optimal with Heuristic)

```python
import heapq

def a_star_find_goal(start, goal):
    """Find path using A* with Manhattan distance"""
    
    def heuristic(pos):
        # Manhattan distance to goal
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])
    
    open_set = [(heuristic(start), 0, start)]
    came_from = {}
    g_score = {start: 0}
    
    while open_set:
        _, current_g, current = heapq.heappop(open_set)
        
        if current == goal:
            # Reconstruct path
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            return path[::-1]
        
        for neighbor in get_safe_adjacent(current):
            tentative_g = current_g + 1
            
            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score = tentative_g + heuristic(neighbor)
                heapq.heappush(open_set, (f_score, tentative_g, neighbor))
    
    return None  # No path found
```

---

## 📈 Performance Metrics

```python
class AgentEvaluator:
    def evaluate(self, agent_game_results):
        """
        Score components:
        - Optimality: Did agent find optimal solution?
        - Efficiency: How many moves to solution?
        - Robustness: Does it handle all cases?
        - Learning: Does it improve with experience?
        """
        
        metrics = {
            'average_score': sum(r['score'] for r in results) / len(results),
            'win_rate': sum(1 for r in results if r['victory']) / len(results),
            'avg_moves': sum(r['moves'] for r in results) / len(results),
            'efficiency': (1000 / avg_moves) if avg_moves > 0 else 0,
        }
        
        return metrics
```

---

## 🎯 Challenge: Multi-Agent Wumpus World

Extend the game for multiple agents:

```python
class MultiAgentWumpusWorld:
    def __init__(self, num_agents=2):
        self.agents = [MySmartAgent() for _ in range(num_agents)]
        self.game = WumpusWorldGame()
        self.scores = [0] * num_agents
    
    def run_competition(self):
        """Multiple agents compete for gold"""
        # Only one can grab the gold!
        # Agents must plan paths strategically
        
        for agent in self.agents:
            agent.turn()
        
        # Detect if anyone grabbed gold
        # Update scores
        # Check victory conditions
```

---

## 📚 Resources for Further Learning

1. **Search Algorithms**
   - Depth-First Search (DFS)
   - Breadth-First Search (BFS)
   - Iterative Deepening
   - A* Search
   - Greedy Best-First Search

2. **Knowledge & Reasoning**
   - Propositional Logic
   - First-Order Logic
   - Constraint Satisfaction
   - Probability & Bayesian Networks

3. **Decision Making**
   - Game Theory
   - Minimax Algorithm
   - Reinforcement Learning
   - Monte Carlo Tree Search

4. **Textbooks**
   - "Artificial Intelligence: A Modern Approach" by Russell & Norvig
   - "AI Game Engine Programming" by Brian Schwab
   - "Programming Game AI by Example" by Mat Buckland

---

## 🏆 Advanced Challenges

1. **Optimal Solution Finder**
   - Find the BEST path to gold consideration all dangers

2. **Machine Learning Agent**
   - Use Q-learning or neural networks to train agent

3. **Adversarial Wumpus**
   - Wumpus actively hunts the agent

4. **Time Limit Challenges**
   - Complete objective before turns run out

5. **Multiple Gold Pieces**
   - Collect all gold before escaping

6. **Probability-Based Pit Detection**
   - Calculate likelihood of pit in each unexplored cell

7. **Communication Between Agents**
   - Share information in multi-agent version

---

## 💡Example: Full AI Agent Implementation

```python
from enum import Enum

class AgentState(Enum):
    EXPLORING = 1
    HUNTING_GOLD = 2
    RETURNING = 3
    ESCAPING = 4

class AdvancedAgent:
    def __init__(self):
        self.state = AgentState.EXPLORING
        self.knowledge = KnowledgeBase()
        self.inventory = {'gold': False, 'arrow': True}
        self.position_history = []
        self.evidence = []
    
    def update_knowledge_base(self, position, percepts):
        """Maintain and update knowledge"""
        self.evidence.append((position, percepts))
        
        # Logical inference
        if not percepts['breeze']:
            for adj in self.get_adjacent(position):
                self.knowledge.add_fact(f"Safe({adj})")
        
        if percepts['glitter']:
            self.knowledge.add_fact(f"Gold({position})")
            self.state = AgentState.HUNTING_GOLD
    
    def plan_action(self, position):
        """Plan next action based on state"""
        if self.state == AgentState.EXPLORING:
            return self.explore_action(position)
        elif self.state == AgentState.HUNTING_GOLD:
            return self.hunting_action(position)
        elif self.state == AgentState.RETURNING:
            return self.return_action(position)
        else:
            return self.escape_action(position)
    
    def execute(self, game):
        """Execute planned action"""
        action = self.plan_action(game.state.agent_pos)
        
        if action == 'move':
            game.move_forward()
        elif action == 'grab':
            game.grab_gold()
            self.inventory['gold'] = True
            self.state = AgentState.RETURNING
        elif action == 'shoot':
            game.shoot_arrow()
        elif action == 'climb':
            game.climb_out()
```

---

**Happy Agent Building! 🤖🚀**

Create intelligent agents that explore, reason, and triumph in the Wumpus World!
