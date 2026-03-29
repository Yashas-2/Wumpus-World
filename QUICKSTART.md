## 🎮 QUICK START GUIDE

### 1️⃣ Run the Game

```bash
cd "e:\Wumpus World"
python wumpus_world_game.py
```

### 2️⃣ Understand Your Starting Position
- You're at **[1,1]** (bottom-left) facing **right →**
- Gold 💰 is somewhere in the cave
- Wumpus 👹 is in a random room (but not yours)
- Pits 🕳️ might be anywhere

### 3️⃣ Learn to Sense the Environment
When you move, check the sensors:
- **💨 Breeze** = Pit nearby → Don't go that way!
- **💨 Stench** = Wumpus nearby → Use arrow or avoid
- **✨ Glitter** = Gold in this cell → Grab it!

### 4️⃣ Basic Movement
```
Use Arrow Keys or Buttons:
↑ = Move forward in current direction
← = Turn left 90°
→ = Turn right 90°
```

### 5️⃣ Example Game Play

**Step 1: Explore Safely**
```
Start at [1,1]
Move forward → Now at [2,1]
No breeze, no stench → Safe!
Turn right to face up
Move forward → Now at [2,2]
```

**Step 2: Detect Dangers**
```
At [2,2], you sense breeze
→ Pit is adjacent
→ Don't move forward to [3,2]
→ Try different direction
```

**Step 3: Find Gold**
```
At [3,3], you see glitter ✨
→ Press G to grab gold
→ Gold is now in your inventory
```

**Step 4: Escape**
```
Found gold, now must return to [1,1]
Navigate back carefully
Reach [1,1] with gold
Press C to climb out
🎉 YOU WIN!
```

### 6️⃣ Keyboard Controls Quick Reference

| Key | Action |
|-----|--------|
| ↑ or Click "↑ Forward" | Move forward |
| ← or Click "← Left" | Turn left |
| → or Click "Right →" | Turn right |
| G | Grab gold |
| S | Shoot arrow (one-time use!) |
| C | Climb out (at [1,1] only) |
| N | New game |

### 7️⃣ Important Rules

✅ **CAN DO**
- Move in empty rooms
- Grab gold when in same room
- Turn without cost penalty
- Shoot arrow at Wumpus
- Climb out only from [1,1]

❌ **CANNOT DO**
- Leave grid (walls block you)
- Grab gold twice
- Shoot multiple arrows (only 1)
- Climb from anywhere except [1,1]

### 8️⃣ Scoring

```
Find Gold        = +1000 points
Escape with Gold = WIN 🎉
Fall in Pit      = -1000 points (LOSE)
Eaten by Wumpus  = -1000 points (LOSE)
Each move/turn   = -1 point
Shoot arrow      = -10 points
```

### 9️⃣ Quick Strategies

**Conservative Play** (Safest)
```
1. Move step by step
2. If no sensors trigger, continue
3. If breeze detected, mark as danger
4. Only explore safe adjacent cells
5. Map out safe vs dangerous areas
6. Find gold in safe area
7. Navigate back to start
```

**Aggressive Play** (Faster)
```
1. Move boldly in one direction
2. On danger sensor, backtrack
3. Try another path
4. Use arrow immediately when
   you sense Wumpus
5. Rush to gold
6. Speed back to start
```

**Logical Play** (Optimal)
```
1. Remember every sensor reading
2. Mark cells as safe/dangerous
3. Use logic to infer pit locations
4. Avoid already-triggered cells
5. Plan route before moving
```

### 🔟 Common Situations

**Breeze in Multiple Cells**
→ Pits likely between marked cells
→ Avoid those areas if possible

**No Breeze After Exploring**
→ Those directions are definitely safe
→ Confidence increases

**Stench Appears**
→ Wumpus is adjacent
→ Option 1: Shoot arrow
→ Option 2: Backtrack to safety

**Found Gold Early**
→ Don't rush to climb out
→ Explore more carefully
→ Ensure safe route back
→ Then head to [1,1]

### 🎯 Winning Strategy

```
Step 1: Explore [1,1] and neighbors
        Learn which directions are safe
        
Step 2: Map safe zones
        Remember all sensor data
        
Step 3: Explore expanding outward
        Always from known safe anchor
        
Step 4: Find gold location
        Look for glitter signal
        
Step 5: Plan escape route
        Back to [1,1] before climbing
        
Step 6: Execute plan
        Move gold to [1,1]
        Climb out
        🎉 VICTORY!
```

### 📊 What Each Panel Shows

**Left Side - The Cave**
- Green cell = Your position (Agent)
- Orange cell = Gold location
- Red cell = Wumpus location
- Dark cell = Pit
- Symbols show what's in each room

**Right Side - Info Panel**
```
Score:    Your current points
Position: [X, Y] coordinates
Direction: ↑↓←→ way you're facing
Gold:     Have it? Yes/No
Arrows:   Count remaining
Status:   What's happening
Sensors:  What you detect now
```

### 💡 Pro Tips

1. **Move slowly** - Each step gives you new data
2. **Remember patterns** - Three cells with breeze may mean one pit
3. **Save the arrow** - Only use if really sure it hits Wumpus
4. **Mark mentally** - Keep track of visited safe cells
5. **Use edge strategy** - Hug walls if lost, explore from edges
6. **Plan backtracking** - Know your way back before going forward
7. **Check sensors often** - They're your only guide
8. **Estimate probabilities** - Where MUST the pit be?

### 🎮 Advanced: Think Like an AI

The Wumpus World teaches **Logical Inference**:

```
Fact: Breeze in [2,2]
Fact: No Breeze in [2,1]
Conclusion: Pit is NOT adjacent to [2,1]

Fact: Stench in [3,2]
Fact: No Stench in [2,2]
Conclusion: Wumpus is ONLY in [3,3] or [4,2]

This is LOGICAL REASONING!
```

### 🏆 Challenge Modes

**Speed Run**: Complete game in fewest moves
**Minimum Score**: Win with least point loss
**Perfect Route**: Map entire cave before getting gold
**Arrow Accuracy**: Kill Wumpus with one shot
**No Backtrack**: Never visit same cell twice (hard!)

### ❓ If Stuck

1. **Restart** - Press N for new clean game
2. **Explore all directions** - Don't get boxed by one signal
3. **Be patient** - Explore methodically
4. **Learn from death** - Next attempt use that knowledge
5. **Try different paths** - No single "right" way
6. **Watch sensors** - They always tell the truth

---

**Ready? Let's Go! 🚀**

Launch the game and see if you can find the gold and escape!
Remember: **Logic will set you free.**
