FORMAT = "short"
MAX_DURATION = 180
NARRATION = {
    "S1_Guess": [
        "How can a computer learn from a mistake? Imagine a tiny artificial neuron that must learn one simple rule: double the input.",
        "Give it the number two. It multiplies that by an adjustable weight. Our weight starts at zero point five, so the prediction is one. The correct answer is four.",
        "The gap between the prediction and the answer is an error. We can turn that error into a number called a loss. The smaller the loss, the better the prediction."
    ],
    "S2_Learn": [
        "Imagine the loss as a landscape. Every possible weight has a different loss. Our starting weight is here, far from the bottom.",
        "The slope tells us which way to move to reduce the loss. Take a small step downhill. With our chosen step size, the weight moves from zero point five to one point one. The next prediction is two point two.",
        "Do it again and again. Each step uses the current slope. The weight approaches two, and the predicted answer approaches four. This is gradient descent."
    ],
    "S3_Network": [
        "Real neural networks contain many connected artificial neurons. Each connection has an adjustable weight. Layers combine simple operations with nonlinear functions to learn more complicated patterns.",
        "The prediction flows forward through the network. A loss compares it with the training answer. Then backpropagation computes how changing each weight would affect that loss, using the chain rule. An optimizer uses those gradients to update the weights.",
        "Training on one example is not enough to learn reliably in general. Real models use many examples and test how well they generalize to new data.",
        "But the basic loop is the same. Predict, measure the error, compute gradients, update, repeat. Learning means finding useful weights, not memorizing a list of instructions."
    ]
}
SCENE_ORDER = list(NARRATION)
