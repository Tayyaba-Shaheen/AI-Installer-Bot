import sys
import tkinter as tk
from PIL import Image, ImageTk, ImageSequence
import subprocess
import os
import time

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

        self.root.geometry("+1130+500")

        # Bind right click for closing
        self.canvas.tag_bind(self.image_on_canvas, "<Button-3>", self.close_app)

        # Variables for drag detection
        self.drag_start_pos = None
        self.drag_threshold = 5  # pixels movement to consider it a drag
        self.last_click_time = 0
        self.double_click_threshold = 0.3  # seconds

        # Bind mouse events
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

        self.launch_command = launch_command
        self.root.mainloop()

    def animate(self):
        self.frame_index = (self.frame_index + 1) % len(self.frames)
        self.canvas.itemconfig(self.image_on_canvas, image=self.frames[self.frame_index])
        self.root.after(100, self.animate)

    def launch_app(self, event=None):
        try:
            if getattr(sys, 'frozen', False):
                # EXE mode
                subprocess.Popen(self.launch_command, shell=True)
            else:
                # Dev mode - run main.py with current Python
                subprocess.Popen(f'"{sys.executable}" "{self.launch_command}"', shell=True)
        except Exception as e:
            print("Error launching app:", e)

    def close_app(self, event=None):
        self.root.destroy()

    def on_press(self, event):
        self.drag_start_pos = (event.x, event.y)
        self.press_time = time.time()

    def on_drag(self, event):
        if self.drag_start_pos:
            dx = event.x - self.drag_start_pos[0]
            dy = event.y - self.drag_start_pos[1]
            
            # Only start moving if we've moved beyond the threshold
            if (abs(dx) > self.drag_threshold or abs(dy) > self.drag_threshold):
                new_x = self.root.winfo_x() + dx
                new_y = self.root.winfo_y() + dy
                self.root.geometry(f"+{new_x}+{new_y}")
                self.drag_start_pos = (event.x, event.y)  # Update reference point

    def on_release(self, event):
        if self.drag_start_pos:
            dx = event.x - self.drag_start_pos[0]
            dy = event.y - self.drag_start_pos[1]
            
            # If movement was small and quick, consider it a click
            current_time = time.time()
            if (abs(dx) <= self.drag_threshold and 
                abs(dy) <= self.drag_threshold and
                (current_time - self.press_time) < self.double_click_threshold):
                self.launch_app()
                
        self.drag_start_pos = None

if __name__ == "__main__":
    if getattr(sys, 'frozen', False):
        base_dir = os.path.dirname(sys.executable)
        main_app_path = os.path.join(base_dir, "main.exe")
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        main_app_path = os.path.join(base_dir, "main.py")

    gif_path = os.path.join(base_dir, "assets", "bot_icon.gif")
    AnimatedDesktopBot(gif_path, main_app_path)