# Reinforcement learning: learn by doing

## S1_Explore

How can a machine learn a game without being told the correct moves? Imagine this little robot in a maze. Green is the goal, red is a trap, and the grey cells are walls.

It starts knowing nothing about which direction to choose. In its first attempt, it moves right, then up, and falls into the trap. That earns a negative reward.

On another exploratory attempt, it finds the goal. That earns ten points. We call the robot an agent, the maze its environment, and each complete attempt an episode.

## S2_Learn

But how does a reward at the end teach the robot what to do earlier? One method is Q learning. It keeps a score for each possible action at each location.

Initially every score is zero. At this square, going up reaches the goal. With a learning rate of one half, the score moves halfway toward the reward of ten, becoming five.

On the next successful attempt, the square before that learns from the estimated future reward. Discount it by point nine, then take half the difference. The new score is two point two five. Good news travels backward.

## S3_Train

Should the agent always take its favorite action? Not yet. It sometimes explores randomly, and otherwise exploits what it has learned. We gradually reduce the probability of exploration.

Watch the arrows appear as actual Q learning trains on hundreds of episodes. Each arrow represents the best positive action estimate at that square. The reward signal is shaping a policy.

## S4_Use

After training, stop exploring and follow the highest scoring actions. Our agent reaches the goal in six moves, avoiding the trap. It has learned from interaction rather than labeled answers.

This is reinforcement learning: learning decisions to maximize long term reward. Real systems may use neural networks instead of a small table, but the feedback loop remains central.

Original fixed-seed Q-learning simulation. Three guided exploratory demonstrations precede 300 epsilon-greedy episodes. Alpha=.5, gamma=.9, terminal rewards +10 and -5; all other rewards zero. Source: Sutton & Barto, Reinforcement Learning: An Introduction, second edition, section 6.5. The first three episodes illustrate chosen exploratory action sequences, not random draws. Policy arrows show best positive estimates. Final greedy path is asserted in model.py.
