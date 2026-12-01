import gymnasium as gym
import numpy as np
import torch
import torch.nn as nn
import random
from collections import deque
import copy
import matplotlib.pyplot as plt

#ADDED A HOLD_STEPS variable to hold each random action for a number of steps during exploration, 
# to help build momentum in MountainCar. This is only used during the exploration phase, 
# and is set to 1 (no holding) during the exploitation phase.
#Seeing good changes come with this, unsure if this is the exact best way to move forward. 
# No holding had seeds 1-4 getting only 0% acheivemt

# scale position [-1.2, 0.6] and velocity [-0.07, 0.07] both to [-1, 1]
OBS_LOW = np.array([-1.2, -0.07], dtype=np.float32)
OBS_HIGH = np.array([0.6, 0.07], dtype=np.float32)

class QNetwork(nn.Module):
    def __init__(self, n_inputs=2, n_actions=3, hidden=64):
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


def normalize(state):
    return (2 * (state - OBS_LOW) / (OBS_HIGH - OBS_LOW) - 1).astype(np.float32)

def choose_action(q_net, state, epsilon, env): # epsilon-greedy action selection
    if np.random.random() < epsilon:
        return env.action_space.sample()    #explore
    with torch.no_grad():
        q_values = q_net(torch.tensor(state, dtype = torch.float32))
    
    return int(q_values.argmax())           #exploit

def train_step(q_net, target_net, optimizer, buffer, batch_size=64, gamma=0.99):
    states, actions, rewards, next_states, terminateds = buffer.sample(batch_size)

    # predicted Q-value of current action taken in current state s
    q_values = q_net(states)                                          # shape [64, 2]
    q_taken = q_values.gather(1, actions.unsqueeze(1)).squeeze(1)     # shape [64]

    # Q-learning target: reward + gamma * best next Q (just reward if pole fell)
    with torch.no_grad():
        best_next_actions = q_net(next_states).argmax(dim=1, keepdim=True)        
        next_q = target_net(next_states).gather(1, best_next_actions).squeeze(1) 
        targets = rewards + gamma * next_q * (1 - terminateds)


    # loss = average squared error between prediction and target
    loss = nn.functional.mse_loss(q_taken, targets)
    #loss = nn.functional.smooth_l1_loss(q_taken, targets)

    # gradient descent: backprop + update the weights
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    return loss.item()

def evaluate(q_net, n_episodes=100, seed=10_000):
    # test the learned policy: no exploration, no learning 
    env = gym.make("MountainCar-v0")
    rewards, successes = [], []
    for i in range(n_episodes):
        state, info = env.reset(seed=seed + i)
        total_reward = 0
        episode_over = False
        while not episode_over:
            action = choose_action(q_net, normalize(state), 0.0, env) # EPSILON = 0 FOR GREEDY EVAL
            state, reward, terminated, truncated, info = env.step(action)
            total_reward += reward
            episode_over = terminated or truncated
        rewards.append(total_reward)
        successes.append(terminated)
    env.close()
    return np.mean(rewards), np.mean(successes)

def train_dqn_mc(number_of_episodes=600, seed=0):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    env = gym.make("MountainCar-v0")
    env.action_space.seed(seed)

    q_net = QNetwork()
    target_net = QNetwork()
    target_net.load_state_dict(q_net.state_dict())
    optimizer = torch.optim.Adam(q_net.parameters(), lr=1e-3)
    buffer = ReplayBuffer()

    batch_size = 64
    warmup_steps = 1000
    target_sync_every = 500
    epsilon_min = 0.05
    #FOR TESTING PURSPOSES
    HOLD_STEPS = 20          # hold each random action this long during exploration

    episode_rewards = []
    episode_successes = []
    total_steps = 0
    best_score = -np.inf
    best_weights = copy.deepcopy(q_net.state_dict())

    for episode in range(number_of_episodes):
        state, info = env.reset(seed=seed if episode == 0 else None)
        state = normalize(state)
        epsilon = max(epsilon_min, 1.0 - episode / (0.2 * number_of_episodes)) #decay over first 20% instead of 60% (much faster)
        held_action, hold_left = 0, 0 #TESTING PURPOSE
        total_reward = 0
        episode_over = False

        while not episode_over:
            hold = HOLD_STEPS if epsilon > epsilon_min else 1   # hold only during exploration phase
            if hold_left > 0:
                action = held_action                            # keep repeating the random action
                hold_left -= 1
            elif np.random.random() < epsilon:
                held_action = env.action_space.sample()         # new random action...
                action = held_action
                hold_left = hold - 1                            # ...held for `hold` steps
            else:
                action = choose_action(q_net, state, 0.0, env)  # greedy
            #action = choose_action(q_net, state, epsilon, env)
            next_state, reward, terminated, truncated, info = env.step(action)
            next_state = normalize(next_state)
            buffer.push(state, action, reward, next_state, terminated)

            if len(buffer) >= warmup_steps:
                train_step(q_net, target_net, optimizer, buffer, batch_size)

            total_steps += 1
            if total_steps % target_sync_every == 0:
                target_net.load_state_dict(q_net.state_dict())

            state = next_state
            total_reward += reward
            episode_over = terminated or truncated

        episode_rewards.append(total_reward)
        episode_successes.append(terminated)

        if (episode + 1) % 25 == 0:
            recent_goals = sum(episode_successes[-25:])
            score, goal_rate = evaluate(q_net, n_episodes=10, seed=20_000)   
            if score >= best_score:                                          
                best_score = score
                best_weights = copy.deepcopy(q_net.state_dict())
            print(f"Episode {episode + 1}: avg reward (last 25) = "
                  f"{np.mean(episode_rewards[-25:]):.1f}, goals (last 25) = "
                  f"{recent_goals} ({recent_goals / 25 * 100:.0f}%), "
                  f"greedy = {score:.1f} ({goal_rate * 100:.0f}% goal), "     
                  f"epsilon = {epsilon:.2f}")

    env.close()
    best_net = QNetwork()                                  
    best_net.load_state_dict(best_weights)
    return episode_rewards, episode_successes, best_net, best_score   

# ---------- multi-seed run ----------
n_runs = 5
results = []
seeds = [5, 6, 7, 8, 9]  # different seeds for each run
for run in seeds:
    print(f"\n===== Seed {run} =====")
    rewards, successes, best_net, best_score = train_dqn_mc(1000, seed=run)
    eval_reward, eval_goal_rate = evaluate(best_net)
    results.append((rewards, best_net, eval_reward, eval_goal_rate))
    print(f"Seed {run} greedy eval: reward {eval_reward:.1f}, goal rate {eval_goal_rate * 100:.0f}%")

# per-seed summary + overall
print("\n===== Summary =====")
for run, (_, _, r, g) in enumerate(results):
    print(f"Seed {run}: reward {r:.1f}, goal rate {g * 100:.0f}%")
eval_rewards = [r[2] for r in results]
eval_rates = [r[3] for r in results]
print(f"\nAcross seeds: reward {np.mean(eval_rewards):.1f} ± {np.std(eval_rewards):.1f}, "
      f"goal rate {np.mean(eval_rates) * 100:.0f}%")

# plot: mean ± std across seeds, GridWorld style
window = 20
rolling_runs = np.array([
    np.convolve(r[0], np.ones(window) / window, mode='valid')
    for r in results
])
mean = rolling_runs.mean(axis=0)
std = rolling_runs.std(axis=0)
x = np.arange(window - 1, window - 1 + len(mean))

plt.figure(figsize=(8, 4))
plt.plot(x, mean, color='tab:orange', label=f'Mean of {n_runs} seeds ({window}-episode average)')
plt.fill_between(x, np.clip(mean - std, -200, None), mean + std,
                 color='tab:orange', alpha=0.2, label='±1 std')
plt.axhline(-110, color='grey', linestyle='--', linewidth=1, label='"Solved" threshold (-110)')
plt.xlabel('Episode')
plt.ylabel('Total Reward')
plt.title(f'MountainCar Double DQN ({n_runs} seeds)')
plt.ylim(-205, -80)
plt.legend()
plt.show()







#NOTE: Huber loss suffered more loss at the start, but got MUCH more stable towards the end
#Episode 25: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -200.0 (0% goal), epsilon = 0.88
#Episode 50: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -200.0 (0% goal), epsilon = 0.76
#Episode 75: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -200.0 (0% goal), epsilon = 0.63
#Episode 100: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -200.0 (0% goal), epsilon = 0.51
#Episode 125: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -200.0 (0% goal), epsilon = 0.38
#Episode 150: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -200.0 (0% goal), epsilon = 0.26
#Episode 175: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -20０.０ (０% goal), epsilon = ０.１３
#Episode 200: avg reward (last 25) = -198.5, goals (last 25) = 1 (4%), greedy = -200.0 (0% goal), epsilon = 0.05
#Episode 225: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -200.0 (0% goal), epsilon = 0.05
#Episode 250: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -200.0 (0% goal), epsilon = 0.05
#Episode 275: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -196.6 (10% goal), epsilon = 0.05
#Episode 300: avg reward (last 25) = -197.8, goals (last 25) = 1 (4%), greedy = -200.0 (0% goal), epsilon = 0.05
#Episode 325: avg reward (last 25) = -2００.０, goals (last 25) = ０ (０%), greedy = -２００.０ (０% goal), epsilon = ０.０５
#Episode 35０: avg reward (last ２５) = -２００.０, goals (last ２５) = ０ (０%), greedy = -２００.０ (０% goal), epsilon = ０.０５
#Episode 37５: avg reward (last ２５) = -２００.０, goals (last ２５) = ０ (０%), greedy = -２００.０ (１% goal), epsilon = ₀.₀５
#Episode 450: avg reward (last 25) = -194.9, goals (last 25) = 4 (16%), greedy = -200.0 (0% goal), epsilon = 0.05
#Episode 475: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -200.0 (0% goal), epsilon = 0.05
#Episode 500: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -200.0 (0% goal), epsilon = 0.05
#Episode 525: avg reward (last 25) = -183.6, goals (last 25) = 10 (40%), greedy = -145.8 (100% goal), epsilon = 0.05
#Episode 550: avg reward (last 25) = -186.6, goals (last 25) = 9 (36%), greedy = -194.6 (10% goal), epsilon = 0.05
#Episode 575: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -188.8 (10% goal), epsilon = 0.05
#Episode 600: avg reward (last 25) = -200.0, goals (last 25) = 0 (0%), greedy = -200.0 (0% goal), epsilon = 0.05
#Episode 625: avg reward (last 25) = -180.1, goals (last 25) = 11 (44%), greedy = -200.0 (0% goal), epsilon = 0.05
#Episode 650: avg reward (last 25) = -137.9, goals (last 25) = 24 (96%), greedy = -116.3 (100% goal), epsilon = 0.05
#Episode 675: avg reward (last 25) = -136.1, goals (last 25) = 24 (96%), greedy = -162.8 (40% goal), epsilon = 0.05
#Episode 700: avg reward (last 25) = -150.4, goals (last 25) = 22 (88%), greedy = -158.6 (90% goal), epsilon = 0.05
#Episode 725: avg reward (last 25) = -149.1, goals (last 25) = 21 (84%), greedy = -143.8 (100% goal), epsilon = 0.05
#Episode 750: avg reward (last 25) = -142.3, goals (last 25) = 25 (100%), greedy = -114.6 (100% goal), epsilon = 0.05
#Episode 775: avg reward (last 25) = -121.1, goals (last 25) = 25 (100%), greedy = -112.6 (100% goal), epsilon = 0.05
#Episode 800: avg reward (last 25) = -120.0, goals (last 25) = 25 (100%), greedy = -112.5 (100% goal), epsilon = 0.05
#Episode 875: avg reward (last 25) = -109.5, goals (last 25) = 25 (100%), greedy = -105.9 (100% goal), epsilon = 0.05
#Episode 900: avg reward (last 25) = -109.2, goals (last 25) = 25 (100%), greedy = -104.1 (100% goal), epsilon = 0.05
#Episode 925: avg reward (last 25) = -110.4, goals (last 25) = 25 (100%), greedy = -105.2 (100% goal), epsilon = 0.05
#Episode 950: avg reward (last 25) = -115.8, goals (last 25) = 25 (100%), greedy = -104.2 (100% goal), epsilon = 0.05
#Episode 975: avg reward (last 25) = -115.2, goals (last 25) = 25 (100%), greedy = -106.1 (100% goal), epsilon = 0.05
#Episode 1000: avg reward (last 25) = -118.8, goals (last 25) = 25 (1００%), greedy = -１０７．４ (１００% goal), epsilon = ０．０５

#Best checkpoint score (１０-episode check): -１０１．８
#Greedy eval of best network (１００ episodes): reward -１０４．７, goal rate １００%