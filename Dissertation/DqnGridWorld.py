import numpy as np
import torch
import torch.nn as nn
import random
from collections import deque
import copy
import matplotlib.pyplot as plt
import string

#from Q learning, unchanged
class GridWorld:
    def __init__(self, rows=5, cols=4, start_state=(1, 1), goal_state=(3, 2)):
        #top left corner 0, 0
        self.rows = rows
        self.cols = cols
        self.start_state = start_state
        self.goal_state = goal_state
        self.state = start_state
        #north, south, east west
        #moving n/s changes row value (n lowers, s increases), e/w changes column (e increases, w lowers)
        self.moves=[(-1, 0), (1, 0), (0, 1), (0, -1)]  # Up, Down, Left, Right
        self.moves__names = ['N', 'S', 'E', 'W']

    def reset(self):
        self.state = self.start_state
        return self.state
    #action will take numbers, for moves array indices: N: 0, S: 1, E: 2, W: 3
    def step(self, action):
        dr, dc = self.moves[action] #delta row/column takes (dr, dc) from moves array
        curr_r, curr_c = self.state
        new_r, new_c = curr_r + dr, curr_c + dc
        #check if new state within bounds, else do not update
        if 0 <= new_r < self.rows and 0 <= new_c < self.cols:
            self.state = (new_r, new_c)

        reward = 10 if self.state == self.goal_state else -1
        done = self.state == self.goal_state
        return self.state, reward, done

    def render(self):
        grid = np.zeros((self.rows, self.cols))
        grid[self.goal_state] = 2  # Mark the goal state
        grid[self.state] = 1       # Mark the current state
        print(grid)

    def state_to_index(self, state):
        #curr r * cols + curr c
        return state[0] * self.cols + state[1]

class QNetwork(nn.Module):
    def __init__(self, n_inputs=20, n_actions=4, hidden=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_inputs, hidden),
            nn.ReLU(),
            nn.Linear(hidden, hidden),
            nn.ReLU(),
            nn.Linear(hidden, n_actions),
        )

    def forward(self, x):
        return self.net(x)
#from DQN Cart Pole, unchanged
class ReplayBuffer:
    def __init__(self, capacity=50_000):
        self.buffer = deque(maxlen = capacity) # oldest entries drop off when full

    def push(self, state, action, reward, next_state, terminated):
        self.buffer.append((state, action, reward, next_state, terminated))

    def sample(self, batch_size):
        batch = random.sample(self.buffer, batch_size) # random, no repeats
        states, actions, rewards, next_states, terminateds = zip(*batch)
        return (
            torch.tensor(np.array(states), dtype=torch.float32),
            torch.tensor(actions, dtype=torch.int64),
            torch.tensor(rewards, dtype=torch.float32),
            torch.tensor(np.array(next_states), dtype=torch.float32),
            torch.tensor(terminateds, dtype=torch.float32),
        )
    
    def __len__(self):
        return len(self.buffer)


def one_hot(env, state): #using as basis vectors (all 0's, 1 in the current state)
    vec = np.zeros(env.rows * env.cols, dtype=np.float32)
    vec[env.state_to_index(state)] = 1.0
    return vec

#since no "env.action_space.sample()" like in CartPole, just directly chose random
def choose_action(q_net, state_vec, epsilon, n_actions=4): 
    if np.random.random() < epsilon:
        return np.random.randint(n_actions)          # explore: random N/S/E/W
    with torch.no_grad():
        q_values = q_net(torch.tensor(state_vec))
    return int(q_values.argmax())                    # exploit: best move

def train_step(q_net, target_net, optimizer, buffer, batch_size=64, gamma=0.99): #unchanged from cart pole
    states, actions, rewards, next_states, terminateds = buffer.sample(batch_size)

    # predicted Q-value of current action taken in current state s
    q_values = q_net(states)                                          # shape [64, 2]
    q_taken = q_values.gather(1, actions.unsqueeze(1)).squeeze(1)     # shape [64]

    # Q-learning target: reward + gamma * best next Q (just reward if pole fell)
    with torch.no_grad():
        next_q = target_net(next_states).max(dim=1).values           # shape [64]
        targets = rewards + gamma * next_q * (1 - terminateds)

    # loss = average squared error between prediction and target
    loss = nn.functional.mse_loss(q_taken, targets)

    # gradient descent: backprop + update the weights
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    return loss.item()

def evaluate(q_net, max_steps=100):
    env = GridWorld()
    state = env.reset()
    total_reward = 0
    for step in range(max_steps):
        action = choose_action(q_net, one_hot(env, state), epsilon=0.0)
        state, reward, done = env.step(action)
        total_reward += reward
        if done:
            return total_reward, step + 1
    return total_reward, max_steps          # never reached the goal

def train_dqn_grid(number_of_episodes=300, seed=0, gamma=0.95, max_steps=100): #similar to train_dqn_cartpole, but for gridworld
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    env = GridWorld()
    q_net = QNetwork()
    target_net = QNetwork()
    target_net.load_state_dict(q_net.state_dict())
    optimizer = torch.optim.Adam(q_net.parameters(), lr=1e-3)
    buffer = ReplayBuffer()

    batch_size = 64
    warmup_steps = 500
    target_sync_every = 200
    epsilon_min = 0.05

    episode_rewards = []
    total_steps = 0
    best_score = -np.inf
    best_weights = copy.deepcopy(q_net.state_dict())

    for episode in range(number_of_episodes):
        state = env.reset()
        epsilon = max(epsilon_min, 1.0 - episode / (0.5 * number_of_episodes))
        total_reward = 0

        for step in range(max_steps):
            s_vec = one_hot(env, state)
            action = choose_action(q_net, s_vec, epsilon)
            next_state, reward, done = env.step(action)
            buffer.push(s_vec, action, reward, one_hot(env, next_state), done)

            if len(buffer) >= warmup_steps:
                train_step(q_net, target_net, optimizer, buffer, batch_size, gamma)

            total_steps += 1
            if total_steps % target_sync_every == 0:
                target_net.load_state_dict(q_net.state_dict())

            state = next_state
            total_reward += reward
            if done:
                break

        episode_rewards.append(total_reward)

        if (episode + 1) % 20 == 0:
            score, steps = evaluate(q_net)
            if score >= best_score: #was just > to catch 8 (best score) this allows to keep the MOST RECENT
                best_score = score
                best_weights = copy.deepcopy(q_net.state_dict())
            print(f"Episode {episode + 1}: avg reward (last 20) = "
                  f"{np.mean(episode_rewards[-20:]):.1f}, greedy = {score} in {steps} steps, "
                  f"epsilon = {epsilon:.2f}")

    best_net = QNetwork()
    best_net.load_state_dict(best_weights)
    return episode_rewards, best_net, best_score

# ---------- test ----------
rewards, best_net, best_score = train_dqn_grid(300, seed=0)
env = GridWorld()

score, steps = evaluate(best_net)
print(f"\nBest network: reward {score} in {steps} steps (optimal: 8 in 3 steps)")

# Q-values at the start cell F
with torch.no_grad():
    q_f = best_net(torch.tensor(one_hot(env, env.start_state)))
print("Q-values at F (N, S, E, W):", q_f)

# greedy policy grid, same format as your tabular version
letters = string.ascii_uppercase[:env.rows * env.cols]
with torch.no_grad():
    for r in range(env.rows):
        row_str = ""
        for c in range(env.cols):
            label = letters[env.state_to_index((r, c))]
            if (r, c) == env.goal_state:
                row_str += f" {label}:G "
            else:
                q = best_net(torch.tensor(one_hot(env, (r, c))))
                row_str += f" {label}:{env.moves__names[int(q.argmax())]} "
        print(row_str)

# reward plot, same style as your tabular gridworld plot
window = 10
moving_avg = np.convolve(rewards, np.ones(window) / window, mode='valid')
plt.figure(figsize=(8, 4))
plt.plot(rewards, color='tab:blue', alpha=0.6, label='Reward per episode')
plt.plot(range(window - 1, len(rewards)), moving_avg, color='tab:orange', label=f'{window}-episode average')
plt.xlabel('Episode')
plt.ylabel('Total Reward')
plt.title('GridWorld DQN progress (seed 0)')
plt.legend()
plt.show()