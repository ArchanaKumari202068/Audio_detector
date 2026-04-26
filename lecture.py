import pyaudio
import wave
import numpy as np
import tkinter as tk
from tkinter import messagebox
from threading import Thread
import time
import datetime
from matplotlib import pyplot as plt
from matplotlib.animation import FuncAnimation

# Constants
CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
SILENCE_THRESHOLD = 500
MAX_SILENCE_SECONDS = 4 * 60  # 4 minutes
OUTPUT_FILENAME = "lecture.wav"

# Font settings
FONT_HEADER = ("Arial", 14)
FONT_NORMAL = ("Arial", 12)

class RecorderApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Lecture Recorder")
        self.master.geometry("400x300")

        # UI Elements with increased font
        self.label = tk.Label(master, text="Press 'Start Recording' to begin", font=FONT_HEADER)
        self.label.pack(pady=10)

        self.start_btn = tk.Button(master, text="Start Recording", command=self.start_recording, font=FONT_NORMAL)
        self.start_btn.pack(pady=5)

        self.stop_btn = tk.Button(master, text="Stop Manually", command=self.stop_recording, state=tk.DISABLED, font=FONT_NORMAL)
        self.stop_btn.pack(pady=5)

        self.time_label = tk.Label(master, text="Start Time: N/A\nDuration: 0s", font=FONT_NORMAL)
        self.time_label.pack(pady=10)

        # Variables
        self.frames = []
        self.recording = False
        self.audio_interface = pyaudio.PyAudio()
        self.start_time = None
        self.graph_data = []

        # Plot setup
        self.fig, self.ax = plt.subplots()
        self.line, = self.ax.plot([], [], lw=2)
        self.ax.set_ylim(-32768, 32767)
        self.ax.set_xlim(0, CHUNK)
        self.ax.set_title("Live Audio Waveform")

    def start_recording(self):
        self.recording = True
        self.frames = []
        self.graph_data = []
        self.start_time = time.time()
        self.label.config(text="Recording...")
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)

        self.stream = self.audio_interface.open(format=FORMAT,
                                                channels=CHANNELS,
                                                rate=RATE,
                                                input=True,
                                                frames_per_buffer=CHUNK)

        self.record_thread = Thread(target=self.record)
        self.record_thread.start()

        self.anim = FuncAnimation(self.fig, self.update_plot, interval=100)
        plt.show()

    def record(self):
        silent_chunks = 0
        max_silent_chunks = MAX_SILENCE_SECONDS * (RATE // CHUNK)

        while self.recording:
            data = self.stream.read(CHUNK, exception_on_overflow=False)
            self.frames.append(data)

            elapsed = int(time.time() - self.start_time)
            self.time_label.config(
                text=f"Start Time: {datetime.datetime.fromtimestamp(self.start_time).strftime('%H:%M:%S')}\nDuration: {elapsed}s"
            )

            audio_data = np.frombuffer(data, dtype=np.int16)
            amplitude = np.abs(audio_data).mean()
            self.graph_data = audio_data

            if amplitude < SILENCE_THRESHOLD:
                silent_chunks += 1
            else:
                silent_chunks = 0

            if silent_chunks >= max_silent_chunks:
                self.stop_recording()
                messagebox.showinfo("Auto Stop", "Recording stopped due to 4 minutes of silence.")
                break

    def stop_recording(self):
        if not self.recording:
            return

        self.recording = False
        self.stream.stop_stream()
        self.stream.close()

        wf = wave.open(OUTPUT_FILENAME, 'wb')
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(self.audio_interface.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b''.join(self.frames))
        wf.close()

        self.label.config(text="Recording saved as lecture.wav")
        self.stop_btn.config(state=tk.DISABLED)
        self.start_btn.config(state=tk.NORMAL)

    def update_plot(self, frame):
        if not self.recording or not len(self.graph_data):
            return
        self.line.set_ydata(self.graph_data)
        self.line.set_xdata(np.arange(len(self.graph_data)))
        self.ax.set_xlim(0, len(self.graph_data))
        self.ax.figure.canvas.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = RecorderApp(root)
    root.mainloop()
