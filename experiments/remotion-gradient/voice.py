import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
lines=[
"This line is supposed to predict the dots. Right now, it is a terrible fit.",
"Measure the distance from each prediction to the actual value. Then square those errors.",
"Average the squared errors. Try different slopes and plot their losses. A valley appears.",
"The slope of the loss curve tells us which direction increases loss. Move the opposite way.",
"Repeat this update. The line fits the data better while the loss drops toward the minimum.",
"Gradient descent does not guess the perfect answer. It improves the model one calculated step at a time."]
out=[]
for line in lines:
    samples,rate=k.create(line,voice="am_michael",speed=1.1,lang="en-us")
    assert len(samples)<rate*8, "Narration exceeds beat"
    out.append(np.pad(samples,(int(rate*.15),max(0,rate*8-len(samples)-int(rate*.15))))[:rate*8])
sf.write("voice.wav",np.concatenate(out),rate)
