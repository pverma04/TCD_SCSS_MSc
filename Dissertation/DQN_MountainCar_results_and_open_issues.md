# DQN MountainCar: results and open issues

Setup used for all results below: Double DQN (MSE loss), Q-network 2-64-64-3, inputs normalized to [-1, 1], replay buffer 50k, batch 64, target network synced every 500 steps, 1,000 warm-up steps, epsilon 1.0 -> 0.05 over the first 20% of 1,000 episodes, best checkpoint (`>=`) chosen every 25 episodes by a 10-episode greedy check on seeds 20,000+.

**Greedy eval** = 100 episodes, epsilon = 0, no learning, held-out seeds 10,000+.

---

## Results (latest 3)

### Result 1: 5 seeds, before the exploration fix

**What changed:** nothing in learning. The seed-0 setup was run on seeds 0-4 to check whether seed 0 was typical.

| Seed | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Greedy eval | -101.1, 100% | -200.0, 0% | -200.0, 0% | -200.0, 0% | -200.0, 0% |

**Meaning:** 1 of 5 seeds solved. On the other 4 the agent never reached the flag, so it only ever saw -1 rewards and had nothing to learn from. Single-step random actions switch direction almost every step and never build momentum. Settings had been tuned watching seed 0 only.

Plot: `plots/mountaincar_double_dqn_5seeds_no_hold.png`

### Result 2: 20-step held random actions, seeds 1-4 (the failed seeds)

**What changed:** exploration only (task and reward unchanged). A random action is held for 20 steps, but only while epsilon > epsilon_min (exploration phase):

```python
hold = HOLD_STEPS if epsilon > epsilon_min else 1
if hold_left > 0:
    action = held_action; hold_left -= 1
elif np.random.random() < epsilon:
    held_action = env.action_space.sample(); action = held_action; hold_left = hold - 1
else:
    action = choose_action(q_net, state, 0.0, env)
```

**Why 20:** simulation of Mountain Car physics, 2,000 random episodes per setting, share reaching the flag within 200 steps:

| Random action held for | 1 | 5 | 10 | 15 | **20** | 30 |
|---|---|---|---|---|---|---|
| Goal reached | 0.0% | 0.1% | 2.4% | 8.7% | **12.7%** | 16.9% |

| Seed | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Before | -200.0, 0% | -200.0, 0% | -200.0, 0% | -200.0, 0% |
| After | **-100.8, 100%** | **-101.0, 100%** | **-105.1, 99%** | **-109.0, 100%** |

Across seeds: **-104.0 ± 3.4, goal rate ~100%.** All seeds got goal-reaching episodes within the first 25 episodes.

Plot: `plots/mountaincar_double_dqn_hold20_seeds1-4.png`

### Result 3 (reported result): fresh seeds 5-9, no further changes

**What changed:** nothing. Seeds 0-4 were used to choose the fix, so seeds 5-9 give an unbiased test of the final setup.

| Seed | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|
| Greedy eval | -101.2, 100% | -101.8, 100% | -101.7, 100% | -101.5, 100% | -104.3, 100% |

**Across seeds: -102.1 ± 1.1, goal rate 100% on all 5 seeds.** Better than the -110 "solved" benchmark and the tabular result (-142.6 ± 4.2).

Note: the printed summary labelled these as seeds 0-4 (an `enumerate` labelling bug, not yet fixed in the code); the per-seed values above are correct.

Plot: `plots/mountaincar_double_dqn_hold20_fresh_seeds5-9.png`

---

## Open issues for discussion

### 1. Late-training instability
The training curve peaks at about -113 (episodes 400-600), then drifts down to about -125 to -140. Greedy checks also dip to 20-50% goal rate at times (e.g. seed 5: 20% at ep 825, 40% at ep 950) before recovering. The final results are stable only because checkpointing keeps the best network.
- **Question:** is reporting the best checkpoint acceptable, or should the final network's performance also be reported?
- **Possible fixes:** soft (Polyak) target updates, a decaying learning rate, lower epsilon_min.

### 2. The hold length is a hand-picked heuristic
20 steps was chosen using knowledge of Mountain Car's dynamics (it needs long, sustained pushes). It would not transfer to other environments as is.
- **Question:** is a fixed hold acceptable, or should I use temporally-extended epsilon-greedy (random hold duration, Dabney et al. 2021)?
- **Question:** would a novelty/count-based exploration bonus be a better fit for the dissertation, since traffic rewards are also sparse and delayed?

### 3. Variant comparisons rest on one seed
On seed 0: plain DQN -103.0, Huber -104.7, Double DQN -101.1. Huber clearly learned slower (goals reliable at ~ep 750 vs ~400), but the ~2-step differences between final scores are within seed-to-seed variation.
- **Question:** is a multi-seed ablation (plain vs Double DQN, MSE vs Huber) worth running, or is it enough to state Double DQN as the chosen method?

### 4. Checkpoint selection is noisy
Each check is only 10 greedy episodes, so one failure moves the goal rate by 10 points. A bigger check is more reliable but slower.
- **Question:** is 10 episodes enough, given the final evaluation uses 100 held-out episodes?

### 5. Reporting when seeds disagree
Before the fix, mean ± std (-180.2 ± 39.6, 20% goal) hid that 4 of 5 seeds failed completely. Reporting per seed ("1/5 solved") was clearer.
- **Question:** preferred reporting format for the dissertation (per-seed tables, median, success count)?

### 6. Remaining work
- CartPole DQN: switch checkpoint to `>=`, add Double DQN, run multiple seeds (currently seed 0 only: 500 ± 0)
- GridWorld DQN: run multiple seeds (seed 0 matches exact Q-values, Q(F,E) = 7.08)
- Fix the seed-labelling bug in the summary print
- Next step towards the dissertation: a traffic environment (e.g. SUMO), and possibly continuous-action methods (DDPG/TD3/SAC) for vehicle control
