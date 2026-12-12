# Where gold could be

## Sequential Gaussian simulation

**00:00**  Look at these two maps of the same gold deposit. Every measured grade agrees. But watch the gap between those two samples. On one map, a ribbon of high grade joins them. On the other, the ribbon breaks. Which map is wrong? Let's build both, point by point, using sequential Gaussian simulation.

**00:23**  Look straight down at one horizontal slice. The grid spacing is ten metres. Those twenty white rings mark synthetic samples. Treat them as exact point measurements in one geological domain. A and B both exceed two grams of gold per tonne. Is there a continuous route between them above that threshold?

**00:45**  First, we need a scale where a bell curve makes sense. Most of these grades are small. A few stretch way out to the right. Let's sort all twenty, from the smallest to the largest. For this example, each sample represents the same fraction of the population. With clustered drilling, we'd first consider declustering weights.

**01:08**  Follow sample A. Two point one five grams per tonne puts it in seventeenth place. Its share of the distribution runs from eighty to eighty-five percent. Take the middle. That's seventeen minus a half, divided by twenty. Now find the point on a standard normal curve with exactly eighty-two and a half percent of the area to its left.

**01:29**  That point, about zero point nine three five, is A's normal score. B is nineteenth, so its score is about one point four four. Repeat for every rank. Each sample keeps its location and its order. We've changed the scale. A bell-shaped histogram alone doesn't prove joint Gaussian behaviour. That's a modelling assumption we'll use from here on.

**01:56**  How quickly do scores change as we move through the rock? Connect C to D. Thirty metres east, ten north. By Pythagoras, they're just over thirty-one and a half metres apart. Subtract their scores, square the difference, and divide by two. This one pair contributes about zero point seven three six to the experimental semivariogram.

**02:22**  Group pairs by distance, regardless of direction. Our first populated bin goes from twenty-five metres up to, but excluding, thirty-five. Six pairs land here. Add their contributions and divide by six. The result is about zero point three seven five. Plot that at the mean distance. Repeat for the other bins, counting each unordered pair once.

**02:48**  The dots are noisy. We need a model that gives valid covariances at every distance. We'll try a spherical curve, assume no nugget, and set the sill to one for our standard Gaussian model. Until the range, the curve rises along this cubic. Beyond the range, it stays flat. Watch what happens as we change the range.

**03:11**  At each dot, square the vertical error and multiply by the number of pairs. Sum those products and divide by the total pair count. Of these seven candidate ranges, fifty metres gives the smallest error. That's a choice for this lesson. Twenty samples give us very little evidence about short distances or directional differences.

**03:35**  Now flip the curve. For unit variance, covariance equals one minus the semivariogram. At twenty metres it's zero point four three two. At forty metres it's just zero point zero five six. The rings show how far a sample can reach directly. Beyond fifty metres, its covariance is zero.

**03:56**  Four hundred and five points are still unknown. We'll start at Q, halfway between A and B, then visit P, ten metres north. We'll shuffle every remaining point. Choosing these first two makes the arithmetic manageable. All the other observations are at least fifty metres from this whole group, so their weights here are exactly zero.

**04:24**  At Q, simple kriging gives us a conditional distribution. Fill the diagonal with ones, because each score has unit variance. The two off-diagonal entries describe A and B, forty metres apart. The right side describes their distances to Q. Both are twenty metres, so both weights must be equal.

**04:47**  Divide zero point four three two by one point zero five six. Each weight is about zero point four zero nine. Multiply by the two scores and add. That's our conditional mean. The weights needn't sum to one. We're using a known mean of zero, so the remaining weight pulls the estimate toward zero.

**05:08**  How much room is there to be wrong? Start with variance one. Subtract each weight times its covariance with Q. That leaves a variance of about zero point six four seven. Take its square root. The conditional standard deviation is about zero point eight zero four. Stopping at the centre would give us an estimate. Simulation goes one step further.

**05:35**  Draw a uniform random number. With seed one hundred and two, this is our first draw after shuffling. Find the matching quantile of a standard normal. That's about one point one standard deviations above the centre. Multiply by our conditional standard deviation, then add the mean. Q gets a score of about one point eight five six. Keep that value.

**05:59**  Now move north to P. Before seeing Q, both samples sit the same distance away. Using the same two equations gives this mean and variance. Q and P are ten metres apart, so their starting covariance is zero point seven zero four. Subtract the part they share through A and B. What's left is their conditional covariance.

**06:22**  Divide that remaining covariance by Q's conditional variance. That's the fraction of Q's surprise that carries over to P. Our draw at Q was higher than expected. Watch P's bell move right and tighten. Its new centre is about one point three eight five. Its standard deviation falls to about zero point seven.

**06:43**  Take a fresh uniform draw. This one lands just below the middle, giving P a score of about one point three six five. From here, every new point uses all twenty observations and every earlier simulated score. Calculate, draw, remember. The random numbers are independent. The resulting rock grades are spatially connected.

**07:08**  When the last point is filled, we have one realization in Gaussian units. Let's get back to grams per tonne. Find Q's simulated score between the last two entries of our original table. It's almost eighty percent of the way from one score to the next. Move the same fraction between their grades. That gives about five point three two grams per tonne.

**07:30**  Some draws fall outside the sample table. At the low end, we'll scale grade with the remaining lower-tail probability. At the high end, we'll add one point two grams per tonne for each extra score unit. Those are explicit choices. They affect extreme grades. Every measured sample maps straight back to its original value.

**07:51**  Now clear only the simulated points. Keep the samples, the transformation and the covariance model. Change the seed. Q comes out near one gram per tonne this time. Both maps honour the data. One has a high-grade connection. The other doesn't. A single realization can show a possible pattern. It can't tell us how often that pattern occurs.

**08:16**  Run two hundred seeds. At Q, one hundred and eleven grades reach two grams per tonne. That's fifty-five and a half percent. Count the same way at every point to make a probability map. For a mean grade map, average after back transformation. Reversing those two operations can give a very different answer.

**08:36**  A final check. The hard data must match in every map. Across many runs, the scores at Q should approach the predicted mean and variance. With only two hundred draws, expect some scatter. And look at the maps themselves. A probability at one point can't tell us whether an entire route connects.

**08:57**  So let's ask our original question directly. In each realization, start at A. Travel only through points grading at least two grams per tonne. Move north, south, east or west. Can we reach B? In one hundred and ten of our two hundred maps, we can. That's fifty-five percent, conditional on this grid, these data and this model. The uncertainty was in the space between the samples.
