# Can rockets evolve?

Original simulated discrete rocket routes. Seed 0; 48 agents; 14 steering genes; tournament selection (4), one-point crossover, 6.5% per-gene mutation and two elite survivors.

## S1_Challenge

Can forty-eight clueless rockets evolve their way through this obstacle course? Every rocket starts at the same spot, and none of them knows the route.

Each rocket has fourteen instructions: move left, straight, or right while moving forward. At first, those instructions are completely random. Watch what happens.

Some get through the first gap. Others hit a wall. Not a single one reaches the target. So instead of designing a route ourselves, what if we let the best attempts reproduce?

## S2_Evolution

First, score every rocket. The farther it travels, the higher its fitness. Distance from the next opening breaks ties. Better performers are more likely to become parents.

Now take two parents and splice their instructions together. The blue segment comes from one parent, the gold segment from the other. This is crossover.

But copying alone cannot invent new instructions. Randomly change a few genes. That is mutation. Keep the two best old solutions, and fill the remaining population with offspring.

## S3_Result

Send the new generation through exactly the same course. Repeat selection, crossover and mutation. The rockets themselves never learn during a flight. Their inherited instructions evolve between flights.

Look at generation eight. A rocket finally passes both walls and reaches the target! Later generations contain many more successful routes, although the number can fluctuate.

By generation twenty, eighteen of our forty-eight rockets succeed. This is a genetic algorithm: random variation generates possibilities, and selection favors useful ones. No perfect solution is guaranteed. But we found a route without telling the rockets how to fly.

Source: https://en.wikipedia.org/wiki/Genetic_algorithm
