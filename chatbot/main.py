import tkinter as tk
from tkinter import messagebox, filedialog, ttk
from PIL import Image, ImageTk, ImageSequence
import subprocess
import os
import threading
from plyer import notification
import ctypes

import sys
import os

# Replace your BASE_PATH and SOFTWARE_FOLDER code with this:
if getattr(sys, 'frozen', False):
    # Running in PyInstaller bundle
    BASE_PATH = os.path.dirname(sys.executable)  # Path to the directory containing the executable
    SOFTWARE_FOLDER = os.path.join(BASE_PATH, "software_db")
else:
    # Running in development
    BASE_PATH = os.path.dirname(os.path.abspath(__file__))
    SOFTWARE_FOLDER = os.path.join(BASE_PATH, "software_db")

print(f"Executable path: {sys.executable}")
print(f"BASE_PATH: {BASE_PATH}")
print(f"SOFTWARE_FOLDER: {SOFTWARE_FOLDER}")
print(f"Folder exists: {os.path.exists(SOFTWARE_FOLDER)}")
if os.path.exists(SOFTWARE_FOLDER):
    print(f"Contents: {os.listdir(SOFTWARE_FOLDER)}")

SOFTWARE_COMMANDS = {
    "vlc": "VLC_Setup.exe",
    "chrome": "ChromeSetup.exe",
    "notepad++": "NotepadPP_Setup.exe",
    "opera": "OperaSetup.exe"
}

class InstallerBotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ AI Software Installer")
        self.root.geometry("620x500")
        self.root.configure(bg="#0b0f1a")
        self.root.resizable(True, True)

        # ========== MAIN CARD ==========
        self.card = tk.Frame(root, bg="#131b2e", bd=0, relief="flat", highlightthickness=2, highlightbackground="#6a5acd")
        self.card.place(relx=0.5, rely=0.5, anchor="center", width=580, height=460)

        # ========== TITLE ==========
        title_label = tk.Label(self.card, text="🤖 AI Software Installer", font=("Segoe UI", 18, "bold"),
                               bg="#131b2e", fg="#8a2be2")
        title_label.pack(pady=(10, 0))

        # ========== CHAT AREA ==========
        self.chat_area = tk.Text(self.card, bg="#0b0f1a", fg="#ffffff", insertbackground="white",
                                 font=("Consolas", 11), wrap=tk.WORD, width=70, height=15, bd=0, padx=10, pady=10)
        self.chat_area.pack(pady=(10, 5))
        self.chat_area.insert(tk.END, "🤖 Bot: Hi! Tell me which software to install.\n")
        self.chat_area.config(state=tk.DISABLED)

        # ========== ENTRY + BUTTON ==========
        entry_frame = tk.Frame(self.card, bg="#131b2e")
        entry_frame.pack(pady=10)

        self.entry = tk.Entry(entry_frame, font=("Segoe UI", 11), width=40, bg="#0f1522", fg="white", insertbackground="white",
                              bd=1, relief="solid", highlightthickness=1, highlightbackground="#8a2be2")
        self.entry.pack(side=tk.LEFT, padx=(0, 10))
        self.entry.bind("<Return>", self.handle_input)

        self.send_button = tk.Button(entry_frame, text="Send", font=("Segoe UI", 10, "bold"),
                                     bg="#8a2be2", fg="white", activebackground="#a76eff", activeforeground="black",
                                     bd=0, padx=15, pady=5, command=self.handle_input, cursor="hand2")
        self.send_button.pack(side=tk.LEFT)

        # ========== BOT ICON ==========
        self.icon_label = tk.Label(self.card, bg="#131b2e", highlightthickness=0, bd=0)
        self.icon_label.place(x=425, y=195)
        self.load_animation("assets/bot_icon_1.gif")

    def load_animation(self, gif_path):
    # Open the GIF and convert it to RGBA to handle transparency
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

    def animate(self):
        frame = self.frames[self.anim_index]
        self.icon_label.config(image=frame)
        self.anim_index = (self.anim_index + 1) % len(self.frames)
        self.root.after(5, self.animate)

    def handle_input(self, event=None):
        user_input = self.entry.get().lower().strip()
        self.entry.delete(0, tk.END)

        self.chat_area.config(state=tk.NORMAL)
        self.chat_area.insert(tk.END, f"🧑 You: {user_input}\n")
        self.chat_area.config(state=tk.DISABLED)

        found = False
        for key in SOFTWARE_COMMANDS:
            if key in user_input:
                exe_file = SOFTWARE_COMMANDS[key]
                self.install_software(exe_file)
                found = True
                break

        if not found:
            self.append_bot_message("I didn't understand. Try: Install VLC")

    def append_bot_message(self, message):
        self.chat_area.config(state=tk.NORMAL)
        self.chat_area.insert(tk.END, f"🤖 Bot: {message}\n")
        self.chat_area.config(state=tk.DISABLED)
 
    def install_software(self, exe_name):
        exe_path = os.path.join(SOFTWARE_FOLDER, exe_name)
        
        # Debugging output
       # self.append_bot_message(f"Looking for installer at: {exe_path}")
        
        if not os.path.exists(exe_path):
            self.append_bot_message(f"Error: {exe_name} not found at {exe_path}")
            self.append_bot_message(f"Available files: {os.listdir(SOFTWARE_FOLDER)}")
            return

        install_dir = filedialog.askdirectory(title="Select Installation Directory")
        if not install_dir:
            self.append_bot_message("Installation cancelled by user.")
            return

        self.append_bot_message(f"Installing {exe_name} silently...")

        # Progress Bar
        progress = ttk.Progressbar(self.card, orient="horizontal", mode="indeterminate", length=300)
        progress.pack(pady=10)
        progress.start()

        def run_installer():
            try:
                silent_args = ""
                exe_path_quoted = f'"{exe_path}"'  # Quote the path in case of spaces

                if "vlc" in exe_name.lower():
                    silent_args = f'/S /D="{install_dir}"'
                elif "chrome" in exe_name.lower():
                    silent_args = '/silent /install'
                elif "notepad" in exe_name.lower():
                    silent_args = f'/S /D="{install_dir}"'
                elif "opera" in exe_name.lower():
                    silent_args = f'/silent /install /launchopera=0 /setdefaultbrowser=0 /D="{install_dir}"'
                else:
                    silent_args = '/S'

               # self.append_bot_message(f"Running: {exe_path_quoted} {silent_args}")

                # Try with ShellExecute first
                result = ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", exe_path, silent_args, None, 1
                )
                
                if result <= 32:
                    raise Exception(f"ShellExecute failed with error code {result}")
                    
                self.append_bot_message("Installation started successfully!")
                
                # Simple message box notification
               # ctypes.windll.user32.MessageBoxW(0, f"{exe_name} is installing silently...", "Installation Started", 0x40)
                self.root.after(8000, lambda: self.append_bot_message(
                    "Installation likely complete. Please check the target folder or Start Menu."
                ))
            except Exception as e:
                self.append_bot_message(f"Failed with error: {str(e)}")
                # Try to run without admin rights as fallback
                try:
                    subprocess.Popen([exe_path] + silent_args.split())
                    self.append_bot_message("Started installer with standard privileges")
                except Exception as e2:
                    self.append_bot_message(f"Also failed with standard privileges: {str(e2)}")
            finally:
                progress.stop()
                progress.destroy()

        threading.Thread(target=run_installer).start()


# Run App
if __name__ == "__main__":
    root = tk.Tk()
    app = InstallerBotApp(root)
    root.mainloop()
