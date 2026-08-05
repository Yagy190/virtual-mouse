# 🖱️ Virtual Mouse using Hand Gestures

Control your computer's mouse using only your hand gestures through a webcam. This project uses MediaPipe for real-time hand tracking, OpenCV for video processing, and PyAutoGUI for controlling the system mouse. :contentReference[oaicite:0]{index=0}

---

## 📌 Features

- 🖐️ Cursor movement using index finger
- 👆 Left click using thumb + index finger pinch
- ✌️ Right click using thumb + middle finger pinch
- 📜 Scroll using index and middle finger
- 🎥 Real-time hand tracking
- ⚡ Smooth mouse movement
- 🛡️ Mouse failsafe support

---

## 🛠️ Technologies Used

- Python
- OpenCV
- MediaPipe
- NumPy
- PyAutoGUI

---

## 📦 Installation

```bash
pip install opencv-python mediapipe numpy pyautogui
```

---

## ▶️ Run

```bash
python virtual_mouse.py
```

---

## 🎮 Gesture Controls

| Gesture | Action |
|----------|--------|
| Index finger up | Move cursor |
| Thumb + Index pinch | Left click |
| Thumb + Middle pinch | Right click |
| Index + Middle fingers | Scroll |
| Press Q | Exit |

---

## 📁 Project Structure

```
virtual_mouse.py
README.md
```

---

## 🚀 Future Improvements

- Double-click gesture
- Drag and drop support
- Volume control
- Brightness control
- Multi-hand support

---

## 📷 Output

Real-time webcam window displaying detected hand landmarks while controlling the mouse.

---

## 👨‍💻 Author

Made with ❤️ using Python and Computer Vision.
