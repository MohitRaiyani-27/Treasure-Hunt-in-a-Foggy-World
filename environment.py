# environment.py
import numpy as np
import random

class Environment:
    def __init__(self, size=6, num_treasures=2, num_fakes=1, num_obstacles=4):
        self.size = size
        self.num_treasures = num_treasures
        self.num_fakes = num_fakes
        self.num_obstacles = num_obstacles
        self.reset()

    def reset(self):
        self.grid = np.zeros((self.size, self.size))
        self.fog = np.ones((self.size, self.size))
        self.step_count = 0  # Reset step counter

        positions = random.sample(
            range(self.size * self.size),
            self.num_treasures + self.num_fakes + self.num_obstacles
        )

        treasures = positions[:self.num_treasures]
        fakes = positions[self.num_treasures:self.num_treasures + self.num_fakes]
        obstacles = positions[-self.num_obstacles:]

        for t in treasures:
            x, y = divmod(t, self.size)
            self.grid[x, y] = 2
        for f in fakes:
            x, y = divmod(f, self.size)
            self.grid[x, y] = 3
        for o in obstacles:
            x, y = divmod(o, self.size)
            self.grid[x, y] = -1

        # Start agent near center
        center = self.size // 2
        self.agent_pos = [center, center]
        self.fog[center, center] = 0
        return self.agent_pos

    def get_neighbors(self, pos):
        x, y = pos
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        neighbors = []
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.size and 0 <= ny < self.size:
                if self.grid[nx, ny] != -1:
                    neighbors.append((nx, ny))
        return neighbors

    def step(self, action):
        x, y = self.agent_pos
        if action == 0: x -= 1  # up
        elif action == 1: x += 1  # down
        elif action == 2: y -= 1  # left
        elif action == 3: y += 1  # right

        # Track steps to prevent infinite episodes
        if not hasattr(self, 'step_count'):
            self.step_count = 0
        self.step_count += 1

        # Out of bounds - penalize but don't move
        if x < 0 or y < 0 or x >= self.size or y >= self.size:
            return self.agent_pos, -5, False

        # Hit obstacle - penalize but don't move
        if self.grid[x, y] == -1:
            return self.agent_pos, -10, False

        # Valid move - update position
        self.agent_pos = [x, y]
        self.fog[x, y] = 0

        # Calculate reward
        if self.grid[x, y] == 2:
            reward = 25  # Found treasure!
            self.grid[x, y] = 0
        elif self.grid[x, y] == 3:
            reward = -2  # Fake treasure
            self.grid[x, y] = 0
        else:
            reward = -0.1  # Small penalty for movement (was -0.5)

        # Check if episode is done
        done = np.sum(self.grid == 2) == 0 or self.step_count >= 100
        return self.agent_pos, reward, done
