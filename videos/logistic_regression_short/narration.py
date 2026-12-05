FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
  "S1_Problem": [
    "Can a straight line predict whether someone passes an exam? Imagine these blue dots are failed exams and the gold dots are passes. Each dot represents a different amount of study time.",
    "A straight line might seem reasonable. But extend it far enough and it predicts negative probabilities or probabilities above one. Neither makes sense. What shape could stay between zero and one?"
  ],
  "S2_Curve": [
    "Instead of predicting probability directly, we calculate a score. In this illustrative model, the score is study hours minus three. At three hours the score is zero.",
    "Now pass that score through a sigmoid function. Negative scores become probabilities below one half. Positive scores become probabilities above one half. Zero becomes exactly one half. The curve approaches zero and one without crossing them."
  ],
  "S3_Predict": [
    "At one hour, the score is minus two, giving about twelve percent. At five hours, the score is two, giving about eighty-eight percent. Notice how the curve flattens near both extremes.",
    "To make a yes or no prediction, we can choose a threshold of fifty percent. Above it, predict a pass. Below it, predict a fail. But that threshold can change depending on the cost of mistakes."
  ],
  "S4_Learn": [
    "Where did the score come from? In real logistic regression, we learn the slope and intercept from labeled examples, usually by minimizing log loss. Confident wrong predictions receive a particularly large penalty.",
    "Our example used chosen coefficients, not a fitted dataset. The key idea is that a linear score becomes a probability through the sigmoid. That is why logistic regression, despite its name, is commonly used for classification."
  ]
}
SCENE_ORDER = list(NARRATION)
