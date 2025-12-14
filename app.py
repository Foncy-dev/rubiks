"""
CubeMentor Flask Backend
Connects our Rubik's Cube solver to the web interface
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from rubiks_cube import RubiksCube, RubiksSolver
import os

app = Flask(__name__)

# Store cube instances per session (in production, use Redis or similar)
cubes = {}


@app.route('/')
def index():
    """Serve the main landing page"""
    return send_from_directory('static', 'index.html')


@app.route('/<path:path>')
def serve_static(path):
    """Serve static files (HTML, CSS, JS)"""
    return send_from_directory('static', path)


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/api/cube/new', methods=['POST'])
def create_new_cube():
    """
    Create a new Rubik's Cube instance
    
    Returns:
        {
            "cube_id": "unique_id",
            "state": {...},
            "is_solved": true/false
        }
    """
    cube = RubiksCube()
    cube_id = str(id(cube))  # Simple ID generation
    cubes[cube_id] = cube
    
    return jsonify({
        'cube_id': cube_id,
        'state': cube.faces,
        'is_solved': cube.is_solved()
    })


@app.route('/api/cube/<cube_id>/state', methods=['GET'])
def get_cube_state(cube_id):
    """
    Get the current state of a cube
    
    Returns:
        {
            "state": {...},
            "is_solved": true/false
        }
    """
    if cube_id not in cubes:
        return jsonify({'error': 'Cube not found'}), 404
    
    cube = cubes[cube_id]
    return jsonify({
        'state': cube.faces,
        'is_solved': cube.is_solved()
    })


@app.route('/api/cube/<cube_id>/move', methods=['POST'])
def apply_move(cube_id):
    """
    Apply a move to the cube
    
    Body:
        {
            "move": "R" | "R'" | "L" | "L'" | "U" | "U'" | "D" | "D'" | "F" | "F'" | "B" | "B'"
        }
    
    Returns:
        {
            "state": {...},
            "is_solved": true/false
        }
    """
    if cube_id not in cubes:
        return jsonify({'error': 'Cube not found'}), 404
    
    data = request.get_json()
    move = data.get('move')
    
    if not move:
        return jsonify({'error': 'Move is required'}), 400
    
    cube = cubes[cube_id]
    
    try:
        cube.apply_move(move)
        return jsonify({
            'state': cube.faces,
            'is_solved': cube.is_solved(),
            'move_applied': move
        })
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/cube/<cube_id>/algorithm', methods=['POST'])
def apply_algorithm(cube_id):
    """
    Apply a sequence of moves to the cube
    
    Body:
        {
            "algorithm": "R U R' U'"
        }
    
    Returns:
        {
            "state": {...},
            "is_solved": true/false,
            "moves_applied": ["R", "U", "R'", "U'"]
        }
    """
    if cube_id not in cubes:
        return jsonify({'error': 'Cube not found'}), 404
    
    data = request.get_json()
    algorithm = data.get('algorithm')
    
    if not algorithm:
        return jsonify({'error': 'Algorithm is required'}), 400
    
    cube = cubes[cube_id]
    moves = algorithm.split()
    
    try:
        cube.apply_algorithm(algorithm)
        return jsonify({
            'state': cube.faces,
            'is_solved': cube.is_solved(),
            'moves_applied': moves
        })
    except ValueError as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/cube/<cube_id>/scramble', methods=['POST'])
def scramble_cube(cube_id):
    """
    Scramble the cube
    
    Body (optional):
        {
            "num_moves": 20  // Default: 20
        }
    
    Returns:
        {
            "state": {...},
            "scramble": "R U F B' L D ...",
            "is_solved": false
        }
    """
    if cube_id not in cubes:
        return jsonify({'error': 'Cube not found'}), 404
    
    data = request.get_json() or {}
    num_moves = data.get('num_moves', 20)
    
    cube = cubes[cube_id]
    scramble = cube.scramble(num_moves)
    
    return jsonify({
        'state': cube.faces,
        'scramble': scramble,
        'is_solved': cube.is_solved()
    })


@app.route('/api/cube/<cube_id>/solve', methods=['POST'])
def solve_cube(cube_id):
    """
    Solve the cube (limited to simple scrambles)
    
    Body (optional):
        {
            "max_depth": 5  // Default: 5
        }
    
    Returns:
        {
            "solution": ["R'", "U'"],
            "num_moves": 2,
            "states_explored": 7,
            "solvable": true
        }
        OR
        {
            "solvable": false,
            "reason": "No solution found within depth limit"
        }
    """
    if cube_id not in cubes:
        return jsonify({'error': 'Cube not found'}), 404
    
    data = request.get_json() or {}
    max_depth = data.get('max_depth', 5)
    
    cube = cubes[cube_id]
    
    if cube.is_solved():
        return jsonify({
            'solution': [],
            'num_moves': 0,
            'states_explored': 0,
            'solvable': True,
            'message': 'Cube is already solved!'
        })
    
    solver = RubiksSolver(cube)
    solution = solver.solve_bfs(max_depth=max_depth)
    
    if solution:
        return jsonify({
            'solution': solution,
            'num_moves': len(solution),
            'solvable': True
        })
    else:
        return jsonify({
            'solvable': False,
            'reason': f'No solution found within {max_depth} moves',
            'suggestion': 'Try a simpler scramble or increase max_depth (warning: may be slow!)'
        })


@app.route('/api/cube/<cube_id>/reset', methods=['POST'])
def reset_cube(cube_id):
    """
    Reset the cube to solved state
    
    Returns:
        {
            "state": {...},
            "is_solved": true
        }
    """
    if cube_id not in cubes:
        return jsonify({'error': 'Cube not found'}), 404
    
    cube = cubes[cube_id]
    # Create a new solved cube
    cubes[cube_id] = RubiksCube()
    
    return jsonify({
        'state': cubes[cube_id].faces,
        'is_solved': True,
        'message': 'Cube reset to solved state'
    })


@app.route('/api/cube/from-state', methods=['POST'])
def create_from_state():
    """
    Create a cube from a specific state (for manual input)
    
    Body:
        {
            "faces": {
                "U": ["W", "W", "W", ...],
                "D": ["Y", "Y", "Y", ...],
                ...
            }
        }
    
    Returns:
        {
            "cube_id": "unique_id",
            "state": {...},
            "is_solved": true/false,
            "valid": true/false
        }
    """
    data = request.get_json()
    faces = data.get('faces')
    
    if not faces:
        return jsonify({'error': 'Faces data is required'}), 400
    
    # Validate the input
    required_faces = ['U', 'D', 'F', 'B', 'L', 'R']
    for face in required_faces:
        if face not in faces:
            return jsonify({'error': f'Missing face: {face}'}), 400
        if len(faces[face]) != 9:
            return jsonify({'error': f'Face {face} must have exactly 9 stickers'}), 400
    
    # Create cube with custom state
    cube = RubiksCube()
    cube.faces = faces
    
    cube_id = str(id(cube))
    cubes[cube_id] = cube
    
    return jsonify({
        'cube_id': cube_id,
        'state': cube.faces,
        'is_solved': cube.is_solved(),
        'valid': True
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'active_cubes': len(cubes),
        'version': '1.0.0'
    })


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    # Create static directory if it doesn't exist
    if not os.path.exists('static'):
        os.makedirs('static')
    
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║              CubeMentor Backend Server                     ║
    ║                                                            ║
    ║  Server starting on http://localhost:5000                  ║
    ║                                                            ║
    ║  API Endpoints:                                            ║
    ║    POST /api/cube/new              - Create new cube       ║
    ║    POST /api/cube/<id>/move        - Apply move            ║
    ║    POST /api/cube/<id>/scramble    - Scramble cube         ║
    ║    POST /api/cube/<id>/solve       - Solve cube            ║
    ║    GET  /api/health                - Health check          ║
    ║                                                            ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    app.run(debug=True, host='0.0.0.0', port=5000)