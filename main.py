import tkinter as tk
from tkinter import filedialog, ttk, messagebox, simpledialog
from PIL import Image, ImageTk, ImageSequence
import subprocess
import os
import threading
import ctypes
import sys
import time
import logging
import json

# Optional voice/TTS libraries
try:
    import speech_recognition as sr
except Exception:
    sr = None
try:
    import pyttsx3
except Exception:
    pyttsx3 = None

# ---------- Configure logging ----------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'installer.log')),
        logging.StreamHandler()
    ]
)

# ---------- Path setup ----------
if getattr(sys, 'frozen', False):
    BASE_PATH = os.path.dirname(sys.executable)
    SOFTWARE_FOLDER = os.path.join(BASE_PATH, "E:\softwares")
else:
    BASE_PATH = os.path.dirname(os.path.abspath(__file__))
    SOFTWARE_FOLDER = os.path.join(BASE_PATH, "E:\softwares")

ASSETS_FOLDER = os.path.join(BASE_PATH, "assets")
os.makedirs(SOFTWARE_FOLDER, exist_ok=True)
os.makedirs(ASSETS_FOLDER, exist_ok=True)


class DirectorySelectionDialog:
    def __init__(self, parent, software_name):
        self.parent = parent
        self.software_name = software_name
        self.selected_directory = None
        self.use_custom_directory = False
        
    def show_dialog(self):
        """Show directory selection dialog"""
        dialog = tk.Toplevel(self.parent)
        dialog.title(f"Installation Directory - {self.software_name}")
        dialog.geometry("500x250")
        dialog.configure(bg="#131b2e")
        dialog.resizable(False, False)
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (250 // 2)
        dialog.geometry(f"500x250+{x}+{y}")
        
        # Title
        title_label = tk.Label(dialog, text=f"Choose Installation Directory", 
                              font=("Segoe UI", 14, "bold"),
                              bg="#131b2e", fg="#8a2be2")
        title_label.pack(pady=(20, 10))
        
        subtitle_label = tk.Label(dialog, text=f"for {self.software_name}", 
                                 font=("Segoe UI", 11),
                                 bg="#131b2e", fg="#ffffff")
        subtitle_label.pack(pady=(0, 20))
        
        # Option frame
        option_frame = tk.Frame(dialog, bg="#131b2e")
        option_frame.pack(pady=10, padx=20, fill=tk.X)
        
        self.directory_var = tk.StringVar(value="default")
        
        # Default installation option
        default_radio = tk.Radiobutton(option_frame, 
                                     text="🏠 Use default installation directory (Recommended)",
                                     variable=self.directory_var, value="default",
                                     font=("Segoe UI", 10),
                                     bg="#131b2e", fg="#ffffff",
                                     selectcolor="#131b2e",
                                     activebackground="#131b2e",
                                     activeforeground="#8a2be2")
        default_radio.pack(anchor=tk.W, pady=5)
        
        # Custom directory option
        custom_radio = tk.Radiobutton(option_frame,
                                    text="📁 Choose custom installation directory",
                                    variable=self.directory_var, value="custom",
                                    font=("Segoe UI", 10),
                                    bg="#131b2e", fg="#ffffff",
                                    selectcolor="#131b2e",
                                    activebackground="#131b2e",
                                    activeforeground="#8a2be2")
        custom_radio.pack(anchor=tk.W, pady=5)
        
        # Directory path display
        self.path_frame = tk.Frame(option_frame, bg="#131b2e")
        self.path_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.path_label = tk.Label(self.path_frame, text="Selected directory will appear here",
                                  font=("Consolas", 9), bg="#0b0f1a", fg="#888888",
                                  relief=tk.SUNKEN, bd=1, padx=10, pady=5)
        self.path_label.pack(fill=tk.X)
        
        browse_btn = tk.Button(self.path_frame, text="Browse...",
                              font=("Segoe UI", 9),
                              bg="#6a5acd", fg="white", bd=0,
                              command=self.browse_directory,
                              cursor="hand2")
        browse_btn.pack(pady=(5, 0))
        
        # Buttons
        button_frame = tk.Frame(dialog, bg="#131b2e")
        button_frame.pack(pady=(20, 10))
        
        ok_btn = tk.Button(button_frame, text="✅ Continue Installation",
                          font=("Segoe UI", 10, "bold"),
                          bg="#00aa00", fg="white", bd=0,
                          padx=20, pady=8,
                          command=lambda: self.on_ok(dialog),
                          cursor="hand2")
        ok_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = tk.Button(button_frame, text="❌ Cancel",
                              font=("Segoe UI", 10, "bold"),
                              bg="#ff5555", fg="white", bd=0,
                              padx=20, pady=8,
                              command=lambda: self.on_cancel(dialog),
                              cursor="hand2")
        cancel_btn.pack(side=tk.LEFT, padx=5)
        
        # Bind radio button changes
        self.directory_var.trace('w', self.on_option_change)
        
        # Wait for dialog to close
        dialog.wait_window()
        return self.selected_directory, self.use_custom_directory
    
    def browse_directory(self):
        """Browse for custom directory"""
        directory = filedialog.askdirectory(
            title=f"Select Installation Directory for {self.software_name}",
            initialdir="C:\\Program Files"
        )
        if directory:
            self.selected_directory = directory
            self.path_label.config(text=directory, fg="#ffffff")
            self.directory_var.set("custom")
    
    def on_option_change(self, *args):
        """Handle option change"""
        if self.directory_var.get() == "default":
            self.path_label.config(text="Default installation directory will be used", fg="#888888")
        
    def on_ok(self, dialog):
        """Handle OK button"""
        if self.directory_var.get() == "custom":
            if not self.selected_directory:
                messagebox.showwarning("No Directory Selected", 
                                     "Please select a directory or choose default installation.")
                return
            self.use_custom_directory = True
        else:
            self.use_custom_directory = False
            self.selected_directory = None
        dialog.destroy()
    
    def on_cancel(self, dialog):
        """Handle Cancel button"""
        self.selected_directory = None
        self.use_custom_directory = False
        dialog.destroy()


class InstallerBotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ AI Software Installer with Voice")
        self.root.geometry("720x580")
        self.root.configure(bg="#0b0f1a")
        self.root.resizable(True, True)

        self.running_installations = {}
        self.installation_lock = threading.Lock()

        # Initialize voice components
        self.init_voice_components()
        
        # Load software database
        self.software_db = self.load_software_database()

        # Create UI
        self.create_ui()

        # Welcome message
        self.append_bot_message("Hello! I can install software using voice or text commands.")
        self.append_bot_message("Try saying: 'install chrome' or 'install vlc'")
        self.speak("Hello! I'm ready to install software for you.")

    def init_voice_components(self):
        """Initialize voice recognition and text-to-speech"""
        try:
            # Initialize TTS
            if pyttsx3:
                self.tts = pyttsx3.init()
                try:
                    self.tts.setProperty('rate', 150)
                    self.tts.setProperty('volume', 0.85)
                except Exception:
                    pass
            else:
                self.tts = None

            # Initialize Speech Recognition
            if sr:
                try:
                    self.recognizer = sr.Recognizer()
                    self.microphone = sr.Microphone()
                    with self.microphone as source:
                        self.recognizer.adjust_for_ambient_noise(source, duration=1)
                    self.voice_available = True
                except Exception as e:
                    logging.warning(f"Voice recognition not available: {e}")
                    self.voice_available = False
            else:
                self.recognizer = None
                self.microphone = None
                self.voice_available = False
        except Exception as e:
            logging.error(f"Voice initialization failed: {e}")
            self.voice_available = False
            self.tts = None

    def load_software_database(self):
        """Load software database with aliases for voice commands"""
        db_path = os.path.join(SOFTWARE_FOLDER, "software_db.json")
        default_db = {
            "chrome": {"name": "Google Chrome", "aliases": ["chrome", "google chrome", "googlechrome", "google-chrome"]},
            "firefox": {"name": "Mozilla Firefox", "aliases": ["firefox", "mozilla", "mozilla firefox"]},
            "opera": {"name": "Opera Browser", "aliases": ["opera"]},
            "vlc": {"name": "VLC Media Player", "aliases": ["vlc", "videolan"]},
            "7zip": {"name": "7-Zip", "aliases": ["7zip", "7-zip", "7 z", "7z"]},
            "notepad++": {"name": "Notepad++", "aliases": ["notepad++", "notepad plus plus", "npp"]},
            "winrar": {"name": "WinRAR", "aliases": ["winrar"]},
            "adobe reader": {"name": "Adobe Reader", "aliases": ["acrobat reader", "adobe acrobat reader", "adobe reader"]},
            "office": {"name": "Microsoft Office", "aliases": ["office", "microsoft office", "ms office"]}
        }
        try:
            if os.path.exists(db_path):
                with open(db_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            else:
                with open(db_path, "w", encoding="utf-8") as f:
                    json.dump(default_db, f, indent=2)
                return default_db
        except Exception as e:
            logging.error(f"Database load failed: {e}")
            return default_db

    def create_ui(self):
        """Create the user interface"""
        # ---------- Main Card ----------
        self.card = tk.Frame(self.root, bg="#131b2e", bd=0, relief="flat",
                             highlightthickness=2, highlightbackground="#6a5acd")
        self.card.place(relx=0.5, rely=0.5, anchor="center", width=680, height=540)

        # ---------- Title ----------
        title_label = tk.Label(self.card, text="🤖 AI Software Installer",
                               font=("Segoe UI", 18, "bold"),
                               bg="#131b2e", fg="#8a2be2")
        title_label.pack(pady=(10, 0))

        # ---------- Chat Area ----------
        self.chat_area = tk.Text(self.card, bg="#0b0f1a", fg="#ffffff",
                                 insertbackground="white",
                                 font=("Consolas", 11), wrap=tk.WORD,
                                 width=75, height=18, bd=0, padx=10, pady=10)
        self.chat_area.pack(pady=(10, 5))
        self.chat_area.config(state=tk.DISABLED)

        # ---------- Progress Bar ----------
        self.progress = ttk.Progressbar(self.card, orient="horizontal",
                                       length=500, mode="determinate")
        self.progress.pack(pady=5)

        # ---------- Command Entry ----------
        entry_frame = tk.Frame(self.card, bg="#131b2e")
        entry_frame.pack(pady=5, fill=tk.X, padx=20)
        
        self.command_entry = tk.Entry(entry_frame, font=("Segoe UI", 11), bg="#0b0f1a", fg="#ffffff",
                                      insertbackground="#8a2be2", bd=1, relief="sunken")
        self.command_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.command_entry.bind("<Return>", self.process_text_command)
        
        send_btn = tk.Button(entry_frame, text="Send", font=("Segoe UI", 10, "bold"),
                            bg="#8a2be2", fg="white", bd=0, padx=12, pady=3,
                            command=self.process_text_command, cursor="hand2")
        send_btn.pack(side=tk.LEFT, padx=(5, 0))

        # ---------- Buttons ----------
        button_frame = tk.Frame(self.card, bg="#131b2e")
        button_frame.pack(pady=10)

        # Voice button
        self.voice_button = tk.Button(button_frame, text="🎤 Voice Command",
                                     font=("Segoe UI", 10, "bold"),
                                     bg="#00d4ff", fg="#0b0f1a",
                                     activebackground="#33ddff",
                                     activeforeground="black",
                                     bd=0, padx=15, pady=5,
                                     command=self.voice_command,
                                     cursor="hand2")
        self.voice_button.pack(side=tk.LEFT, padx=5)
        
        if not self.voice_available:
            self.voice_button.config(state=tk.DISABLED, text="🎤 Voice Unavailable")

        # Install button
        self.install_button = tk.Button(button_frame, text="📁 Browse Install",
                                     font=("Segoe UI", 10, "bold"),
                                     bg="#8a2be2", fg="white",
                                     activebackground="#a76eff",
                                     activeforeground="black",
                                     bd=0, padx=15, pady=5,
                                     command=self.install_from_browse,
                                     cursor="hand2")
        self.install_button.pack(side=tk.LEFT, padx=5)

        # Cancel button
        self.cancel_button = tk.Button(button_frame, text="❌ Cancel",
                                    font=("Segoe UI", 10, "bold"),
                                    bg="#ff5555", fg="white",
                                    activebackground="#ff8888",
                                    activeforeground="black",
                                    bd=0, padx=15, pady=5,
                                    command=self.cancel_installation,
                                    cursor="hand2",
                                    state=tk.DISABLED)
        self.cancel_button.pack(side=tk.LEFT, padx=5)

        # ---------- Bot Icon ----------
        self.icon_label = tk.Label(self.card, bg="#131b2e", highlightthickness=0, bd=0)
        self.icon_label.place(x=495, y=250)
        self.load_animation("assets/bot_icon_1.gif")

    def load_animation(self, gif_path):
        # Open the GIF and convert it to RGBA to handle transparency
        try:
            gif = Image.open(gif_path)
            scale = 1
            # Create a list of frames with proper transparency handling
            self.frames = []
            for frame in ImageSequence.Iterator(gif):
                frame = frame.convert("RGBA")
                
                # Resize the frame
                new_size = (int(frame.width * scale), int(frame.height * scale))
                resized_frame = frame.resize(new_size, Image.LANCZOS)
                
                # Create background with the same size
                background = Image.new("RGBA", new_size, "#0b0f1a")
                background.paste(resized_frame, (0, 0), resized_frame)
                
                self.frames.append(ImageTk.PhotoImage(background))
            
            self.anim_index = 0
            self.animate()
        except Exception as e:
            # If animation fails, create a simple placeholder
            logging.warning(f"Animation load failed: {e}")
            self.frames = []

    def animate(self):
        if self.frames:
            frame = self.frames[self.anim_index]
            self.icon_label.config(image=frame)
            self.anim_index = (self.anim_index + 1) % len(self.frames)
        self.root.after(100, self.animate)

    def append_bot_message(self, message):
        """Add bot message to chat"""
        def inner():
            self.chat_area.config(state=tk.NORMAL)
            self.chat_area.insert(tk.END, f"🤖 Bot: {message}\n")
            self.chat_area.see(tk.END)
            self.chat_area.config(state=tk.DISABLED)
        self.root.after(0, inner)

    def append_user_message(self, message):
        """Add user message to chat"""
        def inner():
            self.chat_area.config(state=tk.NORMAL)
            self.chat_area.insert(tk.END, f"👤 You: {message}\n")
            self.chat_area.see(tk.END)
            self.chat_area.config(state=tk.DISABLED)
        self.root.after(0, inner)

    def speak(self, text):
        """Text-to-speech output"""
        try:
            if not self.tts:
                return
            def _speak():
                try:
                    self.tts.say(text)
                    self.tts.runAndWait()
                except Exception as e:
                    logging.warning(f"TTS failed: {e}")
            threading.Thread(target=_speak, daemon=True).start()
        except Exception as e:
            logging.warning(f"Speak failed: {e}")

    def voice_command(self):
        """Handle voice command input"""
        if not self.voice_available:
            self.append_bot_message("Voice recognition not available. Please use text input.")
            return

        self.voice_button.config(state=tk.DISABLED, text="🎧 Listening...")
        self.append_bot_message("Listening... please speak your command.")
        self.speak("I'm listening. Say install followed by the software name.")

        def listen_worker():
            try:
                with self.microphone as source:
                    audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=6)
                command = self.recognizer.recognize_google(audio).lower()
                self.root.after(0, lambda: self.process_voice_result(command))
            except sr.WaitTimeoutError:
                self.root.after(0, lambda: self.handle_voice_timeout())
            except sr.UnknownValueError:
                self.root.after(0, lambda: self.handle_voice_unknown())
            except Exception as e:
                logging.error(f"Voice recognition error: {e}")
                self.root.after(0, lambda: self.handle_voice_error())
            finally:
                self.root.after(0, lambda: self.voice_button.config(state=tk.NORMAL, text="🎤 Voice Command"))

        threading.Thread(target=listen_worker, daemon=True).start()

    def handle_voice_timeout(self):
        self.append_bot_message("Listening timeout. Please try again or use text input.")
        self.speak("I didn't hear anything. Please try again.")

    def handle_voice_unknown(self):
        self.append_bot_message("Sorry, I couldn't understand that. Please try again.")
        self.speak("Sorry, I couldn't understand. Please try again.")

    def handle_voice_error(self):
        self.append_bot_message("Voice recognition error. Please use text input.")

    def process_voice_result(self, command):
        """Process the recognized voice command"""
        self.append_user_message(command)
        self.process_command(command)

    def process_text_command(self, event=None):
        """Process text command from entry field"""
        text = self.command_entry.get().strip()
        if not text:
            return
        self.command_entry.delete(0, tk.END)
        self.append_user_message(text)
        self.process_command(text.lower())

    def process_command(self, command):
        """Process install command (from voice or text)"""
        # Extract software name from command
        tokens = command.split()
        software_name = None
        
        # Look for install keywords
        install_keywords = ["install", "setup", "get", "download"]
        for i, token in enumerate(tokens):
            if token in install_keywords and i + 1 < len(tokens):
                software_name = " ".join(tokens[i+1:])
                break
        
        # If no explicit install command, check for software names in the command
        if not software_name:
            for key, info in self.software_db.items():
                aliases = [key] + info.get("aliases", [])
                if any(alias in command for alias in aliases):
                    software_name = key
                    break

        # Handle special commands
        if not software_name:
            if "browse" in command or "file" in command:
                self.install_from_browse()
                return
            elif "help" in command:
                self.show_help()
                return
            else:
                self.append_bot_message("Please say 'install [software name]' or click 'Browse Install'.")
                self.append_bot_message("Available software: chrome, firefox, vlc, 7zip, notepad++, office")
                self.speak("Please say install followed by a software name.")
                return

        self.append_bot_message(f"Looking for {software_name} installer...")

        # Find installer file
        installer_path = self.find_installer_by_name(software_name)
        if installer_path:
            # Get the display name for the software
            display_name = software_name
            for key, info in self.software_db.items():
                if key == software_name or software_name in info.get("aliases", []):
                    display_name = info.get("name", software_name)
                    break
            
            self.install_file_with_directory_selection(installer_path, display_name)
        else:
            self.append_bot_message(f"❌ Could not find installer for '{software_name}' in {SOFTWARE_FOLDER}")
            self.append_bot_message("Please place the installer file in the software_db folder or use Browse Install.")
            self.speak("Installer file not found. Please provide the installer file.")

    def show_help(self):
        """Show help information"""
        self.append_bot_message("Available commands:")
        self.append_bot_message("• 'install chrome' - Install Google Chrome")
        self.append_bot_message("• 'install firefox' - Install Mozilla Firefox") 
        self.append_bot_message("• 'install vlc' - Install VLC Media Player")
        self.append_bot_message("• 'install 7zip' - Install 7-Zip")
        self.append_bot_message("• 'install office' - Install Microsoft Office")
        self.append_bot_message("• 'help' - Show available commands")
        self.speak("Available commands shown in chat.")

    def find_installer_by_name(self, name_hint):
        """Find installer file by name hint"""
        if not os.path.isdir(SOFTWARE_FOLDER):
            return None
        
        name_hint = name_hint.lower()
        extensions = (".exe", ".msi", ".bat", ".cmd")
        
        # First, try exact matches with aliases
        for key, info in self.software_db.items():
            if key == name_hint or name_hint in info.get("aliases", []):
                for filename in os.listdir(SOFTWARE_FOLDER):
                    if filename.lower().endswith(extensions):
                        file_lower = filename.lower()
                        if key in file_lower or any(alias in file_lower for alias in info.get("aliases", [])):
                            return os.path.join(SOFTWARE_FOLDER, filename)
        
        # Then try partial matches
        for filename in os.listdir(SOFTWARE_FOLDER):
            if filename.lower().endswith(extensions) and name_hint in filename.lower():
                return os.path.join(SOFTWARE_FOLDER, filename)
        
        return None

    def install_file_with_directory_selection(self, file_path, software_name):
        """Install a file with directory selection"""
        filename = os.path.basename(file_path)
        installer_name = os.path.splitext(filename)[0].title()
        
        self.append_bot_message(f"✅ Found installer: {filename}")
        self.append_bot_message(f"Now please choose where to install {software_name}")
        self.speak(f"Found installer. Where do you want to install {software_name}?")
        
        # Ask user if they want to choose custom directory
        result = messagebox.askyesnocancel(
            "Installation Directory",
            f"Do you want to choose a custom installation directory for {software_name}?\n\n"
            f"• Click 'Yes' to choose custom directory\n"
            f"• Click 'No' to use default directory\n"
            f"• Click 'Cancel' to cancel installation"
        )
        
        custom_directory = None
        
        if result is None:  # Cancel
            self.append_bot_message("❌ Installation cancelled by user.")
            self.speak("Installation cancelled.")
            return
        elif result is True:  # Yes - choose custom directory
            self.append_bot_message("📁 Please select installation directory...")
            self.speak("Please select the installation directory.")
            
            custom_directory = filedialog.askdirectory(
                title=f"Select Installation Directory for {software_name}",
                initialdir="C:\\Program Files"
            )
            
            if not custom_directory:
                self.append_bot_message("❌ No directory selected. Installation cancelled.")
                self.speak("No directory selected. Installation cancelled.")
                return
            
            self.append_bot_message(f"📁 Installing to: {custom_directory}")
            self.speak("Installing to selected directory.")
        else:  # No - use default
            self.append_bot_message("📁 Installing to default directory")
            self.speak("Installing to default directory.")
        
        # Proceed with installation
        self.install_file(file_path, custom_directory)

    def install_file(self, file_path, custom_directory=None):
        """Install a specific file"""
        filename = os.path.basename(file_path)
        installer_name = os.path.splitext(filename)[0].title()
        
        self.append_bot_message(f"Installing: {filename}")
        
        installer_type, command = self.detect_installer_type(file_path, custom_directory)
        if not installer_type:
            self.append_bot_message("❌ Unsupported file type.")
            return

        self.append_bot_message(f"Detected installer type: {installer_type}")

        # Special handling for batch files (Office installer)
        if installer_type == "bat":
            self.install_bat_with_choice(file_path)
            return

        if self.run_installer(command, installer_name):
            self.append_bot_message("✅ Installation started successfully! Please wait...")
            self.speak("Installation started successfully.")
        else:
            self.append_bot_message("❌ Failed to start installation.")
            self.speak("Installation failed to start.")

    def detect_installer_type(self, path, custom_directory=None):
        """Detect installer type and build command with optional custom directory"""
        _, ext = os.path.splitext(path.lower())
        filename = os.path.basename(path).lower()

        silent_switches = {
            '.msi': ['/i', '/qn', '/norestart'],
            '.exe': {
                'default': ['/S', '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/SP-'],
                'inno': ['/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/SP-'],
                'nsis': ['/S'],
                'installshield': ['/s', '/v"/qn"'],
                'wise': ['/s'],
                '7zip': ['/S'],
                'winrar': ['/s'],
                'adobe': ['/sAll', '/rs', '/rps', '/msi', '/norestart', '/quiet', 'EULA_ACCEPT=YES']
            },
            '.bat': [],
            '.cmd': []
        }

        # Add custom directory parameter if specified
        if ext == '.msi':
            cmd = ['msiexec'] + silent_switches[ext] + [f'"{path}"']
            if custom_directory:
                cmd.append(f'INSTALLDIR="{custom_directory}"')
            return 'msi', cmd
            
        if ext == ".bat":
            return "bat", path
        if ext == ".cmd":
            return "cmd", [path]

        if ext == '.exe':
            installer_type = 'default'
            try:
                with open(path, 'rb') as f:
                    content = f.read(2048)
                    if b'Inno Setup' in content:
                        installer_type = 'inno'
                    elif b'Nullsoft Install System' in content:
                        installer_type = 'nsis'
                    elif b'Adobe' in content or 'adobe' in filename:
                        installer_type = 'adobe'
            except:
                pass
            if '7z' in filename: installer_type = '7zip'
            elif 'winrar' in filename: installer_type = 'winrar'
            elif 'installshield' in filename: installer_type = 'installshield'
            elif 'wise' in filename: installer_type = 'wise'
            elif 'acro' in filename or 'adobe' in filename: installer_type = 'adobe'

            cmd = [f'"{path}"'] + silent_switches[ext].get(installer_type, silent_switches[ext]['default'])
            
            # Add directory parameter based on installer type
            if custom_directory:
                if installer_type == 'inno':
                    cmd.append(f'/DIR="{custom_directory}"')
                elif installer_type == 'nsis':
                    cmd.append(f'/D={custom_directory}')
                elif installer_type == '7zip':
                    cmd.append(f'/D="{custom_directory}"')
                elif installer_type in ['default', 'installshield', 'wise']:
                    cmd.append(f'/INSTALLDIR="{custom_directory}"')
                elif installer_type == 'adobe':
                    cmd.append(f'INSTALLDIR="{custom_directory}"')

            return installer_type, cmd

        return None, None

    def install_bat_with_choice(self, bat_path):
        """Handle batch file installation with user choice"""
        choice = simpledialog.askstring(
            "Installation Option",
            "Enter your choice:\n"
            "1 - Office Pro Plus 2021 Volume 64-bit\n"
            "2 - Visio Pro 2021 Volume 64-bit\n"
            "3 - Project Pro 2021 Volume 64-bit"
        )

        if not choice or choice not in ["1", "2", "3"]:
            self.append_bot_message("Invalid choice. Installation cancelled.")
            return

        self.append_bot_message(f"Installing Office option {choice}...")
        self.speak(f"Installing Office option {choice}")

        try:
            result = ctypes.windll.shell32.ShellExecuteW(
                None, "runas", bat_path, choice, None, 1
            )
            if result <= 32:
                raise Exception(f"ShellExecute failed with error code {result}")
            self.append_bot_message("Installation started with administrator privileges.")
        except Exception as e:
            self.append_bot_message(f"Error running batch installer: {e}")

    def run_installer(self, command, installer_name):
        """Run installer with the given command"""
        try:
            if isinstance(command, list):
                command = ' '.join(command)

            logging.info(f"Running installer: {command}")

            process = subprocess.Popen(
                command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            with self.installation_lock:
                self.running_installations[installer_name] = process
                self.cancel_button.config(state=tk.NORMAL)

            threading.Thread(
                target=self.monitor_process,
                args=(process, installer_name),
                daemon=True
            ).start()
            return True
        except Exception as e:
            self.append_bot_message(f"Error starting installation: {e}")
            return False

    def monitor_process(self, process, installer_name):
        """Monitor the installation process"""
        try:
            self.append_bot_message(f"Monitoring {installer_name} installation...")
            self.update_progress(10)

            timeout = 3600
            start_time = time.time()

            while True:
                if time.time() - start_time > timeout:
                    self.append_bot_message("Installation timed out.")
                    process.terminate()
                    break
                if process.poll() is not None:
                    break
                self.update_progress(min(90, 10 + int(80 * (time.time() - start_time) / timeout)))
                time.sleep(1)

            return_code = process.returncode
            with self.installation_lock:
                if installer_name in self.running_installations:
                    del self.running_installations[installer_name]
                if not self.running_installations:
                    self.cancel_button.config(state=tk.DISABLED)

            self.update_progress(100)
            self.handle_installation_result(return_code, installer_name)
        except Exception as e:
            self.append_bot_message(f"Error monitoring installation: {e}")
            self.update_progress(0)

    def handle_installation_result(self, return_code, installer_name):
        """Handle the installation result"""
        success_codes = [0, 3010]
        error_codes = {
            1602: "User canceled installation",
            1603: "Fatal error during installation",
            1618: "Another installation already in progress",
            3221225786: "User canceled UAC prompt",
        }

        if return_code in success_codes:
            message = f"✅ {installer_name} installed successfully!"
            self.append_bot_message(message)
            self.speak(f"{installer_name} installed successfully!")
        elif return_code in error_codes:
            message = f"❌ {installer_name} failed: {error_codes[return_code]}"
            self.append_bot_message(message)
            self.speak("Installation failed.")
        else:
            message = f"⚠️ {installer_name} finished with code {return_code}"
            self.append_bot_message(message)

    def update_progress(self, value):
        """Update progress bar"""
        def inner():
            self.progress['value'] = value
            self.root.update_idletasks()
        self.root.after(0, inner)

    def cancel_installation(self):
        """Cancel running installation"""
        if not self.running_installations:
            return
        installer_name, process = next(iter(self.running_installations.items()))
        try:
            process.terminate()
            time.sleep(2)
            if process.poll() is None:
                process.kill()
            self.append_bot_message(f"🚫 {installer_name} installation cancelled.")
            self.speak("Installation cancelled.")
            with self.installation_lock:
                del self.running_installations[installer_name]
                self.cancel_button.config(state=tk.DISABLED)
            self.update_progress(0)
        except Exception as e:
            self.append_bot_message(f"Error cancelling installation: {e}")

    def install_from_browse(self):
        """Install from file browser"""
        initial = SOFTWARE_FOLDER if os.path.exists(SOFTWARE_FOLDER) else os.path.expanduser("~")
        file_path = filedialog.askopenfilename(
            title="Select installer (.exe, .msi, or .bat)",
            initialdir=initial,
            filetypes=[("Installers", "*.exe;*.msi;*.bat;*.cmd"), ("All files", "*.*")]
        )

        if not file_path:
            self.append_bot_message("No file selected.")
            return

        # Get software name from filename for directory dialog
        filename = os.path.basename(file_path)
        software_name = os.path.splitext(filename)[0]
        
        # Now ask for directory and install
        self.install_file_with_directory_selection(file_path, software_name)


if __name__ == "__main__":
    root = tk.Tk()
    app = InstallerBotApp(root)
    root.mainloop()