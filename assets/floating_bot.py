import tkinter as tk
from PIL import Image, ImageTk, ImageSequence
import subprocess
import os

class AnimatedDesktopBot:
    def __init__(self, gif_path, launch_command):
        self.root = tk.Tk()
        self.root.overrideredirect(True)  # Remove window border
        self.root.wm_attributes("-topmost", True)
        self.root.wm_attributes("-transparentcolor", "white")

        self.canvas = tk.Canvas(self.root, width=150, height=150, highlightthickness=0, bg='white')
        self.canvas.pack()

        # Load GIF
        self.frames = [ImageTk.PhotoImage(img.convert("RGBA")) for img in ImageSequence.Iterator(Image.open(gif_path))]
        self.frame_index = 0
        self.image_on_canvas = self.canvas.create_image(0, 0, anchor=tk.NW, image=self.frames[0])

        self.animate()

        # Place in corner
        self.root.geometry("+50+280")

        # Click action
        self.canvas.tag_bind(self.image_on_canvas, "<Button-1>", self.launch_app)

        self.launch_command = launch_command
        self.root.mainloop()

    def animate(self):
        self.frame_index = (self.frame_index + 1) % len(self.frames)
        self.canvas.itemconfig(self.image_on_canvas, image=self.frames[self.frame_index])
        self.root.after(100, self.animate)

    def launch_app(self, event):
        print("Launching your app...")
        try:
            subprocess.Popen(self.launch_command, shell=True)
        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    # Adjust paths relative to this file
    gif_path = os.path.join(os.path.dirname(__file__), "assets", "bot_icon.gif")
    
    # Command to launch your main app, adjust if your main app is a .py or .exe
    launch_command = f'python "{os.path.join(os.path.dirname(__file__), "main.py")}"'
    
    AnimatedDesktopBot(gif_path, launch_command)
