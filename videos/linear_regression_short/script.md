# Linear regression

Original synthetic observations; blue data, yellow fit, red residuals, teal error and prediction. OLS reference: https://scikit-learn.org/stable/modules/linear_model.html#ordinary-least-squares. Animation API: https://docs.manim.community/en/stable/examples.html. Exact SSE checked independently and NumPy least squares asserted in scene code.

## S1_Question

Imagine we want to predict an exam score from hours of practice. These five blue dots are invented observations. More practice generally means a higher score, but the points do not form a perfect line.

We could predict the same score for everyone: forty. But that ignores the relationship between practice and performance. What if we tilt the line instead?

## S2_Errors

Every vertical red segment measures the difference between an observed score and the line's prediction. These differences are called residuals.

Why not simply add the errors? Positive and negative errors can cancel, even when the predictions are terrible. Instead, square each residual before adding them. Larger mistakes now receive a larger penalty.

For the horizontal line, the sum of squared residuals is eleven hundred. Can we make that number smaller by tilting the line?

## S3_Fit

Watch the line rotate around the center of the data. As the slope increases, the squared error shrinks. A slope of five cuts the error to three hundred fifty.

The best slope for these observations is ten, with an intercept of ten. Does that mean perfect predictions? Not quite. These observations have noise, and the minimum squared error is still one hundred.

This is ordinary least squares: choose the slope and intercept that minimize the sum of squared residuals.

## S4_Predict

Now someone practices for three and a half hours. Our fitted line predicts forty-five points. The prediction is an estimate, not a guarantee.

Linear regression works when a straight line is a useful approximation. It cannot prove that practice causes higher scores, and predictions far outside the observed range may be unreliable.

From scattered observations to a simple prediction: that is the power of linear regression.