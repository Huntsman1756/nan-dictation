import ctypes
import io
import os
import threading
import tkinter as tk
import wave
import winsound
from ctypes import wintypes
from tkinter import ttk

import pystray
import requests
import sounddevice as sd
import win32clipboard as clip
from PIL import Image, ImageDraw


def settings():
    key = os.getenv("DICTATION_HOTKEY", "F8").upper()
    if key not in {f"F{i}" for i in range(1, 12)}:
        key = "F8"
    return key, os.getenv("DICTATION_LANGUAGE", "es").lower()


def transcribe(audio, language):
    key = os.getenv("NAN_BUILDERS_API_KEY") or os.getenv("NAN_API_KEY")
    if not key:
        raise ValueError("Missing NAN_BUILDERS_API_KEY")
    r = requests.post(
        "https://api.nan.builders/v1/audio/transcriptions",
        headers={"Authorization": "Bearer " + key},
        data={"model": "whisper", "language": language},
        files={"file": ("audio.wav", audio, "audio/wav")},
        timeout=(10, 190),
        allow_redirects=False,
    )
    if r.status_code != 200:
        raise ValueError(
            f"NaN returned HTTP {r.status_code}. Check credentials and connection."
        )
    return r.json()["text"].strip()


def wav(pcm):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as f:
        f.setparams((1, 2, 16000, 0, "NONE", ""))
        f.writeframes(pcm)
    return buf.getvalue()


def worker(audio):
    try:
        result = transcribe(audio, language)
        app.after(0, done, result)
    except Exception as e:
        app.after(
            0,
            failed,
            str(e)
            if isinstance(e, ValueError)
            else "Request failed. Check your connection.",
        )


def failed(msg):
    global busy
    busy = False
    status.set(msg)
    button.config(state="normal", text="Record")
    if audio:
        retry.config(state="normal")
    winsound.MessageBeep(16)


def copy():
    value = box.get("1.0", "end-1c").strip()
    if not value:
        return
    try:
        clip.OpenClipboard(app.winfo_id())
        try:
            clip.EmptyClipboard()
            clip.SetClipboardText(value, 13)
        finally:
            clip.CloseClipboard()
        status.set("Copied · Ready to paste")
        winsound.Beep(980, 130)
    except Exception:
        status.set("Clipboard busy. Press Copy.")


def done(value):
    global busy, audio
    busy = False
    audio = None
    button.config(state="normal", text="Record")
    box.delete("1.0", "end")
    box.insert("1.0", value)
    if value:
        copy()
    else:
        failed("No speech detected.")


def send():
    global busy
    busy = True
    status.set("Transcribing with NaN…")
    button.config(state="disabled", text="Wait…")
    retry.config(state="disabled")
    threading.Thread(target=worker, args=(audio,), daemon=True).start()


def capture(data, frames, timing, flags):
    chunks.append(bytes(data))


def toggle(cancel=False):
    global stream, timer, audio
    if busy:
        return
    if stream is None:
        if cancel:
            return
        chunks.clear()
        audio = None
        retry.config(state="disabled")
        try:
            winsound.Beep(620, 100)
            stream = sd.RawInputStream(
                samplerate=16000, channels=1, dtype="int16", callback=capture
            )
            stream.start()
        except Exception as e:
            stream = None
            failed(str(e))
            return
        status.set("● Recording · Press again to transcribe")
        button.config(text="Stop and copy")
        discard.config(state="normal")
        timer = app.after(600000, toggle)
    else:
        app.after_cancel(timer)
        stream.close()
        stream = None
        discard.config(state="disabled")
        winsound.Beep(420, 90)
        if cancel:
            status.set("Discarded")
            button.config(text="Record")
        else:
            audio = wav(b"".join(chunks))
            send()
        chunks.clear()


def hotkey():
    user = ctypes.windll.user32
    if not user.RegisterHotKey(None, 1, 0x4000, 0x70 + int(key[1:]) - 1):
        app.after(0, shortcut.set, "Shortcut unavailable · Use the button")
        return
    msg = wintypes.MSG()
    while user.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
        if msg.message == 0x312:
            app.after(0, toggle)


if __name__ == "__main__":
    key, language = settings()
    stream = audio = None
    busy = False
    chunks = []
    app = tk.Tk()
    app.title("NaN Dictation")
    app.geometry("510x345")
    status = tk.StringVar(value="Ready · Windows default microphone")
    shortcut = tk.StringVar(value=f"{key} · Start / stop ({language})")
    ttk.Label(app, textvariable=shortcut, font=("Segoe UI", 15, "bold")).pack(pady=10)
    ttk.Label(app, textvariable=status, wraplength=480).pack()
    row = ttk.Frame(app)
    row.pack(pady=10)
    button, discard, retry, duplicate = [
        ttk.Button(row, text=t, command=c)
        for t, c in [
            ("Record", toggle),
            ("Discard", lambda: toggle(True)),
            ("Retry", send),
            ("Copy", copy),
        ]
    ]
    for b in (button, discard, retry, duplicate):
        b.pack(side="left", padx=3)
    for b in (discard, retry):
        b.config(state="disabled")
    ttk.Label(app, text="Audio goes to NaN on stop or after 10 minutes.").pack(
        side="bottom", pady=8
    )
    box = tk.Text(app, font=("Segoe UI", 11), wrap="word", padx=10, pady=8, undo=True)
    box.pack(fill="both", expand=True, padx=15)
    app.after(100, lambda: threading.Thread(target=hotkey, daemon=True).start())
    image = Image.new("RGBA", (64, 64))
    draw = ImageDraw.Draw(image)
    draw.ellipse((0, 0, 63, 63), fill="#115e59")
    for x, h in zip(range(16, 49, 8), (6, 13, 20, 11, 6)):
        draw.line((x, 32 - h, x, 32 + h), fill="white", width=4)

    def show():
        app.deiconify()
        app.lift()

    def close():
        if stream is not None:
            stream.close()
        tray.stop()
        app.destroy()

    tray = pystray.Icon(
        "NaN Dictation",
        image,
        "NaN Dictation",
        pystray.Menu(
            pystray.MenuItem("Show", lambda: app.after(0, show), default=True),
            pystray.MenuItem("Exit", lambda: app.after(0, close)),
        ),
    )
    app.protocol("WM_DELETE_WINDOW", close)
    threading.Thread(target=tray.run, daemon=True).start()
    app.mainloop()
