import pyaudio #play and record audio
import wave # save the recording as wave file 
import numpy as np # calculate volume and ampitude from audio data
import tkinter as tk # GUI
from threading import Thread # run recording in background 
import time #live duration

# Audio constants
CHUNK = 1024  # samples per frame
FORMAT = pyaudio.paInt16 #16 bit audio format
CHANNELS = 1 #
RATE = 44100
SILENCE_THRESHOLD = 500 #below this is considered silence
SILENCE_DURATION = 3    

class VoiceRecorderApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Voice Activated Recorder")
        self.master.geometry("420x240")
        self.master.configure(bg="#2e2e2e")

        # GUI elements
        self.status_label = tk.Label(master, text="Press 'Start' to begin recording", font=("Arial", 14), fg="white", bg="#2e2e2e")
        self.status_label.pack(pady=10)

        self.duration_label = tk.Label(master, text="Duration: 0s", font=("Arial", 12), fg="white", bg="#2e2e2e")
        self.duration_label.pack(pady=5)

        self.start_btn = tk.Button(master, text="Start Recording", command=self.start_recording, font=("Arial", 12))
        self.start_btn.pack(pady=5)

        self.stop_btn = tk.Button(master, text="Stop Recording", command=self.stop_recording, state=tk.DISABLED, font=("Arial", 12))
        self.stop_btn.pack(pady=5)

        # Recording indicator
        self.canvas = tk.Canvas(master, width=40, height=40, bg="#2e2e2e", highlightthickness=0)
        self.canvas.pack(pady=10)
        self.indicator = self.canvas.create_oval(10, 10, 30, 30, fill="white")

        # Recorder state
        self.recording = False
        self.frames = []
        self.audio = pyaudio.PyAudio()
        self.start_time = None
        self.last_sound_time = None
        self.active = False  # True if currently recording

    def set_indicator(self, state):
        if state == "recording":
            self.canvas.itemconfig(self.indicator, fill="red")
        elif state == "paused":
            self.canvas.itemconfig(self.indicator, fill="gray")
        else:  # idle
            self.canvas.itemconfig(self.indicator, fill="white")

    def start_recording(self):
        self.recording = True
        self.active = True
        self.frames = []
        self.start_time = time.time()
        self.last_sound_time = time.time()

        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_label.config(text="Recording...")
        self.set_indicator("recording")
        self.update_duration()

        # Start recording thread
        self.thread = Thread(target=self.record)
        self.thread.start()

    def stop_recording(self):
        self.recording = False
        self.thread.join()

        wf = wave.open("output.wav", 'wb')
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(self.audio.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b''.join(self.frames))
        wf.close()

        self.status_label.config(text="Recording saved as output.wav")
        self.set_indicator("idle")
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)

    def record(self):
        stream = self.audio.open(format=FORMAT,
                                 channels=CHANNELS,
                                 rate=RATE,
                                 input=True,
                                 frames_per_buffer=CHUNK)

        while self.recording:
            data = stream.read(CHUNK, exception_on_overflow=False)
            audio_data = np.frombuffer(data, dtype=np.int16)
            amplitude = np.abs(audio_data).mean()

            current_time = time.time()
            silent = amplitude < SILENCE_THRESHOLD

            if not silent:
                self.last_sound_time = current_time
                if not self.active:
                    self.active = True
                    self.status_label.config(text="Recording...")
                    self.set_indicator("recording")
                self.frames.append(data)
            else:
                if self.active and (current_time - self.last_sound_time > SILENCE_DURATION):
                    self.active = False
                    self.status_label.config(text="Paused (No voice detected)")
                    self.set_indicator("paused")

                if self.active:
                    self.frames.append(data)

            time.sleep(0.01)

        stream.stop_stream()
        stream.close()

    def update_duration(self):
        if self.recording:
            elapsed = int(time.time() - self.start_time)
            self.duration_label.config(text=f"Duration: {elapsed}s")
            self.master.after(1000, self.update_duration)

if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceRecorderApp(root)
    root.mainloop()
