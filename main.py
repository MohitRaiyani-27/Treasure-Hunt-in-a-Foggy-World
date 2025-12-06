# main.py
import pygame
import sys
import matplotlib.pyplot as plt
from environment import Environment
from agent import Agent

pygame.init()

CELL_SIZE = 80
GRID_SIZE = 6
WIDTH = HEIGHT = CELL_SIZE * GRID_SIZE

WHITE, BLACK, GRAY = (255, 255, 255), (0, 0, 0), (180, 180, 180)
GREEN, RED, GOLD, BLUE = (0, 255, 0), (255, 0, 0), (255, 215, 0), (0, 0, 255)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Treasure Hunt in a Foggy World (Fast Learning Edition)")

env = Environment(size=GRID_SIZE)
agent = Agent(env)

clock = pygame.time.Clock()
episodes = 40
reward_history = []

for ep in range(episodes):
    state = env.reset()
    done = False
    total_reward = 0

    while not done:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        action = agent.choose_action(state)
        next_state, reward, done = env.step(action)
        agent.learn(state, action, reward, next_state)
        state = next_state
        total_reward += reward

        # Visual feedback (flash when treasure found)
        if reward >= 25:
            screen.fill(GREEN)
            pygame.display.flip()
            pygame.time.delay(150)

        # Draw Grid
        screen.fill(WHITE)
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                rect = pygame.Rect(j*CELL_SIZE, i*CELL_SIZE, CELL_SIZE, CELL_SIZE)
                if env.fog[i, j] == 1:
                    pygame.draw.rect(screen, GRAY, rect)
                elif env.grid[i, j] == -1:
                    pygame.draw.rect(screen, BLACK, rect)
                elif env.grid[i, j] == 2:
                    pygame.draw.rect(screen, GOLD, rect)
                elif env.grid[i, j] == 3:
                    pygame.draw.rect(screen, RED, rect)
                pygame.draw.rect(screen, BLACK, rect, 1)

        ax, ay = env.agent_pos
        pygame.draw.circle(screen, BLUE, (ay*CELL_SIZE + 40, ax*CELL_SIZE + 40), 20)
        pygame.display.flip()
        clock.tick(12)

    # Episode end
    reward_history.append(total_reward)
    print(f"Episode {ep+1}/{episodes} | Total Reward: {total_reward:.2f}")

    if (ep + 1) % 10 == 0:
        avg_reward = sum(reward_history[-10:]) / 10
        print(f"✅ Average reward (last 10 episodes): {avg_reward:.2f}")

    # Decay epsilon
    agent.epsilon = max(0.05, agent.epsilon * 0.92)

# Plot learning curve
plt.plot(reward_history, color="blue", linewidth=2)
plt.title("Agent Learning Curve (Fast Training)")
plt.xlabel("Episode")
plt.ylabel("Total Reward")
plt.grid(True)
plt.show()
