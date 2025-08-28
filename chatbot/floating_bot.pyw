import sys
import tkinter as tk
from PIL import Image, ImageTk, ImageSequence
import subprocess
import os

class AnimatedDesktopBot:
    def __init__(self, gif_path, launch_command):
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        self.root.wm_attributes("-transparentcolor", "white")

        self.canvas = tk.Canvas(self.root, width=150, height=150, highlightthickness=0, bg='white')
        self.canvas.pack()

        self.frames = [ImageTk.PhotoImage(img.convert("RGBA")) for img in ImageSequence.Iterator(Image.open(gif_path))]
        self.frame_index = 0
        self.image_on_canvas = self.canvas.create_image(0, 0, anchor=tk.NW, image=self.frames[0])

        self.animate()

        self.root.geometry("+1200+550")

        self.canvas.tag_bind(self.image_on_canvas, "<Button-1>", self.launch_app)
        self.canvas.tag_bind(self.image_on_canvas, "<Button-3>", self.close_app)

        self.canvas.bind("<ButtonPress-1>", self.start_move)
        self.canvas.bind("<B1-Motion>", self.do_move)
        self.canvas.bind("<ButtonRelease-1>", self.stop_move)

        self.launch_command = launch_command
        self.root.mainloop()

    def animate(self):
        self.frame_index = (self.frame_index + 1) % len(self.frames)
        self.canvas.itemconfig(self.image_on_canvas, image=self.frames[self.frame_index])
        self.root.after(100, self.animate)

    def launch_app(self, event):
        try:
            # Use pythonw to launch main.py silently (no CMD window)
            subprocess.Popen(self.launch_command, shell=True)
        except Exception as e:
            print("Error:", e)

    def close_app(self, event):
        self.root.destroy()

    def start_move(self, event):
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        dx = event.x - self.x
        dy = event.y - self.y
        new_x = self.root.winfo_x() + dx
        new_y = self.root.winfo_y() + dy
        self.root.geometry(f"+{new_x}+{new_y}")

    def stop_move(self, event):
        pass


if __name__ == "__main__":
     base_dir = os.path.dirname(os.path.abspath(__file__))
     gif_path = os.path.join(base_dir, "assets", "bot_icon.gif")
     main_exe_path = os.path.join(os.path.dirname(sys.executable), "main.exe")
     launch_command = f'start "" "{main_exe_path}"'

     AnimatedDesktopBot(gif_path, launch_command)

