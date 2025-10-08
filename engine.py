#!/usr/bin/env python3

import sounddevice as sd
import soundfile as sf
import queue
import os
import sys
import time
import threading
from datetime import datetime

# ---------------- Configuration ----------------
SAMPLE_RATE = 16000        # Hz (16 kHz = excellent for voice, smaller size)
CHANNELS = 1               # 1=mono (recommended), 2=stereo
SEGMENT_SECONDS = 600      # 600 s = 10 minutes per file
OUTPUT_ROOT = "recordings" # main folder for all days
DEVICE = None              # None = default input; change if you have multiple mics
FRAME_BLOCKSIZE = 1024     # internal buffer; leave as is
# ------------------------------------------------

# internal queue for audio blocks
audio_q = queue.Queue(maxsize=1000)
stop_event = threading.Event()


def make_daily_folder():
    day_str = datetime.now().strftime("%Y-%m-%d")
    day_path = os.path.join(OUTPUT_ROOT, day_str)
    os.makedirs(day_path, exist_ok=True)
    return day_path


def next_filename():
    ts = datetime.now()
    folder = make_daily_folder()
    fname = ts.strftime("rec_%Y-%m-%d_%H-%M-%S.flac")
    return os.path.join(folder, fname)


def audio_callback(indata, frames, timeinfo, status):
    """send captured frames to queue."""
    if status:
        print("Audio status:", status, file=sys.stderr)
    try:
        audio_q.put_nowait(indata.copy())
    except queue.Full:
        print("Warning: queue full — dropping audio frames", file=sys.stderr)


def flush_file(fileobj):
    
    try:
        fileobj.flush()
        os.fsync(fileobj.fileno())
    except Exception as e:
        print("Warning: fsync failed:", e, file=sys.stderr)


def record_loop():
    stream = None
    segment_idx = 0

    try:
        # Start input stream
        stream = sd.InputStream(
            samplerate=SAMPLE_RATE,
            blocksize=FRAME_BLOCKSIZE,
            dtype="float32",
            channels=CHANNELS,
            callback=audio_callback,
            device=DEVICE,
        )
        stream.start()
        print("🎙️  Recording started. Press Ctrl+C to stop.")

        while not stop_event.is_set():
            start_time = time.time()
            fpath = next_filename()
            segment_idx += 1
            print(f"➡️  Segment #{segment_idx} -> {fpath}")

            with sf.SoundFile(
                fpath, mode="w", samplerate=SAMPLE_RATE,
                channels=CHANNELS, format="FLAC", subtype="PCM_16"
            ) as flac_file:

                frames_written = 0
                while (time.time() - start_time) < SEGMENT_SECONDS and not stop_event.is_set():
                    try:
                        block = audio_q.get(timeout=1.0)
                    except queue.Empty:
                        continue
                    flac_file.write(block)
                    frames_written += len(block)

                flac_file.flush()
                flush_file(flac_file._file)
                print(f"✅  Closed segment #{segment_idx}, frames: {frames_written}")

        print("Stop signal received. Closing stream...")

    except KeyboardInterrupt:
        print("\n🟥 Interrupted by user — stopping gracefully.")
    except Exception as e:
        print("Recording error:", e, file=sys.stderr)
    finally:
        stop_event.set()
        if stream:
            try:
                stream.stop()
                stream.close()
            except Exception:
                pass
        while not audio_q.empty():
            try:
                audio_q.get_nowait()
            except Exception:
                break
        print("🟢 Recording stopped cleanly.")


if __name__ == "__main__":
    record_loop()
