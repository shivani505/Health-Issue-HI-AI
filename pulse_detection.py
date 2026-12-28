import cv2
import numpy as np
import time
import matplotlib.pyplot as plt


cap = cv2.VideoCapture(0)  

brightness_values = []
timestamps = []

from gtts import gTTS
from playsound import playsound
import os


tamil_text = "தயவு செய்து உங்கள் விரலை கேமராவில் வைக்கவும்"


tts = gTTS(text=tamil_text, lang='ta')


tts.save("instruction.mp3")


playsound("instruction.mp3")


print("Place your finger gently on the camera lens with flashlight ON.")

start_time = time.time()

while True:
    ret, frame = cap.read()
    if not ret:
        break

    
    height, width, _ = frame.shape
    crop = frame[int(height/2)-50:int(height/2)+50, int(width/2)-50:int(width/2)+50]

    
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    brightness = np.mean(gray)
    brightness_values.append(brightness)
    timestamps.append(time.time() - start_time)

    
    cv2.imshow("Finger Crop", gray)

    if cv2.waitKey(1) & 0xFF == ord('q') or len(brightness_values) > 300:  # ~30 sec
        break

cap.release()
cv2.destroyAllWindows()


plt.plot(timestamps, brightness_values)
plt.xlabel("Time (s)")
plt.ylabel("Brightness (finger pulse)")
plt.title("Raw Pulse Signal from Camera")

from scipy.signal import find_peaks

# Detect peaks in the brightness signal
peaks, _ = find_peaks(brightness_values, distance=5)  # distance can be adjusted based on sampling rate

# Get total time recorded
duration = timestamps[-1] - timestamps[0]  # in seconds

# Calculate BPM (beats per minute)
num_beats = len(peaks)
bpm = (num_beats / duration) * 60  # Convert to per minute

# Display BPM on graph
plt.plot(timestamps, brightness_values, label='Pulse')
plt.plot([timestamps[p] for p in peaks], [brightness_values[p] for p in peaks], "x", label='Detected Beats')
plt.title(f"Pulse Signal - Estimated Heart Rate: {bpm:.2f} BPM")
plt.legend()

plt.show()