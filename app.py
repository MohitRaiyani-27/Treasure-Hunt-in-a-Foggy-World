# app.py
"""
Flask application server with SocketIO for real-time AI training visualization.
Provides WebSocket endpoints for live updates and REST API for configuration.
"""
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
from flask_cors import CORS
from ai_engine import AIEngine
import eventlet

eventlet.monkey_patch()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'treasure-hunt-ai-secret'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# Global AI engine instance (in production, use session management)
ai_engines = {}


def get_engine(session_id='default'):
    """Get or create AI engine for session."""
    if session_id not in ai_engines:
        ai_engines[session_id] = AIEngine()
    return ai_engines[session_id]


@app.route('/')
def index():
    """Serve main application page."""
    return render_template('index.html')


@app.route('/api/state', methods=['GET'])
def get_state():
    """Get current environment state."""
    engine = get_engine()
    return jsonify(engine.get_state_dict())


@app.route('/api/reset', methods=['POST'])
def reset_environment():
    """Reset environment with optional configuration."""
    engine = get_engine()
    config = request.json if request.json else None
    engine.reset_environment(config)
    return jsonify(engine.get_state_dict())


@app.route('/api/hyperparameters', methods=['POST'])
def update_hyperparameters():
    """Update agent hyperparameters."""
    engine = get_engine()
    data = request.json
    engine.update_hyperparameters(
        alpha=data.get('alpha'),
        gamma=data.get('gamma'),
        epsilon=data.get('epsilon')
    )
    return jsonify({'status': 'success', 'hyperparameters': engine.get_state_dict()['hyperparameters']})


@app.route('/api/qvalues', methods=['GET'])
def get_q_values():
    """Get Q-value heatmap."""
    engine = get_engine()
    return jsonify({
        'heatmap': engine.get_q_value_heatmap(),
        'policy': engine.get_policy_map()
    })


@app.route('/api/custom-map', methods=['POST'])
def load_custom_map():
    """Load custom map configuration."""
    engine = get_engine()
    map_data = request.json
    state = engine.load_custom_map(map_data)
    return jsonify(state)


# ========== SOCKETIO EVENTS ==========

@socketio.on('connect')
def handle_connect():
    """Handle client connection."""
    engine = get_engine()
    emit('connected', {'state': engine.get_state_dict()})
    print('Client connected')


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection."""
    print('Client disconnected')


@socketio.on('start_training')
def handle_start_training(data):
    """Start Q-learning training with real-time updates."""
    engine = get_engine()
    engine.is_training = True
    engine.current_algorithm = 'qlearning'
    
    # Get training parameters
    steps_per_emit = data.get('steps_per_emit', 5)
    max_episodes = data.get('max_episodes', 40)
    
    step_count = 0
    while engine.is_training and engine.episode < max_episodes:
        result = engine.train_step()
        step_count += 1
        
        # Emit update every N steps
        if step_count % steps_per_emit == 0:
            emit('training_update', result)
            eventlet.sleep(0.01)  # Small delay for smooth updates
        
        # If episode done, emit immediately
        if result['done']:
            emit('training_update', result)
            emit('episode_complete', {
                'episode': engine.episode,
                'total_reward': engine.total_reward,
                'reward_history': engine.reward_history
            })
            
            # Check if we've reached max episodes
            if engine.episode >= max_episodes:
                break
    
    engine.is_training = False
    emit('training_complete', {
        'state': engine.get_state_dict(),
        'final_episode': engine.episode,
        'reward_history': engine.reward_history,
        'avg_reward': sum(engine.reward_history[-10:]) / min(10, len(engine.reward_history)) if engine.reward_history else 0
    })


@socketio.on('stop_training')
def handle_stop_training():
    """Stop ongoing training."""
    engine = get_engine()
    engine.is_training = False
    emit('training_stopped', {'state': engine.get_state_dict()})


@socketio.on('train_single_step')
def handle_single_step():
    """Execute single training step."""
    engine = get_engine()
    result = engine.train_step()
    emit('training_update', result)
    
    if result['done']:
        emit('episode_complete', {
            'episode': engine.episode,
            'total_reward': engine.total_reward,
            'reward_history': engine.reward_history
        })


@socketio.on('run_pathfinding')
def handle_pathfinding(data):
    """Run pathfinding algorithm."""
    engine = get_engine()
    algorithm = data.get('algorithm', 'bfs')
    result = engine.run_pathfinding(algorithm)
    emit('pathfinding_complete', result)


@socketio.on('start_pathfinding_training')
def handle_pathfinding_training(data):
    """Run pathfinding algorithm for multiple episodes."""
    engine = get_engine()
    algorithm = data.get('algorithm', 'bfs')
    max_episodes = data.get('max_episodes', 40)
    
    # Run training
    result = engine.run_pathfinding_training(algorithm, max_episodes)
    
    # Emit completion with all metrics
    emit('pathfinding_training_complete', result)


@socketio.on('execute_path_step')
def handle_path_step():
    """Execute one step along computed path."""
    engine = get_engine()
    result = engine.execute_path_step()
    emit('path_step_update', result)


@socketio.on('reset_environment')
def handle_reset(data):
    """Reset environment via WebSocket."""
    engine = get_engine()
    config = data if data else None
    engine.reset_environment(config)
    emit('environment_reset', {'state': engine.get_state_dict()})


@socketio.on('update_hyperparameters')
def handle_hyperparameter_update(data):
    """Update hyperparameters via WebSocket."""
    engine = get_engine()
    engine.update_hyperparameters(
        alpha=data.get('alpha'),
        gamma=data.get('gamma'),
        epsilon=data.get('epsilon')
    )
    emit('hyperparameters_updated', {
        'hyperparameters': engine.get_state_dict()['hyperparameters']
    })


@socketio.on('get_qvalues')
def handle_get_qvalues():
    """Send Q-value heatmap to client."""
    engine = get_engine()
    emit('qvalues_update', {
        'heatmap': engine.get_q_value_heatmap(),
        'policy': engine.get_policy_map()
    })


if __name__ == '__main__':
    print('🚀 Starting AI Playground Server...')
    print('📊 Open your browser to: http://localhost:5001')
    socketio.run(app, host='0.0.0.0', port=5001, debug=True)
