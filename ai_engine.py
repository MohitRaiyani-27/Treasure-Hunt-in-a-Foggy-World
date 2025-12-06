# ai_engine.py
"""
AI Engine for coordinating training and providing web-friendly data serialization.
Wraps the existing Agent and Environment classes for real-time web updates.
"""
import numpy as np
from environment import Environment
from agent import Agent
import time


class AIEngine:
    """Coordinates AI training and provides serialization for web transmission."""
    
    def __init__(self, grid_size=6, num_treasures=2, num_fakes=1, num_obstacles=4):
        self.env = Environment(
            size=grid_size,
            num_treasures=num_treasures,
            num_fakes=num_fakes,
            num_obstacles=num_obstacles
        )
        self.agent = Agent(self.env)
        self.episode = 0
        self.step_count = 0
        self.total_reward = 0
        self.reward_history = []
        self.current_algorithm = 'qlearning'
        self.is_training = False
        self.path = []
        
    def reset_environment(self, config=None):
        """Reset environment with optional configuration."""
        if config:
            self.env = Environment(
                size=config.get('grid_size', 6),
                num_treasures=config.get('num_treasures', 2),
                num_fakes=config.get('num_fakes', 1),
                num_obstacles=config.get('num_obstacles', 4)
            )
            self.agent = Agent(self.env)
        
        state = self.env.reset()
        self.episode = 0
        self.step_count = 0
        self.total_reward = 0
        self.reward_history = []
        self.path = []
        return state
    
    def update_hyperparameters(self, alpha=None, gamma=None, epsilon=None):
        """Update agent hyperparameters."""
        if alpha is not None:
            self.agent.alpha = alpha
        if gamma is not None:
            self.agent.gamma = gamma
        if epsilon is not None:
            self.agent.epsilon = epsilon
    
    def get_state_dict(self):
        """Serialize current state for web transmission."""
        return {
            'grid': self.env.grid.tolist(),
            'fog': self.env.fog.tolist(),
            'agent_pos': self.env.agent_pos,
            'episode': self.episode,
            'step_count': self.step_count,
            'total_reward': round(self.total_reward, 2),
            'reward_history': self.reward_history,
            'hyperparameters': {
                'alpha': self.agent.alpha,
                'gamma': self.agent.gamma,
                'epsilon': round(self.agent.epsilon, 3)
            },
            'algorithm': self.current_algorithm,
            'path': self.path,
            'grid_size': self.env.size
        }
    
    def get_q_value_heatmap(self):
        """Generate Q-value heatmap for visualization."""
        heatmap = np.max(self.agent.q_table, axis=2)
        return heatmap.tolist()
    
    def get_policy_map(self):
        """Get the current policy (best action) for each state."""
        policy = np.argmax(self.agent.q_table, axis=2)
        return policy.tolist()
    
    def train_step(self):
        """Execute one training step and return state update."""
        if not hasattr(self, 'current_state') or self.current_state is None:
            self.current_state = self.env.reset()
            self.total_reward = 0
            self.step_count = 0
        
        # Choose and execute action
        action = self.agent.choose_action(self.current_state)
        next_state, reward, done = self.env.step(action)
        
        # Learn from experience
        self.agent.learn(self.current_state, action, reward, next_state)
        
        # Update tracking
        self.current_state = next_state
        self.total_reward += reward
        self.step_count += 1
        
        # Check if episode is done
        if done:
            self.reward_history.append(round(self.total_reward, 2))
            self.episode += 1
            self.current_state = None
            
            # Decay epsilon more gradually
            self.agent.epsilon = max(0.01, self.agent.epsilon * 0.98)
        
        return {
            'state': self.get_state_dict(),
            'done': bool(done),
            'reward': round(float(reward), 2),
            'action': int(action)
        }
    
    def run_pathfinding(self, algorithm='bfs'):
        """Run pathfinding algorithm and return path."""
        self.current_algorithm = algorithm
        self.env.reset()
        
        # Find first treasure
        treasure_pos = None
        for i in range(self.env.size):
            for j in range(self.env.size):
                if self.env.grid[i, j] == 2:
                    treasure_pos = [i, j]
                    break
            if treasure_pos:
                break
        
        if not treasure_pos:
            return {'path': [], 'state': self.get_state_dict()}
        
        start = self.env.agent_pos
        
        if algorithm == 'bfs':
            path = self.agent.bfs(start, treasure_pos)
        elif algorithm == 'astar':
            path = self.agent.a_star(start, treasure_pos)
        else:
            path = []
        
        self.path = path
        return {
            'path': path,
            'state': self.get_state_dict(),
            'algorithm': algorithm
        }
    
    def execute_path_step(self):
        """Execute one step along the computed path."""
        if not self.path:
            return {'done': True, 'state': self.get_state_dict()}
        
        next_pos = self.path.pop(0)
        
        # Determine action to reach next position
        current = self.env.agent_pos
        if next_pos[0] < current[0]:
            action = 0  # up
        elif next_pos[0] > current[0]:
            action = 1  # down
        elif next_pos[1] < current[1]:
            action = 2  # left
        else:
            action = 3  # right
        
        next_state, reward, done = self.env.step(action)
        self.total_reward += reward
        self.step_count += 1
        
        return {
            'state': self.get_state_dict(),
            'done': len(self.path) == 0,
            'reward': round(float(reward), 2),
            'action': int(action)
        }
    
    def run_pathfinding_training(self, algorithm='bfs', max_episodes=40):
        """Run pathfinding algorithm for multiple episodes to collect performance data."""
        self.current_algorithm = algorithm
        self.episode = 0
        self.reward_history = []
        steps_history = []
        
        for episode in range(max_episodes):
            # Reset environment for new episode
            self.env.reset()
            self.total_reward = 0
            self.step_count = 0
            
            # Find first treasure
            treasure_pos = None
            for i in range(self.env.size):
                for j in range(self.env.size):
                    if self.env.grid[i, j] == 2:
                        treasure_pos = [i, j]
                        break
                if treasure_pos:
                    break
            
            if not treasure_pos:
                # No treasure found, record failure
                self.reward_history.append(-10)
                steps_history.append(100)
                continue
            
            # Run pathfinding
            start = self.env.agent_pos
            if algorithm == 'bfs':
                path = self.agent.bfs(start, treasure_pos)
            elif algorithm == 'astar':
                path = self.agent.a_star(start, treasure_pos)
            else:
                path = []
            
            if not path:
                # No path found
                self.reward_history.append(-10)
                steps_history.append(100)
                continue
            
            # Execute the path
            episode_reward = 0
            steps = 0
            for next_pos in path:
                current = self.env.agent_pos
                if next_pos[0] < current[0]:
                    action = 0
                elif next_pos[0] > current[0]:
                    action = 1
                elif next_pos[1] < current[1]:
                    action = 2
                else:
                    action = 3
                
                next_state, reward, done = self.env.step(action)
                episode_reward += reward
                steps += 1
                
                if done:
                    break
            
            self.reward_history.append(round(float(episode_reward), 2))
            steps_history.append(steps)
            self.episode = episode + 1
        
        # Calculate average metrics
        avg_reward = sum(self.reward_history) / len(self.reward_history) if self.reward_history else 0
        avg_steps = sum(steps_history) / len(steps_history) if steps_history else 0
        
        return {
            'algorithm': algorithm,
            'episodes': max_episodes,
            'reward_history': self.reward_history,
            'steps_history': steps_history,
            'avg_reward': round(float(avg_reward), 2),
            'avg_steps': round(float(avg_steps), 2),
            'state': self.get_state_dict()
        }
    
    def load_custom_map(self, map_data):
        """Load a custom map configuration."""
        grid_size = map_data.get('size', 6)
        self.env = Environment(size=grid_size, num_treasures=0, num_fakes=0, num_obstacles=0)
        self.env.reset()
        
        # Clear the grid
        self.env.grid = np.zeros((grid_size, grid_size))
        
        # Place custom elements
        for obstacle in map_data.get('obstacles', []):
            self.env.grid[obstacle[0], obstacle[1]] = -1
        
        for treasure in map_data.get('treasures', []):
            self.env.grid[treasure[0], treasure[1]] = 2
        
        for fake in map_data.get('fakes', []):
            self.env.grid[fake[0], fake[1]] = 3
        
        # Reset agent
        self.agent = Agent(self.env)
        self.current_state = None
        self.episode = 0
        self.step_count = 0
        self.total_reward = 0
        self.reward_history = []
        
        return self.get_state_dict()
