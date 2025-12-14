/**
 * CubeMentor Frontend JavaScript
 * Connects the UI to our Python backend
 */

// ============================================================================
// STATE MANAGEMENT
// ============================================================================

let currentCubeId = null;
let currentCubeState = null;
let isSolved = false;

// API base URL (change this in production)
const API_BASE = '';

// ============================================================================
// API FUNCTIONS
// ============================================================================

async function apiCall(endpoint, method = 'GET', body = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json',
        },
    };
    
    if (body) {
        options.body = JSON.stringify(body);
    }
    
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'API request failed');
        }
        
        return data;
    } catch (error) {
        console.error('API Error:', error);
        showStatus(`Error: ${error.message}`, 'error');
        throw error;
    }
}

async function createNewCube() {
    const data = await apiCall('/api/cube/new', 'POST');
    currentCubeId = data.cube_id;
    currentCubeState = data.state;
    isSolved = data.is_solved;
    return data;
}

async function applyMove(move) {
    const data = await apiCall(`/api/cube/${currentCubeId}/move`, 'POST', { move });
    currentCubeState = data.state;
    isSolved = data.is_solved;
    return data;
}

async function scrambleCube(numMoves = 20) {
    const data = await apiCall(`/api/cube/${currentCubeId}/scramble`, 'POST', { num_moves: numMoves });
    currentCubeState = data.state;
    isSolved = data.is_solved;
    return data;
}

async function solveCube(maxDepth = 5) {
    const data = await apiCall(`/api/cube/${currentCubeId}/solve`, 'POST', { max_depth: maxDepth });
    return data;
}

async function resetCube() {
    const data = await apiCall(`/api/cube/${currentCubeId}/reset`, 'POST');
    currentCubeState = data.state;
    isSolved = data.is_solved;
    return data;
}

async function checkHealth() {
    try {
        const data = await apiCall('/api/health', 'GET');
        return data;
    } catch (error) {
        return { status: 'unhealthy' };
    }
}

// ============================================================================
// UI RENDERING FUNCTIONS
// ============================================================================

function renderCube(state) {
    const cubeDisplay = document.getElementById('cube-display');
    
    if (!state) {
        cubeDisplay.innerHTML = `
            <div class="text-center">
                <div class="text-6xl mb-4">🎲</div>
                <p class="text-gray-600">Click "New Cube" to start</p>
            </div>
        `;
        return;
    }
    
    // Create cube net visualization
    cubeDisplay.innerHTML = `
        <div class="w-full">
            <!-- Top Face (U) -->
            <div class="flex justify-center mb-2">
                ${renderFace(state.U, 'U')}
            </div>
            
            <!-- Middle Row (L F R B) -->
            <div class="grid grid-cols-4 gap-2 mb-2">
                ${renderFace(state.L, 'L')}
                ${renderFace(state.F, 'F')}
                ${renderFace(state.R, 'R')}
                ${renderFace(state.B, 'B')}
            </div>
            
            <!-- Bottom Face (D) -->
            <div class="flex justify-center">
                ${renderFace(state.D, 'D')}
            </div>
        </div>
    `;
    
    // Update solved badge
    const solvedBadge = document.getElementById('solved-badge');
    if (isSolved) {
        solvedBadge.classList.remove('hidden');
    } else {
        solvedBadge.classList.add('hidden');
    }
}

function renderFace(stickers, faceName) {
    return `
        <div class="inline-block">
            <div class="text-center text-xs text-gray-600 font-semibold mb-1">${faceName}</div>
            <div class="cube-face w-24 h-24">
                ${stickers.map(color => `<div class="sticker ${color}"></div>`).join('')}
            </div>
        </div>
    `;
}

function showStatus(message, type = 'info') {
    const statusMessage = document.getElementById('status-message');
    const statusText = document.getElementById('status-text');
    
    statusText.textContent = message;
    
    // Update colors based on type
    statusMessage.classList.remove('bg-blue-50', 'border-blue-200', 'bg-green-50', 'border-green-200', 'bg-red-50', 'border-red-200');
    
    if (type === 'success') {
        statusMessage.classList.add('bg-green-50', 'border-green-200');
    } else if (type === 'error') {
        statusMessage.classList.add('bg-red-50', 'border-red-200');
    } else {
        statusMessage.classList.add('bg-blue-50', 'border-blue-200');
    }
    
    statusMessage.classList.remove('hidden');
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        statusMessage.classList.add('hidden');
    }, 5000);
}

function displaySolution(solution) {
    const solutionPanel = document.getElementById('solution-panel');
    const solutionContent = document.getElementById('solution-content');
    
    if (solution.solvable) {
        if (solution.num_moves === 0) {
            solutionContent.innerHTML = `
                <div class="text-center py-4">
                    <div class="text-4xl mb-2">✨</div>
                    <p class="text-green-600 font-semibold">Cube is already solved!</p>
                </div>
            `;
        } else {
            solutionContent.innerHTML = `
                <div class="bg-green-50 border border-green-200 rounded-lg p-4 mb-3">
                    <p class="text-sm text-green-800 mb-2">
                        <strong>Solution found!</strong> ${solution.num_moves} moves needed.
                    </p>
                    <div class="font-mono text-lg text-green-900 font-semibold">
                        ${solution.solution.join(' ')}
                    </div>
                </div>
                <button id="apply-solution-btn" class="w-full bg-green-500 hover:bg-green-600 text-white px-4 py-2 rounded-lg font-semibold transition-colors">
                    Apply Solution
                </button>
            `;
            
            // Add event listener for apply solution button
            document.getElementById('apply-solution-btn').addEventListener('click', async () => {
                await applySolution(solution.solution);
            });
        }
        solutionPanel.classList.remove('hidden');
    } else {
        solutionContent.innerHTML = `
            <div class="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                <p class="text-sm text-yellow-800 mb-2">
                    <strong>No solution found</strong>
                </p>
                <p class="text-xs text-yellow-700">
                    ${solution.reason}
                </p>
                <p class="text-xs text-yellow-600 mt-2">
                    💡 ${solution.suggestion}
                </p>
            </div>
        `;
        solutionPanel.classList.remove('hidden');
    }
}

async function applySolution(moves) {
    showStatus('Applying solution...', 'info');
    
    for (let i = 0; i < moves.length; i++) {
        await new Promise(resolve => setTimeout(resolve, 500)); // Delay between moves
        await applyMove(moves[i]);
        renderCube(currentCubeState);
        showStatus(`Applying move ${i + 1}/${moves.length}: ${moves[i]}`, 'info');
    }
    
    showStatus('Solution applied! Cube solved! 🎉', 'success');
    document.getElementById('solution-panel').classList.add('hidden');
}

// ============================================================================
// EVENT HANDLERS
// ============================================================================

async function handleNewCube() {
    showStatus('Creating new cube...', 'info');
    await createNewCube();
    renderCube(currentCubeState);
    enableControls();
    showStatus('New cube created!', 'success');
}

async function handleReset() {
    showStatus('Resetting cube...', 'info');
    await resetCube();
    renderCube(currentCubeState);
    document.getElementById('solution-panel').classList.add('hidden');
    showStatus('Cube reset to solved state!', 'success');
}

async function handleScramble() {
    const numMoves = parseInt(document.getElementById('scramble-moves').value);
    showStatus(`Scrambling with ${numMoves} moves...`, 'info');
    
    const result = await scrambleCube(numMoves);
    renderCube(currentCubeState);
    document.getElementById('solution-panel').classList.add('hidden');
    
    showStatus(`Scrambled! Sequence: ${result.scramble}`, 'success');
}

async function handleSolve() {
    showStatus('Searching for solution...', 'info');
    document.getElementById('solution-panel').classList.add('hidden');
    
    try {
        const solution = await solveCube(6); // Max depth 6 for reasonable performance
        displaySolution(solution);
        
        if (solution.solvable) {
            showStatus(`Solution found with ${solution.num_moves} moves!`, 'success');
        } else {
            showStatus('Could not find solution within depth limit', 'error');
        }
    } catch (error) {
        showStatus(`Solving failed: ${error.message}`, 'error');
    }
}

async function handleMove(move) {
    try {
        await applyMove(move);
        renderCube(currentCubeState);
        showStatus(`Applied move: ${move}`, 'info');
    } catch (error) {
        showStatus(`Failed to apply move: ${error.message}`, 'error');
    }
}

function enableControls() {
    document.getElementById('reset-cube-btn').disabled = false;
    document.getElementById('scramble-btn').disabled = false;
    document.getElementById('solve-btn').disabled = false;
    document.getElementById('scramble-options').classList.remove('hidden');
    
    // Enable move buttons
    document.querySelectorAll('.move-btn').forEach(btn => {
        btn.disabled = false;
    });
}

// ============================================================================
// INITIALIZATION
// ============================================================================

function createMoveButtons() {
    const moveButtons = document.getElementById('move-buttons');
    const moves = ['R', "R'", 'L', "L'", 'U', "U'", 'D', "D'", 'F', "F'", 'B', "B'"];
    
    moves.forEach(move => {
        const button = document.createElement('button');
        button.className = 'move-btn bg-gray-200 hover:bg-gray-300 text-gray-800 px-3 py-2 rounded-lg font-semibold text-sm transition-colors disabled:opacity-50 disabled:cursor-not-allowed';
        button.textContent = move;
        button.disabled = true;
        button.addEventListener('click', () => handleMove(move));
        moveButtons.appendChild(button);
    });
}

async function initializeApp() {
    // Create move buttons
    createMoveButtons();
    
    // Set up event listeners
    document.getElementById('new-cube-btn').addEventListener('click', handleNewCube);
    document.getElementById('reset-cube-btn').addEventListener('click', handleReset);
    document.getElementById('scramble-btn').addEventListener('click', handleScramble);
    document.getElementById('solve-btn').addEventListener('click', handleSolve);
    
    // Scramble slider
    const scrambleSlider = document.getElementById('scramble-moves');
    const scrambleDisplay = document.getElementById('scramble-moves-display');
    scrambleSlider.addEventListener('input', (e) => {
        scrambleDisplay.textContent = e.target.value;
    });
    
    // Health check
    document.getElementById('health-check').addEventListener('click', async () => {
        const health = await checkHealth();
        const statusElement = document.getElementById('health-status');
        if (health.status === 'healthy') {
            statusElement.textContent = '✓ Healthy';
            statusElement.classList.add('text-green-600');
            showStatus(`Server healthy. ${health.active_cubes} active cubes.`, 'success');
        } else {
            statusElement.textContent = '✗ Offline';
            statusElement.classList.add('text-red-600');
            showStatus('Server is offline or unreachable', 'error');
        }
    });
    
    // Initial health check
    const health = await checkHealth();
    const statusElement = document.getElementById('health-status');
    if (health.status === 'healthy') {
        statusElement.textContent = '✓ Online';
        statusElement.classList.add('text-green-600');
    } else {
        statusElement.textContent = '✗ Offline';
        statusElement.classList.add('text-red-600');
    }
    
    console.log('🎲 CubeMentor initialized successfully!');
}

// Start the app when DOM is ready
document.addEventListener('DOMContentLoaded', initializeApp);