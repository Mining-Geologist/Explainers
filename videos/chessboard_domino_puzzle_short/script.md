# Chessboard domino puzzle

Original presentation of the classic mutilated chessboard problem. Sources: https://math.hmc.edu/funfacts/dominoes-on-a-chessboard-2/ and https://www.cl.cam.ac.uk/~lp15/papers/Reports/mutil.pdf. Manim API reference: https://docs.manim.community/en/stable/examples.html. Blue represents dark squares. Five-second silent prediction. All shown tilings and color counts checked by assertions.

## S1_Challenge

Can you cover this chessboard with dominoes after removing two opposite corners? Each domino must cover exactly two squares that share an edge. No overlaps, no gaps, and no pieces sticking outside the board.

On a complete board, thirty-two dominoes fit perfectly. Remove two corners, and sixty-two squares remain. Thirty-one dominoes have exactly the right area. So surely there must be some clever arrangement? Take five seconds to decide.

## S2_Attempt

Let's try filling the board row by row. We can cover sixty squares, but two isolated squares remain. Maybe rotating some dominoes would fix it? A failed attempt doesn't prove that every arrangement fails.

Instead of searching for arrangements, look at the colors. Slide a domino across the board, then turn it vertically. Every legal placement covers exactly one blue square and one white square.

## S3_Proof

The original chessboard has thirty-two squares of each color. But the two corners we removed were both blue. Now we have thirty blue squares and thirty-two white squares.

Imagine removing one square of each color for every domino we place. After thirty dominoes, there are no blue squares left, but two white squares remain. No final domino can cover them, because white squares never share an edge.

So the answer is impossible, regardless of how clever your arrangement is. The color imbalance cannot change.

## S4_Twist

What if we remove the two top corners instead? Those have opposite colors. Now thirty-one squares of each color remain. In this particular case we can tile the top row with three dominoes and each remaining row with four.

The lesson is bigger than chessboards. Sometimes the fastest way to solve a puzzle is to find something that every legal move preserves. Mathematicians call that an invariant. Did you spot the trick?