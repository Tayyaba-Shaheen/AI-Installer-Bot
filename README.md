# AI-Installer-Bot
🤖 AI-powered software installer with voice commands, intelligent installer detection, and a modern GUI. Automates silent and custom installations for Windows.


---

## 🌟 Features

### ✅ True Agentic AI Capabilities
- 🧠 **Reasoning Engine**: Detects installer types (Inno, NSIS, MSI, Adobe, etc.)
- 📋 **Intelligent Planning**: Decides best installation mode (silent, normal, manual)
- ⚡ **Adaptive Execution**: Handles errors & retries gracefully
- 🎙️ **Voice Command Control**: Install software using voice commands

### ✅ Advanced Installation Management
- 🎯 Smart Detection: Auto-identifies installer type
- 🔄 Silent Install Support: Executes installers without prompts
- 📂 Software Database: JSON-based for quick lookup
- 🛠️ Multi-Installer Support: `.exe`, `.msi`, `.bat`, `.cmd`

### ✅ Intelligent UI
- 🎨 Modern Chat-Like GUI (Tkinter-based)
- 🗣️ AI Voice Assistant: Speaks actions & confirmations
- 📈 Real-time Logs & Progress Bar
- 🔍 Browse & Select Installers manually

---

## 🖥️ System Requirements
- **OS**: Windows 10/11
- **Python**: 3.9 or higher
- **Microphone** (optional, for voice commands)
- **Admin rights** (for installations)

---

## 📦 Installation Options

### **Option 1: Install via Setup**
1. Navigate to:
   ```
   \assets\Output\AI_Installer_Setup.exe
   ```
2. Run the installer (**Next → Next → Finish**).
3. (Optional) Choose installation directory.
4. After install, a **bot icon** appears on your screen (drag to position).
5. Click the bot → Main interface opens with 3 options:
   - Text Commands
   - Voice Commands
   - Browse Installer

---

### **Option 2: Run from Source**
```bash
git clone https://github.com/Tayyaba-Shaheen/AI-Installer-Bot.git
cd AI-Installer-Bot
pip install -r requirements.txt
python main.py
```

---

## 📂 Folder Setup for Installers
- Create a folder:
  ```
  E:\softwares
  ```
- Place all your `.exe` / `.msi` installers inside it.

---

## 🔑 How to Use
- **Voice Command**:  
  Say: `install chrome`  
- **Text Command**:  
  Type: `install vlc` and press **Enter**  
- **Browse Installer**:  
  Click **📁 Browse Install**, select the file.

---

## 🛠️ Tech Stack
- **Python 3**
- **Tkinter** (GUI)
- **Pillow** (GIF animations)
- **speech_recognition** + **pyttsx3** (Voice)
- **psutil**, **subprocess**, **threading** (System & Async tasks)

---

## 🚀 Future Enhancements
- Auto-detection of newly added installers
- Multi-language voice commands
- Cloud sync for installer database
- Installer verification with checksums

---

## 📷 Screenshots (Coming Soon)
_Add a GIF demo of the animated bot and UI here_

---

## ⚠️ Note
- The software uses **Inno Setup installer** for packaging.
- Default installer path: `E:\softwares`

---

## 📄 License
MIT License

---

### ⭐ Give this project a star on [GitHub](https://github.com/Tayyaba-Shaheen/AI-Installer-Bot)!

