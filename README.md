# Robust FLAC Voice Recorder

Because the built-in Windows11 sound recorder records only 3 hours (maximum) and with .m4a extention (a lot of data loss) I present:
A fault-tolerant voice recorder built with **Python** that continuously records audio into **FLAC** segments — automatically organized by date.

Perfect for long-term recordings (lectures, interviews, surveillance, or experiments) where **data safety** and **power-cut recovery** matter.

You can configure the sample rate, chunk size, the output folder and other stuff in the #configuration section in the top of the code
---

## ⚙️ Features

- 🔊 Records directly in **FLAC** (lossless compression)
- 🕐 Splits recordings into **10-minute segments**
- 📂 Organizes recordings into **daily folders**
- 💾 Each segment is safely flushed — **power cuts won’t corrupt past files**
- 🧹 Minimal resource use, long-session stable
- ✋ Graceful stop with `Ctrl + C`

---

## 🧩 Requirements

- Python 3.8+
- Install dependencies:
  ```bash
  pip install sounddevice soundfile
