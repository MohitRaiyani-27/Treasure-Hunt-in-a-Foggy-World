# 🎯 AI Treasure Hunt Playground

An interactive web-based reinforcement learning playground where AI agents learn to find treasures using Q-learning and pathfinding algorithms. Watch in real-time as the agent explores, learns, and optimizes its strategy!

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🌟 Features

- **Real-time Visualization**: Watch the AI agent move and learn on an interactive grid
- **Multiple Algorithms**: 
  - Q-Learning (Reinforcement Learning)
  - BFS (Breadth-First Search)
  - A* (Heuristic Search)
- **Live Metrics Dashboard**: Track episodes, rewards, and learning progress
- **Configurable Environment**: Adjust grid size, treasures, and obstacles
- **Tunable Hyperparameters**: Experiment with learning rate, discount factor, and exploration
- **Beautiful UI**: Modern glassmorphic design with smooth animations

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/treasure_hunt_ai.git
   cd treasure_hunt_ai
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   ```
   http://localhost:5001
   ```

## 🎮 How to Use

1. **Select an Algorithm**: Choose between Q-Learning, BFS, or A*
2. **Configure Environment**: Adjust grid size, number of treasures, and obstacles
3. **Tune Hyperparameters**: Set learning rate, discount factor, and exploration rate
4. **Start Training**: Click "▶️ Start Training" and watch the agent learn!
5. **Analyze Results**: View the reward chart to see learning progress over 40 episodes

## 🧠 Understanding the Environment

### Grid World

The agent operates in a 2D grid environment with the following elements:

| Element | Symbol | Description | Reward |
|---------|--------|-------------|--------|
| **Agent** | 🔵 Blue Circle | The AI learning to navigate | - |
| **Treasure** | 💛 Gold Circle | Goal to find | +25 |
| **Fake Treasure** | 🔴 Red Circle | Penalty trap | -2 |
| **Obstacle** | ⬛ Dark Square | Impassable barrier | -10 |
| **Empty Cell** | ⬜ Gray Square | Walkable space | -0.1 |
| **Fog** | 🌫️ Darker Gray | Unexplored area | - |

### Environment Parameters

#### **Grid Size** (4-10)
- **What it is**: Dimensions of the square grid (e.g., 6x6)
- **Impact**: 
  - Smaller grids (4x4): Faster learning, simpler problems
  - Larger grids (10x10): More complex, requires more episodes
- **Default**: 6x6

#### **Number of Treasures** (1-5)
- **What it is**: How many treasures to find
- **Impact**: 
  - More treasures = higher potential rewards
  - Episode ends when all treasures are collected
- **Default**: 2

#### **Number of Obstacles** (0-10)
- **What it is**: Impassable barriers in the grid
- **Impact**: 
  - More obstacles = harder navigation
  - Agent must learn to avoid them (-10 penalty)
- **Default**: 4

### Reward Structure

```python
+25   # Found a treasure! 🎉
-2    # Picked up a fake treasure 😞
-0.1  # Movement penalty (encourages efficiency)
-5    # Tried to move out of bounds
-10   # Hit an obstacle
```

**Episode Termination**:
- All treasures collected ✅
- 100 steps reached (prevents infinite wandering) ⏱️

## 🎛️ Hyperparameters Explained

### Learning Rate (α - Alpha)

**Range**: 0.01 to 1.0  
**Default**: 0.5

**What it does**: Controls how much the agent updates its knowledge from new experiences.

- **Low (0.1-0.3)**: 
  - ✅ Stable, gradual learning
  - ❌ Slow to adapt to new information
  - **Use when**: Environment is noisy or uncertain

- **Medium (0.4-0.6)**: 
  - ✅ Balanced learning speed
  - ✅ Good for most scenarios
  - **Use when**: Standard training (recommended)

- **High (0.7-1.0)**: 
  - ✅ Fast adaptation
  - ❌ May overwrite old knowledge too quickly
  - **Use when**: Environment changes frequently

**Formula**: 
```
Q(s,a) ← Q(s,a) + α × [reward + γ × max Q(s',a') - Q(s,a)]
         ↑ Old value   ↑ Learning rate controls this update
```

### Discount Factor (γ - Gamma)

**Range**: 0.01 to 0.99  
**Default**: 0.9

**What it does**: Determines how much the agent values future rewards vs immediate rewards.

- **Low (0.1-0.4)**: 
  - Short-sighted (myopic)
  - Only cares about immediate rewards
  - **Use when**: Quick wins are important

- **Medium (0.5-0.8)**: 
  - Balanced planning
  - **Use when**: Mix of short and long-term goals

- **High (0.85-0.99)**: 
  - Far-sighted (strategic)
  - Plans multiple steps ahead
  - **Use when**: Long-term strategy matters (recommended for treasure hunt)

**Example**:
```
γ = 0.9: Future reward of 10 is valued as 9 now
γ = 0.5: Future reward of 10 is valued as 5 now
γ = 0.1: Future reward of 10 is valued as 1 now
```

### Exploration Rate (ε - Epsilon)

**Range**: 0.01 to 1.0  
**Default**: 0.3 (starts here, decays to 0.01)

**What it does**: Controls the exploration vs exploitation trade-off.

- **High (0.5-1.0)**: 
  - More random exploration
  - Discovers new strategies
  - ❌ Inefficient in later episodes
  - **Use when**: Early training, unknown environment

- **Medium (0.2-0.4)**: 
  - Balanced exploration/exploitation
  - **Use when**: Mid-training (recommended start)

- **Low (0.01-0.1)**: 
  - Mostly exploits learned policy
  - ✅ Efficient execution
  - ❌ May miss better strategies
  - **Use when**: Final episodes, testing learned policy

**Epsilon Decay**:
```python
After each episode: ε = max(0.01, ε × 0.98)
```

This gradually shifts from exploration → exploitation over 40 episodes.

## 📊 Understanding the Learning Curve

### Typical Training Progress (40 Episodes)

**Phase 1: Exploration (Episodes 1-10)**
- Rewards: -10 to -5
- Behavior: Random wandering, hitting obstacles
- Learning: Building initial Q-table

**Phase 2: Learning (Episodes 11-25)**
- Rewards: -5 to +10
- Behavior: Starting to avoid obstacles, occasionally finding treasures
- Learning: Recognizing patterns, improving strategy

**Phase 3: Optimization (Episodes 26-40)**
- Rewards: +10 to +20
- Behavior: Efficient treasure hunting, minimal wasted moves
- Learning: Fine-tuning optimal policy

### What to Look For

✅ **Good Learning**:
- Upward trend in reward chart
- Decreasing steps per episode
- Consistent positive rewards in later episodes

❌ **Poor Learning**:
- Flat or declining rewards
- No improvement over time
- Consistently negative rewards

**If learning is poor, try**:
- Increase learning rate (α)
- Decrease obstacles
- Increase grid size for more exploration

## 🏗️ Project Structure

```
treasure_hunt_ai/
├── app.py                 # Flask server & WebSocket handlers
├── ai_engine.py          # AI training coordinator
├── agent.py              # Q-learning & pathfinding algorithms
├── environment.py        # Grid world environment
├── requirements.txt      # Python dependencies
├── static/
│   ├── css/
│   │   └── style.css    # Modern UI styling
│   └── js/
│       ├── app.js       # WebSocket client & UI controls
│       ├── grid-renderer.js      # Canvas visualization
│       └── metrics-dashboard.js  # Charts & stats
└── templates/
    └── index.html       # Main web interface
```

## 🔧 Technical Details

### Algorithms

#### Q-Learning (Reinforcement Learning)
- **Type**: Model-free, off-policy
- **Method**: Temporal Difference learning
- **Goal**: Learn optimal action-value function Q(s,a)
- **Update Rule**: Q(s,a) ← Q(s,a) + α[r + γ max Q(s',a') - Q(s,a)]

#### BFS (Breadth-First Search)
- **Type**: Uninformed search
- **Guarantee**: Finds shortest path
- **Use case**: When you know treasure location

#### A* Search
- **Type**: Informed search with heuristic
- **Heuristic**: Manhattan distance
- **Advantage**: Faster than BFS, still optimal

### Technologies

- **Backend**: Flask, Flask-SocketIO, Eventlet
- **Frontend**: Vanilla JavaScript, HTML5 Canvas
- **Charts**: Chart.js
- **Real-time**: WebSocket communication
- **AI**: NumPy for Q-table operations

## 🎨 Customization

### Modify Reward Structure

Edit `environment.py`:
```python
if self.grid[x, y] == 2:
    reward = 25  # Change treasure reward
elif self.grid[x, y] == 3:
    reward = -2  # Change fake treasure penalty
else:
    reward = -0.1  # Change movement cost
```

### Change Training Duration

Edit `app.js`:
```javascript
socket.emit('start_training', {
    steps_per_emit: 3,
    max_episodes: 40  // Change number of episodes
});
```

### Adjust Epsilon Decay

Edit `ai_engine.py`:
```python
self.agent.epsilon = max(0.01, self.agent.epsilon * 0.98)
#                         ↑ min    ↑ decay rate
```

## 📈 Performance Tips

1. **For Faster Learning**:
   - Increase learning rate (α = 0.6-0.8)
   - Reduce movement penalty
   - Start with smaller grid (4x4)

2. **For Better Final Policy**:
   - Train for more episodes (60-100)
   - Use higher discount factor (γ = 0.95)
   - Lower final epsilon (0.01)

3. **For Harder Challenges**:
   - Increase grid size (8x8 or 10x10)
   - Add more obstacles
   - Reduce treasure rewards

## 🐛 Troubleshooting

**Port 5000 already in use?**
```bash
# macOS AirPlay uses port 5000
# App automatically uses port 5001
```

**Agent not moving?**
- Check browser console for errors
- Ensure WebSocket connection is established
- Refresh the page

**Rewards always negative?**
- Reduce movement penalty in `environment.py`
- Increase learning rate
- Train for more episodes

## 📝 License

MIT License - feel free to use this project for learning and experimentation!

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Add new algorithms (SARSA, Deep Q-Learning)
- Improve UI/UX
- Add new features (save/load models, custom maps)
- Fix bugs

## 🙏 Acknowledgments

Built with modern web technologies and reinforcement learning principles. Inspired by classic grid world RL problems.

---

**Happy Learning! 🎯🤖**
