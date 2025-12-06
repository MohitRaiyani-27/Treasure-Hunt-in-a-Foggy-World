# agent.py
import numpy as np
import heapq
from collections import deque
import random

class Agent:
    def __init__(self, env, alpha=0.5, gamma=0.9, epsilon=0.3):
        self.env = env
        self.q_table = np.zeros((env.size, env.size, 4))
        self.alpha = alpha  # Learning rate (increased from 0.4)
        self.gamma = gamma  # Discount factor
        self.epsilon = epsilon  # Exploration rate (reduced from 0.4)

    # ---------- SEARCH ALGORITHMS ----------
    def bfs(self, start, goal):
        queue = deque([start])
        came_from = {tuple(start): None}
        while queue:
            current = queue.popleft()
            if current == goal:
                break
            for neighbor in self.env.get_neighbors(current):
                if tuple(neighbor) not in came_from:
                    queue.append(neighbor)
                    came_from[tuple(neighbor)] = tuple(current)  # Store as tuple, not list
        return self.reconstruct_path(came_from, start, goal)

    def a_star(self, start, goal):
        def heuristic(a, b):
            return abs(a[0]-b[0]) + abs(a[1]-b[1])
        frontier = [(0, tuple(start))]
        came_from = {tuple(start): None}
        cost_so_far = {tuple(start): 0}

        while frontier:
            _, current = heapq.heappop(frontier)
            if current == tuple(goal):
                break
            for neighbor in self.env.get_neighbors(current):
                new_cost = cost_so_far[current] + 1
                if tuple(neighbor) not in cost_so_far or new_cost < cost_so_far[tuple(neighbor)]:
                    cost_so_far[tuple(neighbor)] = new_cost
                    priority = new_cost + heuristic(neighbor, goal)
                    heapq.heappush(frontier, (priority, tuple(neighbor)))
                    came_from[tuple(neighbor)] = current
        return self.reconstruct_path(came_from, start, goal)

    def reconstruct_path(self, came_from, start, goal):
        current = tuple(goal)
        path = []
        while current != tuple(start):
            path.append(list(current))  # Convert tuple to list for JSON serialization
            current = came_from.get(current)
            if current is None: return []
        path.reverse()
        return path

    # ---------- Q-LEARNING ----------
    def choose_action(self, state):
        if random.uniform(0, 1) < self.epsilon:
            return random.randint(0, 3)
        x, y = state
        return np.argmax(self.q_table[x, y])

    def learn(self, state, action, reward, next_state):
        x, y = state
        nx, ny = next_state
        predict = self.q_table[x, y, action]
        target = reward + self.gamma * np.max(self.q_table[nx, ny])
        self.q_table[x, y, action] += self.alpha * (target - predict)
