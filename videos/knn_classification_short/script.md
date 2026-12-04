# K nearest neighbors

Original synthetic example. Euclidean distances 1,2,3,4,5; class votes verified in code. Reference: https://scikit-learn.org/stable/modules/neighbors.html. Animation API: https://docs.manim.community/en/stable/examples.html (Transform, LaggedStart).

Can a machine classify something it has never seen, without fitting a complicated equation? Imagine these blue circles and gold squares are labeled examples, positioned using two measured features.

A new white point appears. We want to predict its class. The simplest idea is to copy the label of its closest example. Watch the distances from the new point.

The nearest example is a blue circle, so with one neighbor our prediction is blue. But what if that single example is unusual or mislabeled?

Instead, let us look at the three closest examples. Their distances are one, two and three units. Two are gold squares and one is blue. Take a moment to predict the winner.

Gold wins the majority vote. This is K nearest neighbors. K is simply the number of nearby examples we consult.

What happens if we increase K again? With five neighbors, three are blue and two are gold. The prediction changes back to blue, even though the new point never moved.

Small K can be sensitive to noise. Larger K can smooth out local patterns, but too large a value may hide meaningful differences. We usually choose K using validation data.

There is another catch. Distance depends on the units of our features. If we stretch the horizontal feature by a factor of ten, points that were close can become far apart.

That is why scaling features appropriately often matters before using distance based methods. We have used ordinary Euclidean distance and equal votes here, although other distances and weighted votes are possible.

So K nearest neighbors predicts by comparing a new observation with stored examples. No complicated fitted boundary is needed. Just distance, neighbors and a vote.