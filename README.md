# Rubik's Cube Solver - Learning Guide

## 📚 What You'll Learn

This project teaches you:
1. **Object-Oriented Programming** - How to model real-world objects in code
2. **Data Structures** - Using dictionaries and lists effectively
3. **Algorithms** - Search algorithms (BFS) and problem-solving
4. **State Management** - Tracking and manipulating complex state
5. **Software Engineering** - Clean code, documentation, testing

---

## 🏗️ Project Structure

```
rubiks_cube.py
├── RubiksCube class      - The cube itself (data + operations)
├── RubiksSolver class    - The solving algorithm
└── Demo functions        - Examples and interactive mode
```

---

## 🎯 Core Concepts Explained

### 1. **How We Represent the Cube**

Think of it like this: instead of a physical 3D cube, we store it as 6 separate faces:

```
cube = {
    'U': ['W', 'W', 'W', 'W', 'W', 'W', 'W', 'W', 'W'],  # Up (9 white stickers)
    'D': ['Y', 'Y', 'Y', 'Y', 'Y', 'Y', 'Y', 'Y', 'Y'],  # Down (9 yellow)
    'F': ['G', 'G', 'G', 'G', 'G', 'G', 'G', 'G', 'G'],  # Front (9 green)
    'B': ['B', 'B', 'B', 'B', 'B', 'B', 'B', 'B', 'B'],  # Back (9 blue)
    'L': ['O', 'O', 'O', 'O', 'O', 'O', 'O', 'O', 'O'],  # Left (9 orange)
    'R': ['R', 'R', 'R', 'R', 'R', 'R', 'R', 'R', 'R']   # Right (9 red)
}
```

Each face is a list of 9 colors, indexed like this:
```
0 1 2
3 4 5
6 7 8
```

### 2. **How Moves Work**

When you turn the Right face clockwise (move "R"), two things happen:

**A. The face itself rotates:**
```
Before:        After:
0 1 2          6 3 0
3 4 5    -->   7 4 1
6 7 8          8 5 2
```

**B. Adjacent pieces shift:**
The right column of Front face → goes to right column of Up face
The right column of Up face → goes to right column of Back face (reversed)
And so on...

This is why the code has those complex index manipulations!

### 3. **The Solving Algorithm (BFS)**

**Breadth-First Search** explores all possible moves systematically:

```
Start: Scrambled cube
├── Try move R → new state 1
├── Try move R' → new state 2
├── Try move L → new state 3
...
└── Continue until solved!
```

**Why it's slow:**
- After 1 move: 12 possible states (12 different moves)
- After 2 moves: 12 × 12 = 144 states
- After 3 moves: 12 × 12 × 12 = 1,728 states
- After 10 moves: 12^10 = 61,917,364,224 states!

That's why we only solve very simple scrambles with this approach.

---

## 🚀 How to Run

### Option 1: Run All Demos
```bash
python rubiks_cube.py
```

This will:
1. Show you basic moves in action
2. Demonstrate scrambling
3. Solve a simple 2-move scramble
4. Offer interactive mode

### Option 2: Use as a Library
```python
from rubiks_cube import RubiksCube, RubiksSolver

# Create a cube
cube = RubiksCube()

# Make some moves
cube.apply_move('R')
cube.apply_move('U')
cube.apply_move("R'")
cube.apply_move("U'")

# Check if solved
print(cube.is_solved())  # True

# Scramble it
scramble = cube.scramble(5)
print(f"Scrambled: {scramble}")

# Try to solve
solver = RubiksSolver(cube)
solution = solver.solve_bfs(max_depth=5)
if solution:
    print(f"Solution: {' '.join(solution)}")
```

---

## 🎮 Interactive Mode Commands

```
Commands you can use:
  R, L, U, D, F, B       - Basic moves (clockwise)
  R', L', U', D', F', B' - Counter-clockwise moves
  scramble               - Scramble the cube
  solve                  - Attempt to solve
  reset                  - Start over with solved cube
  quit                   - Exit
```

**Example session:**
```
> R
[Cube display with R applied]

> U
[Cube display with U applied]

> R'
[Cube display with R' applied]

> solve
Attempting to solve...
Solution found: U'
```

---

## 💡 Key Learning Points

### 1. **Face Rotation Logic**
```python
def _rotate_face_clockwise(self, face):
    # This is a clever mapping!
    # Position 0 goes to position 2
    # Position 1 goes to position 5
    # Position 2 goes to position 8
    # And so on...
    return [
        face[6], face[3], face[0],
        face[7], face[4], face[1],
        face[8], face[5], face[2]
    ]
```

**Why this works:** Draw it out on paper! You'll see the pattern.

### 2. **Adjacent Piece Movement**
```python
def move_R(self):
    # Save what will be overwritten
    temp = [self.faces['F'][2], self.faces['F'][5], self.faces['F'][8]]
    
    # Now shift pieces around
    # Front -> Up
    self.faces['F'][2] = self.faces['D'][2]
    # ... and so on
```

**Key insight:** We need to save pieces before overwriting them!

### 3. **State Hashing**
```python
def get_state_hash(self):
    state = ""
    for face in ['U', 'D', 'F', 'B', 'L', 'R']:
        state += "".join(self.faces[face])
    return state
```

**Why:** To check if we've seen this cube configuration before (avoid infinite loops!)

---

## 🔬 Experiments to Try

### Beginner Level
1. **Verify moves are reversible:**
   ```python
   cube = RubiksCube()
   cube.apply_move('R')
   cube.apply_move("R'")
   print(cube.is_solved())  # Should be True!
   ```

2. **See what R4 does:**
   ```python
   cube = RubiksCube()
   cube.apply_algorithm("R R R R")
   print(cube.is_solved())  # Four R's = back to solved!
   ```

### Intermediate Level
3. **Find a 3-move scramble and solve it:**
   ```python
   cube = RubiksCube()
   cube.apply_algorithm("R U F")
   solver = RubiksSolver(cube)
   solution = solver.solve_bfs(max_depth=5)
   ```

4. **Count how many states BFS explores:**
   - Modify the solver to print more statistics
   - Compare 2-move vs 3-move vs 4-move scrambles

### Advanced Level
5. **Implement move optimization:**
   - If solution is "R R R", replace with "R'"
   - If solution is "R R' U", replace with "U"

6. **Add a simple heuristic:**
   - Count misplaced stickers
   - Use this to prioritize which moves to try first

---

## ⚠️ Important Notes

### What This Solver CAN Do:
- ✅ Solve 1-3 move scrambles very quickly
- ✅ Demonstrate how search algorithms work
- ✅ Help you understand the cube's mechanics

### What This Solver CANNOT Do:
- ❌ Solve realistic 20-move scrambles (too slow!)
- ❌ Compete with real solving algorithms
- ❌ Handle deep searches (runs out of memory)

### Why?
Real Rubik's Cube solvers use:
- **Kociemba's Algorithm** (two-phase approach)
- **Pattern Databases** (precomputed optimal solutions)
- **IDA* Search** (smarter than BFS)

Our BFS solver is for **learning**, not production use!

---

## 🎓 Next Steps to Level Up

1. **Add more visualization:**
   - Create a 3D view using matplotlib
   - Add colors to the terminal output

2. **Implement better solving:**
   - Research Kociemba's algorithm
   - Use the `kociemba` Python library
   - Implement IDA* (Iterative Deepening A*)

3. **Add analysis features:**
   - Scramble generator for speedcubing practice
   - Move counter
   - Time how long solves take

4. **Build a GUI:**
   - Use Pygame or Tkinter
   - Make it clickable!

---

## 📖 Helpful Resources

- **Cubing Notation:** https://ruwix.com/the-rubiks-cube/notation/
- **Group Theory:** Understanding why the cube works mathematically
- **Kociemba's Algorithm:** http://kociemba.org/cube.htm
- **Python BFS Tutorial:** Core algorithm we used

---

## 🐛 Debugging Tips

**Problem:** Cube doesn't look right after a move
- **Solution:** Print the cube before and after, check indices carefully

**Problem:** Solver runs forever
- **Solution:** Reduce `max_depth`, make sure cube is only a few moves from solved

**Problem:** "Invalid move" error
- **Solution:** Check your syntax - use `R'` not `R-` for reverse moves

---

## 🤝 Contributing Ideas

Want to improve this project? Try:
- Adding double moves (R2 = R R)
- Implementing slice moves (M, E, S)
- Creating a visual debugger
- Writing unit tests
- Adding documentation for each move

---

**Remember:** The goal isn't to build the world's best solver—it's to understand how algorithms, data structures, and problem-solving come together! 🧩

Have fun, and happy cubing! 🎉