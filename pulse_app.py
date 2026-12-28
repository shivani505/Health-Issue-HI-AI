import tkinter as tk
from tkinter import messagebox
import cv2
import numpy as np
import time
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from gtts import gTTS
from playsound import playsound
import os
from datetime import datetime


def speak_instruction(text, lang='ta'):
    tts = gTTS(text=text, lang=lang)
    tts.save("voice.mp3")
    playsound("voice.mp3")
    os.remove("voice.mp3")


def monitor_pulse():
    speak_instruction("தயவு செய்து உங்கள் விரலை கேமராவில் வைக்கவும்")

    cap = cv2.VideoCapture(0)
    brightness_values = []
    timestamps = []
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

        cv2.imshow("Pulse Camera View", gray)
        if cv2.waitKey(1) & 0xFF == ord('q') or len(brightness_values) > 300:
            break

    cap.release()
    cv2.destroyAllWindows()

    
    peaks, _ = find_peaks(brightness_values, distance=5)
    duration = timestamps[-1] - timestamps[0]
    num_beats = len(peaks)
    bpm = (num_beats / duration) * 60

    
    if bpm < 50:
        alert_msg = "குறைந்த இதயத் துடிப்பு - கவனிக்க வேண்டும்"
    elif bpm > 110:
        alert_msg = "மிகுந்த இதயத் துடிப்பு - மருத்துவரை அணுகவும்"
    else:
        alert_msg = "இது சாதாரண இதயத் துடிப்பு"

    speak_instruction(alert_msg)

    
    save_pulse_report(bpm, alert_msg)

    
    plt.plot(timestamps, brightness_values, label="Pulse")
    plt.plot([timestamps[p] for p in peaks], [brightness_values[p] for p in peaks], "x", label="Beats")
    plt.title(f"Pulse Signal - Heart Rate: {bpm:.2f} BPM")
    plt.legend()
    plt.show()

    messagebox.showinfo("Heart Rate Result", f"Heart Rate: {bpm:.2f} BPM\nStatus: {alert_msg}")


def save_pulse_report(bpm, status):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report = (
        f"Pulse Report\n"
        f"-------------\n"
        f"Time: {now}\n"
        f"Heart Rate: {bpm:.2f} BPM\n"
        f"Status: {status}\n"
        f"Location: Paravai, Madurai\n"
    )

    with open("pulse_report.txt", "a", encoding="utf-8") as file:
        file.write(report + "\n")


root = tk.Tk()
root.title("Smart Pulse Monitor (Paravai Edition)")
root.geometry("400x250")

label = tk.Label(root, text="முன்னேற்றப்பட்ட இதயத் துடிப்பு கண்காணிப்பு", font=("Arial", 12, "bold"))
label.pack(pady=20)

start_button = tk.Button(root, text="🎬 Start Monitoring", font=("Arial", 11), command=monitor_pulse)
start_button.pack(pady=10)

exit_button = tk.Button(root, text="❌ Exit", font=("Arial", 11), command=root.quit)
exit_button.pack(pady=10)

root.mainloop()
