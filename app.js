// app.js
/**
 * Main application logic - WebSocket communication and UI control
 */

// Initialize components
const gridRenderer = new GridRenderer('gridCanvas');
const metricsDashboard = new MetricsDashboard();

// WebSocket connection
const socket = io();

// Application state
let currentAlgorithm = 'qlearning';
let isTraining = false;
let isPathfinding = false;

// ========== CONNECTION HANDLING ==========

socket.on('connect', () => {
    updateConnectionStatus('connected', 'Connected');
    console.log('Connected to server');
});

socket.on('disconnect', () => {
    updateConnectionStatus('disconnected', 'Disconnected');
    console.log('Disconnected from server');
});

socket.on('connected', (data) => {
    console.log('Initial state received:', data);
    gridRenderer.render(data.state);
    metricsDashboard.updateStats(data.state);
});

// ========== TRAINING EVENTS ==========

socket.on('training_update', (data) => {
    gridRenderer.render(data.state);
    metricsDashboard.updateStats(data.state);

    // Create particle effect on treasure collection
    if (data.reward >= 25) {
        gridRenderer.createTreasureParticles(data.state.agent_pos);
    }
});

socket.on('episode_complete', (data) => {
    console.log(`Episode ${data.episode} complete! Reward: ${data.total_reward}`);
    metricsDashboard.updateChart(data.reward_history);
    metricsDashboard.animateStatChange('episodeCount', data.episode);
});

socket.on('training_complete', (data) => {
    isTraining = false;
    updateTrainingButtons(false);
    gridRenderer.render(data.state);
    metricsDashboard.updateChart(data.reward_history);

    const avgReward = data.avg_reward.toFixed(2);
    updateConnectionStatus('connected', `Training Complete! ${data.final_episode} episodes, Avg Reward: ${avgReward}`);
    console.log(`Training completed after ${data.final_episode} episodes. Average reward (last 10): ${avgReward}`);
});

socket.on('training_stopped', (data) => {
    isTraining = false;
    updateTrainingButtons(false);
    gridRenderer.render(data.state);
    updateConnectionStatus('connected', 'Training Stopped');
});

// ========== PATHFINDING EVENTS ==========

socket.on('pathfinding_complete', (data) => {
    console.log('Pathfinding complete:', data.algorithm);
    gridRenderer.render(data.state);

    if (data.path && data.path.length > 0) {
        isPathfinding = true;
        executePathAnimation();
    }
});

socket.on('pathfinding_training_complete', (data) => {
    console.log(`${data.algorithm.toUpperCase()} training complete:`, data);

    // Update the chart with results
    metricsDashboard.updateChart(data.reward_history);

    // Update stats
    gridRenderer.render(data.state);
    metricsDashboard.updateStats(data.state);

    // Show completion message
    const algorithmName = data.algorithm === 'bfs' ? 'BFS' : 'A*';
    updateConnectionStatus('connected',
        `${algorithmName} Complete! ${data.episodes} episodes, Avg Reward: ${data.avg_reward}, Avg Steps: ${data.avg_steps}`
    );

    console.log(`${algorithmName} Results:`, {
        avgReward: data.avg_reward,
        avgSteps: data.avg_steps,
        rewardHistory: data.reward_history
    });
});

socket.on('path_step_update', (data) => {
    gridRenderer.render(data.state);

    if (data.done) {
        isPathfinding = false;
        updateConnectionStatus('connected', 'Pathfinding Complete');
    }
});

// ========== ENVIRONMENT EVENTS ==========

socket.on('environment_reset', (data) => {
    gridRenderer.render(data.state);
    metricsDashboard.updateStats(data.state);
    metricsDashboard.updateChart([]);
    updateConnectionStatus('connected', 'Environment Reset');
});

socket.on('hyperparameters_updated', (data) => {
    console.log('Hyperparameters updated:', data.hyperparameters);
    updateConnectionStatus('connected', 'Hyperparameters Updated');
});

// ========== UI CONTROLS ==========

// Algorithm Selection
document.querySelectorAll('.algorithm-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.algorithm-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        currentAlgorithm = btn.dataset.algorithm;
        console.log('Algorithm selected:', currentAlgorithm);
    });
});

// Training Controls
document.getElementById('startTrainingBtn').addEventListener('click', () => {
    if (currentAlgorithm === 'qlearning') {
        // Q-Learning training
        isTraining = true;
        updateTrainingButtons(true);
        updateConnectionStatus('training', 'Training Q-Learning...');

        socket.emit('start_training', {
            steps_per_emit: 3,
            max_episodes: 40
        });
    } else if (currentAlgorithm === 'bfs' || currentAlgorithm === 'astar') {
        // Pathfinding training
        updateTrainingButtons(true);
        const algorithmName = currentAlgorithm === 'bfs' ? 'BFS' : 'A*';
        updateConnectionStatus('training', `Running ${algorithmName} Training...`);

        socket.emit('start_pathfinding_training', {
            algorithm: currentAlgorithm,
            max_episodes: 40
        });

        // Re-enable buttons after a short delay (pathfinding is fast)
        setTimeout(() => {
            updateTrainingButtons(false);
        }, 2000);
    } else {
        alert('Please select an algorithm');
    }
});

document.getElementById('stopTrainingBtn').addEventListener('click', () => {
    socket.emit('stop_training');
});

document.getElementById('stepBtn').addEventListener('click', () => {
    if (currentAlgorithm === 'qlearning') {
        socket.emit('train_single_step');
    } else {
        alert('Step mode only available for Q-Learning');
    }
});

document.getElementById('resetBtn').addEventListener('click', () => {
    socket.emit('reset_environment', {});
});

document.getElementById('runPathfindingBtn').addEventListener('click', () => {
    if (currentAlgorithm === 'bfs' || currentAlgorithm === 'astar') {
        updateConnectionStatus('connected', 'Running Pathfinding...');
        socket.emit('run_pathfinding', { algorithm: currentAlgorithm });
    } else {
        alert('Please select BFS or A* algorithm for pathfinding');
    }
});

// Hyperparameter Controls
const alphaSlider = document.getElementById('alphaSlider');
const gammaSlider = document.getElementById('gammaSlider');
const epsilonSlider = document.getElementById('epsilonSlider');

alphaSlider.addEventListener('input', (e) => {
    document.getElementById('alphaValue').textContent = parseFloat(e.target.value).toFixed(2);
});

gammaSlider.addEventListener('input', (e) => {
    document.getElementById('gammaValue').textContent = parseFloat(e.target.value).toFixed(2);
});

epsilonSlider.addEventListener('input', (e) => {
    document.getElementById('epsilonSliderValue').textContent = parseFloat(e.target.value).toFixed(2);
});

document.getElementById('applyHyperparamsBtn').addEventListener('click', () => {
    const alpha = parseFloat(alphaSlider.value);
    const gamma = parseFloat(gammaSlider.value);
    const epsilon = parseFloat(epsilonSlider.value);

    socket.emit('update_hyperparameters', { alpha, gamma, epsilon });
});

// Environment Configuration
const gridSizeSlider = document.getElementById('gridSizeSlider');
const treasuresSlider = document.getElementById('treasuresSlider');
const obstaclesSlider = document.getElementById('obstaclesSlider');

gridSizeSlider.addEventListener('input', (e) => {
    document.getElementById('gridSizeValue').textContent = e.target.value;
});

treasuresSlider.addEventListener('input', (e) => {
    document.getElementById('treasuresValue').textContent = e.target.value;
});

obstaclesSlider.addEventListener('input', (e) => {
    document.getElementById('obstaclesValue').textContent = e.target.value;
});

document.getElementById('applyEnvBtn').addEventListener('click', () => {
    const config = {
        grid_size: parseInt(gridSizeSlider.value),
        num_treasures: parseInt(treasuresSlider.value),
        num_fakes: 1,
        num_obstacles: parseInt(obstaclesSlider.value)
    };

    socket.emit('reset_environment', config);
});

// ========== HELPER FUNCTIONS ==========

function updateConnectionStatus(status, text) {
    const statusIndicator = document.getElementById('connectionStatus');
    const statusText = document.getElementById('statusText');

    statusIndicator.className = 'status-indicator ' + status;
    statusText.textContent = text;
}

function updateTrainingButtons(training) {
    document.getElementById('startTrainingBtn').disabled = training;
    document.getElementById('stopTrainingBtn').disabled = !training;
}

function executePathAnimation() {
    if (!isPathfinding) return;

    socket.emit('execute_path_step');

    setTimeout(() => {
        if (isPathfinding) {
            executePathAnimation();
        }
    }, 200); // Delay between steps
}

// ========== ANIMATION LOOP ==========

function animate() {
    // Continuous rendering for particle effects
    requestAnimationFrame(animate);
}

animate();

console.log('🎯 AI Playground initialized!');
