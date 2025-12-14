"""
Rubik's Cube Solver - Educational Implementation
A complete implementation for learning purposes
"""

import copy
from collections import deque
from typing import Dict, List, Tuple


class RubiksCube:
    """
    Represents a 3x3x3 Rubik's Cube
    
    Face layout (when looking at the cube):
           U U U
           U U U
           U U U
    L L L  F F F  R R R  B B B
    L L L  F F F  R R R  B B B
    L L L  F F F  R R R  B B B
           D D D
           D D D
           D D D
    
    Each face is indexed like this:
    0 1 2
    3 4 5
    6 7 8
    """
    
    def __init__(self):
        """Initialize a solved cube"""
        # Each face is a list of 9 stickers
        # Using colors: W=White, Y=Yellow, G=Green, B=Blue, O=Orange, R=Red
        self.faces = {
            'U': ['W'] * 9,  # Up face (White)
            'D': ['Y'] * 9,  # Down face (Yellow)
            'F': ['G'] * 9,  # Front face (Green)
            'B': ['B'] * 9,  # Back face (Blue)
            'L': ['O'] * 9,  # Left face (Orange)
            'R': ['R'] * 9   # Right face (Red)
        }
    
    def copy(self):
        """Create a deep copy of the cube"""
        new_cube = RubiksCube()
        new_cube.faces = copy.deepcopy(self.faces)
        return new_cube
    
    def __str__(self):
        """String representation for printing"""
        return self.display()
    
    def display(self) -> str:
        """
        Display the cube in a nice unfolded format
        This helps us visualize what's happening
        """
        u, d, f, b, l, r = [self.faces[face] for face in ['U', 'D', 'F', 'B', 'L', 'R']]
        
        output = []
        output.append("      " + " ".join(u[0:3]))
        output.append("      " + " ".join(u[3:6]))
        output.append("      " + " ".join(u[6:9]))
        output.append("")
        
        for i in range(3):
            row = l[i*3:(i+1)*3] + f[i*3:(i+1)*3] + r[i*3:(i+1)*3] + b[i*3:(i+1)*3]
            output.append(" ".join(row))
        
        output.append("")
        output.append("      " + " ".join(d[0:3]))
        output.append("      " + " ".join(d[3:6]))
        output.append("      " + " ".join(d[6:9]))
        
        return "\n".join(output)
    
    def is_solved(self) -> bool:
        """
        Check if the cube is solved
        A cube is solved when each face has all the same color
        """
        for face in self.faces.values():
            # Check if all 9 stickers on this face are the same
            if len(set(face)) != 1:
                return False
        return True
    
    def _rotate_face_clockwise(self, face: List[str]) -> List[str]:
        """
        Rotate a single face 90 degrees clockwise
        
        Before:        After:
        0 1 2          6 3 0
        3 4 5    -->   7 4 1
        6 7 8          8 5 2
        
        Pattern: new position = old[6,3,0,7,4,1,8,5,2]
        """
        return [
            face[6], face[3], face[0],
            face[7], face[4], face[1],
            face[8], face[5], face[2]
        ]
    
    def _rotate_face_counterclockwise(self, face: List[str]) -> List[str]:
        """
        Rotate a single face 90 degrees counter-clockwise
        This is the same as rotating clockwise 3 times!
        """
        # Counter-clockwise = clockwise 3 times
        face = self._rotate_face_clockwise(face)
        face = self._rotate_face_clockwise(face)
        face = self._rotate_face_clockwise(face)
        return face
    
    def move_R(self):
        """
        Rotate Right face clockwise
        This also affects the adjacent pieces on U, F, D, B faces
        """
        # Rotate the R face itself
        self.faces['R'] = self._rotate_face_clockwise(self.faces['R'])
        
        # Save the pieces that will move
        temp = [self.faces['F'][2], self.faces['F'][5], self.faces['F'][8]]
        
        # F -> U
        self.faces['F'][2] = self.faces['D'][2]
        self.faces['F'][5] = self.faces['D'][5]
        self.faces['F'][8] = self.faces['D'][8]
        
        # D -> B (note: B face indices are reversed!)
        self.faces['D'][2] = self.faces['B'][6]
        self.faces['D'][5] = self.faces['B'][3]
        self.faces['D'][8] = self.faces['B'][0]
        
        # B -> U (reversed)
        self.faces['B'][6] = self.faces['U'][2]
        self.faces['B'][3] = self.faces['U'][5]
        self.faces['B'][0] = self.faces['U'][8]
        
        # U -> F (from temp)
        self.faces['U'][2] = temp[0]
        self.faces['U'][5] = temp[1]
        self.faces['U'][8] = temp[2]
    
    def move_R_prime(self):
        """R' (R prime) = R counter-clockwise = R three times"""
        self.move_R()
        self.move_R()
        self.move_R()
    
    def move_L(self):
        """Rotate Left face clockwise"""
        self.faces['L'] = self._rotate_face_clockwise(self.faces['L'])
        
        temp = [self.faces['F'][0], self.faces['F'][3], self.faces['F'][6]]
        
        self.faces['F'][0] = self.faces['U'][0]
        self.faces['F'][3] = self.faces['U'][3]
        self.faces['F'][6] = self.faces['U'][6]
        
        self.faces['U'][0] = self.faces['B'][8]
        self.faces['U'][3] = self.faces['B'][5]
        self.faces['U'][6] = self.faces['B'][2]
        
        self.faces['B'][8] = self.faces['D'][0]
        self.faces['B'][5] = self.faces['D'][3]
        self.faces['B'][2] = self.faces['D'][6]
        
        self.faces['D'][0] = temp[0]
        self.faces['D'][3] = temp[1]
        self.faces['D'][6] = temp[2]
    
    def move_L_prime(self):
        """L' (L prime) = L counter-clockwise"""
        self.move_L()
        self.move_L()
        self.move_L()
    
    def move_U(self):
        """Rotate Up face clockwise"""
        self.faces['U'] = self._rotate_face_clockwise(self.faces['U'])
        
        temp = [self.faces['F'][0], self.faces['F'][1], self.faces['F'][2]]
        
        self.faces['F'][0] = self.faces['R'][0]
        self.faces['F'][1] = self.faces['R'][1]
        self.faces['F'][2] = self.faces['R'][2]
        
        self.faces['R'][0] = self.faces['B'][0]
        self.faces['R'][1] = self.faces['B'][1]
        self.faces['R'][2] = self.faces['B'][2]
        
        self.faces['B'][0] = self.faces['L'][0]
        self.faces['B'][1] = self.faces['L'][1]
        self.faces['B'][2] = self.faces['L'][2]
        
        self.faces['L'][0] = temp[0]
        self.faces['L'][1] = temp[1]
        self.faces['L'][2] = temp[2]
    
    def move_U_prime(self):
        """U' (U prime) = U counter-clockwise"""
        self.move_U()
        self.move_U()
        self.move_U()
    
    def move_D(self):
        """Rotate Down face clockwise"""
        self.faces['D'] = self._rotate_face_clockwise(self.faces['D'])
        
        temp = [self.faces['F'][6], self.faces['F'][7], self.faces['F'][8]]
        
        self.faces['F'][6] = self.faces['L'][6]
        self.faces['F'][7] = self.faces['L'][7]
        self.faces['F'][8] = self.faces['L'][8]
        
        self.faces['L'][6] = self.faces['B'][6]
        self.faces['L'][7] = self.faces['B'][7]
        self.faces['L'][8] = self.faces['B'][8]
        
        self.faces['B'][6] = self.faces['R'][6]
        self.faces['B'][7] = self.faces['R'][7]
        self.faces['B'][8] = self.faces['R'][8]
        
        self.faces['R'][6] = temp[0]
        self.faces['R'][7] = temp[1]
        self.faces['R'][8] = temp[2]
    
    def move_D_prime(self):
        """D' (D prime) = D counter-clockwise"""
        self.move_D()
        self.move_D()
        self.move_D()
    
    def move_F(self):
        """Rotate Front face clockwise"""
        self.faces['F'] = self._rotate_face_clockwise(self.faces['F'])
        
        temp = [self.faces['U'][6], self.faces['U'][7], self.faces['U'][8]]
        
        self.faces['U'][6] = self.faces['L'][8]
        self.faces['U'][7] = self.faces['L'][5]
        self.faces['U'][8] = self.faces['L'][2]
        
        self.faces['L'][2] = self.faces['D'][0]
        self.faces['L'][5] = self.faces['D'][1]
        self.faces['L'][8] = self.faces['D'][2]
        
        self.faces['D'][0] = self.faces['R'][6]
        self.faces['D'][1] = self.faces['R'][3]
        self.faces['D'][2] = self.faces['R'][0]
        
        self.faces['R'][0] = temp[0]
        self.faces['R'][3] = temp[1]
        self.faces['R'][6] = temp[2]
    
    def move_F_prime(self):
        """F' (F prime) = F counter-clockwise"""
        self.move_F()
        self.move_F()
        self.move_F()
    
    def move_B(self):
        """Rotate Back face clockwise"""
        self.faces['B'] = self._rotate_face_clockwise(self.faces['B'])
        
        temp = [self.faces['U'][0], self.faces['U'][1], self.faces['U'][2]]
        
        self.faces['U'][0] = self.faces['R'][2]
        self.faces['U'][1] = self.faces['R'][5]
        self.faces['U'][2] = self.faces['R'][8]
        
        self.faces['R'][2] = self.faces['D'][8]
        self.faces['R'][5] = self.faces['D'][7]
        self.faces['R'][8] = self.faces['D'][6]
        
        self.faces['D'][6] = self.faces['L'][0]
        self.faces['D'][7] = self.faces['L'][3]
        self.faces['D'][8] = self.faces['L'][6]
        
        self.faces['L'][0] = temp[2]
        self.faces['L'][3] = temp[1]
        self.faces['L'][6] = temp[0]
    
    def move_B_prime(self):
        """B' (B prime) = B counter-clockwise"""
        self.move_B()
        self.move_B()
        self.move_B()
    
    def apply_move(self, move: str):
        """
        Apply a move to the cube
        Valid moves: R, R', L, L', U, U', D, D', F, F', B, B'
        """
        move_map = {
            'R': self.move_R,
            "R'": self.move_R_prime,
            'L': self.move_L,
            "L'": self.move_L_prime,
            'U': self.move_U,
            "U'": self.move_U_prime,
            'D': self.move_D,
            "D'": self.move_D_prime,
            'F': self.move_F,
            "F'": self.move_F_prime,
            'B': self.move_B,
            "B'": self.move_B_prime,
        }
        
        if move in move_map:
            move_map[move]()
        else:
            raise ValueError(f"Invalid move: {move}")
    
    def apply_algorithm(self, algorithm: str):
        """
        Apply a sequence of moves
        Example: "R U R' U'" applies R, then U, then R', then U'
        """
        moves = algorithm.split()
        for move in moves:
            self.apply_move(move)
    
    def scramble(self, num_moves: int = 20):
        """
        Scramble the cube with random moves
        """
        import random
        moves = ['R', "R'", 'L', "L'", 'U', "U'", 'D', "D'", 'F', "F'", 'B', "B'"]
        
        scramble_sequence = []
        for _ in range(num_moves):
            move = random.choice(moves)
            self.apply_move(move)
            scramble_sequence.append(move)
        
        return " ".join(scramble_sequence)
    
    def get_state_hash(self) -> str:
        """
        Get a unique hash of the current cube state
        Used for checking if we've seen this position before
        """
        state = ""
        for face in ['U', 'D', 'F', 'B', 'L', 'R']:
            state += "".join(self.faces[face])
        return state


class RubiksSolver:
    """
    Solves a Rubik's Cube using BFS (Breadth-First Search)
    
    Warning: This is a brute-force approach and will only work for
    cubes that are very close to being solved (1-4 moves away)
    
    For real solving, you'd use Kociemba's algorithm or similar
    """
    
    def __init__(self, cube: RubiksCube):
        self.cube = cube
        self.all_moves = ['R', "R'", 'L', "L'", 'U', "U'", 'D', "D'", 'F', "F'", 'B', "B'"]
    
    def solve_bfs(self, max_depth: int = 5) -> List[str]:
        """
        Solve using Breadth-First Search
        
        Args:
            max_depth: Maximum number of moves to search (keep this small!)
        
        Returns:
            List of moves to solve the cube, or None if no solution found
        """
        if self.cube.is_solved():
            return []
        
        # Queue contains: (cube_state, list_of_moves)
        queue = deque([(self.cube, [])])
        visited = {self.cube.get_state_hash()}
        
        print(f"Starting BFS solver (max depth: {max_depth})...")
        nodes_explored = 0
        
        while queue:
            current_cube, moves = queue.popleft()
            
            # Don't search beyond max depth
            if len(moves) >= max_depth:
                continue
            
            nodes_explored += 1
            if nodes_explored % 1000 == 0:
                print(f"  Explored {nodes_explored} states...")
            
            # Try all possible moves
            for move in self.all_moves:
                # Create a new cube with this move applied
                new_cube = current_cube.copy()
                new_cube.apply_move(move)
                
                # Have we seen this state before?
                state_hash = new_cube.get_state_hash()
                if state_hash in visited:
                    continue
                
                visited.add(state_hash)
                new_moves = moves + [move]
                
                # Is it solved?
                if new_cube.is_solved():
                    print(f"Solution found! Explored {nodes_explored} states")
                    return new_moves
                
                # Add to queue for further exploration
                queue.append((new_cube, new_moves))
        
        print(f"No solution found within {max_depth} moves")
        print(f"Total states explored: {nodes_explored}")
        return None


# ============================================================================
# DEMO AND TESTING CODE
# ============================================================================

def demo_basic_moves():
    """Demo 1: Show how basic moves work"""
    print("=" * 60)
    print("DEMO 1: Basic Moves")
    print("=" * 60)
    
    cube = RubiksCube()
    print("\nSolved cube:")
    print(cube)
    
    print("\n\nApplying move R (Right face clockwise):")
    cube.apply_move('R')
    print(cube)
    
    print("\n\nApplying move U (Up face clockwise):")
    cube.apply_move('U')
    print(cube)
    
    print("\n\nApplying move R' (Right face counter-clockwise):")
    cube.apply_move("R'")
    print(cube)
    
    print("\n\nApplying move U' (Up face counter-clockwise):")
    cube.apply_move("U'")
    print(cube)
    
    print("\n\nCube should be solved again:")
    print("Is solved?", cube.is_solved())
    print(cube)


def demo_scramble():
    """Demo 2: Scramble and check"""
    print("\n\n" + "=" * 60)
    print("DEMO 2: Scrambling")
    print("=" * 60)
    
    cube = RubiksCube()
    print("\nStarting with solved cube:")
    print("Is solved?", cube.is_solved())
    
    scramble = cube.scramble(10)
    print(f"\nScrambled with: {scramble}")
    print("\nScrambled cube:")
    print(cube)
    print("Is solved?", cube.is_solved())


def demo_simple_solve():
    """Demo 3: Solve a simple scramble"""
    print("\n\n" + "=" * 60)
    print("DEMO 3: Solving a Simple Scramble")
    print("=" * 60)
    
    cube = RubiksCube()
    
    # Apply a very simple scramble (just 2 moves)
    print("\nApplying scramble: R U")
    cube.apply_algorithm("R U")
    print(cube)
    print("\nIs solved?", cube.is_solved())
    
    # Solve it
    print("\n\nAttempting to solve...")
    solver = RubiksSolver(cube)
    solution = solver.solve_bfs(max_depth=4)
    
    if solution:
        print(f"\nSolution found: {' '.join(solution)}")
        print("\nApplying solution...")
        cube.apply_algorithm(" ".join(solution))
        print(cube)
        print("\nIs solved?", cube.is_solved())
    else:
        print("\nNo solution found!")


def interactive_mode():
    """Interactive mode for playing with the cube"""
    print("\n\n" + "=" * 60)
    print("INTERACTIVE MODE")
    print("=" * 60)
    
    cube = RubiksCube()
    print("\nCommands:")
    print("  - Enter a move: R, L, U, D, F, B (add ' for counter-clockwise)")
    print("  - 'scramble' - scramble the cube")
    print("  - 'solve' - attempt to solve (only works for easy scrambles!)")
    print("  - 'reset' - reset to solved state")
    print("  - 'quit' - exit")
    
    while True:
        print("\n" + "-" * 60)
        print(cube)
        print(f"\nSolved: {cube.is_solved()}")
        
        command = input("\nEnter command: ").strip()
        
        if command == 'quit':
            break
        elif command == 'reset':
            cube = RubiksCube()
            print("Cube reset to solved state")
        elif command == 'scramble':
            scramble = cube.scramble(10)
            print(f"Scrambled with: {scramble}")
        elif command == 'solve':
            if cube.is_solved():
                print("Cube is already solved!")
            else:
                print("\nAttempting to solve (this might take a while)...")
                solver = RubiksSolver(cube)
                solution = solver.solve_bfs(max_depth=5)
                if solution:
                    print(f"Solution: {' '.join(solution)}")
                    apply = input("Apply solution? (y/n): ")
                    if apply.lower() == 'y':
                        cube.apply_algorithm(" ".join(solution))
                else:
                    print("Could not find solution within depth limit")
        else:
            try:
                cube.apply_move(command)
            except ValueError as e:
                print(f"Error: {e}")


if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║                 RUBIK'S CUBE SOLVER                        ║
    ║              Educational Implementation                    ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    # Run demos
    demo_basic_moves()
    demo_scramble()
    demo_simple_solve()
    
    # Ask if user wants interactive mode
    print("\n\n")
    response = input("Would you like to try interactive mode? (y/n): ")
    if response.lower() == 'y':
        interactive_mode()
    
    print("\n\nThanks for learning with me! 🎓")