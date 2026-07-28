# multi_app1.0.py
import tkinter as tk
from tkinter import ttk, messagebox
import time
import threading
import json
from pathlib import Path
import winsound

# ============================================================
# BASE DIR (JSON saves in same folder as this .py)
# ============================================================
BASE_DIR = Path(__file__).parent

# ============================================================
# 1. TO-DO LIST (Long Entry Field, JSON in program folder)
# ============================================================

class TodoFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        self.listbox = tk.Listbox(self, width=60, height=12)
        self.listbox.pack(pady=10)

        # LONG ENTRY FIELD
        self.entry = ttk.Entry(self, width=60)
        self.entry.pack(pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=5)

        ttk.Button(btn_frame, text="Add Task", command=self.add_task).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="Remove Selected", command=self.remove_task).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="Clear Tasks", command=self.clear_tasks).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="Save Tasks", command=self.save_tasks).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="Load Tasks", command=self.load_tasks).pack(side="left", padx=3)

    def add_task(self):
        task = self.entry.get().strip()
        if task:
            self.listbox.insert(tk.END, task)
            self.entry.delete(0, tk.END)

    def remove_task(self):
        sel = self.listbox.curselection()
        for i in reversed(sel):
            self.listbox.delete(i)

    def clear_tasks(self):
        self.listbox.delete(0, tk.END)

    def save_tasks(self):
        tasks = self.listbox.get(0, tk.END)
        with (BASE_DIR / "tasks.json").open("w", encoding="utf-8") as f:
            json.dump(list(tasks), f, indent=2)
        messagebox.showinfo("Saved", "Tasks saved successfully in tasks.json.")

    def load_tasks(self):
        path = BASE_DIR / "tasks.json"
        if not path.exists():
            messagebox.showwarning("No file", "tasks.json not found in program folder.")
            return
        with path.open("r", encoding="utf-8") as f:
            tasks = json.load(f)
        self.listbox.delete(0, tk.END)
        for t in tasks:
            self.listbox.insert(tk.END, t)


# ============================================================
# 2. COUNTDOWN TIMER (Beep + Flash Black/White Until Stopped)
# ============================================================

class TimerFrame(ttk.Frame):
    def __init__(self, parent, style: ttk.Style):
        super().__init__(parent)

        self.style = style
        self.time_left = tk.StringVar(value="00:00:00")

        self.display = ttk.Label(self, textvariable=self.time_left, font=("Arial", 24))
        self.display.pack(pady=10)

        self.entry = ttk.Entry(self, width=20)
        self.entry.insert(0, "60")  # default seconds
        self.entry.pack(pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=5)

        ttk.Button(btn_frame, text="Start", command=self.start_timer).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="Stop", command=self.stop_timer).pack(side="left", padx=3)
        ttk.Button(btn_frame, text="Clear", command=self.clear_timer).pack(side="left", padx=3)

        self.running = False
        self.flashing = False

        # initial style
        self.configure(style="Normal.TFrame")

    def start_timer(self):
        try:
            seconds = int(self.entry.get())
        except ValueError:
            messagebox.showerror("Error", "Enter a valid number of seconds.")
            return

        self.running = True
        self.flashing = False
        self.configure(style="Normal.TFrame")
        threading.Thread(target=self.run_timer, args=(seconds,), daemon=True).start()

    def run_timer(self, seconds):
        while seconds >= 0 and self.running:
            mins, secs = divmod(seconds, 60)
            hrs, mins = divmod(mins, 60)
            self.time_left.set(f"{hrs:02}:{mins:02}:{secs:02}")
            time.sleep(1)
            seconds -= 1

        if self.running:
            self.trigger_alarm()

    def trigger_alarm(self):
        self.flashing = True
        threading.Thread(target=self.flash_screen, daemon=True).start()
        threading.Thread(target=self.beep_loop, daemon=True).start()

    def flash_screen(self):
        while self.flashing:
            self.configure(style="Flash.TFrame")
            time.sleep(0.2)
            self.configure(style="Normal.TFrame")
            time.sleep(0.2)

    def beep_loop(self):
        while self.flashing:
            winsound.Beep(1000, 300)
            time.sleep(0.1)

    def stop_timer(self):
        self.running = False
        self.flashing = False
        self.configure(style="Normal.TFrame")

    def clear_timer(self):
        self.running = False
        self.flashing = False
        self.time_left.set("00:00:00")
        self.entry.delete(0, tk.END)
        self.entry.insert(0, "60")
        self.configure(style="Normal.TFrame")


# ============================================================
# 3. NOTEPAD (Dual-Pane Memory Manager + Clear Buttons)
# ============================================================

class NotepadFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        # FILE PATHS
        self.internal_path = BASE_DIR / "internal_note.json"
        self.external_path = BASE_DIR / "external_note.json"

        # ---------------------------
        # TOP SESSION WINDOW
        # ---------------------------
        ttk.Label(self, text="Session Window (Combined Memory)", font=("Arial", 12, "bold")).pack(pady=5)
        self.session_text = tk.Text(self, wrap="word", width=70, height=12)
        self.session_text.pack(padx=10, pady=5)

        ttk.Button(self, text="Clear Top Window", command=self.clear_top).pack(pady=3)

        # ---------------------------
        # UP / DOWN ARROWS
        # ---------------------------
        arrow_frame = ttk.Frame(self)
        arrow_frame.pack(pady=5)

        ttk.Button(arrow_frame, text="↑ Push Bottom → Top", command=self.push_up).pack(side="left", padx=10)
        ttk.Button(arrow_frame, text="↓ Push Top → Bottom", command=self.push_down).pack(side="left", padx=10)

        # ---------------------------
        # BOTTOM MEMORY WINDOW
        # ---------------------------
        ttk.Label(self, text="Memory Load Window", font=("Arial", 12, "bold")).pack(pady=5)
        self.memory_text = tk.Text(self, wrap="word", width=70, height=12)
        self.memory_text.pack(padx=10, pady=5)

        ttk.Button(self, text="Clear Bottom Window", command=self.clear_bottom).pack(pady=3)

        # ---------------------------
        # BUTTONS FOR INTERNAL/EXTERNAL
        # ---------------------------
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="Load Internal", command=self.load_internal).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Load External", command=self.load_external).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Save Internal", command=self.save_internal).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Save External", command=self.save_external).pack(side="left", padx=5)

    # ============================================================
    # CLEAR FUNCTIONS
    # ============================================================

    def clear_top(self):
        self.session_text.delete("1.0", tk.END)

    def clear_bottom(self):
        self.memory_text.delete("1.0", tk.END)

    # ============================================================
    # MEMORY LOAD FUNCTIONS
    # ============================================================

    def load_internal(self):
        if not self.internal_path.exists():
            messagebox.showwarning("Missing", "internal_note.json not found.")
            return
        with self.internal_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        self.memory_text.delete("1.0", tk.END)
        self.memory_text.insert("1.0", data.get("note", ""))

    def load_external(self):
        if not self.external_path.exists():
            messagebox.showwarning("Missing", "external_note.json not found.")
            return
        with self.external_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        self.memory_text.delete("1.0", tk.END)
        self.memory_text.insert("1.0", data.get("note", ""))

    # ============================================================
    # SAVE FUNCTIONS
    # ============================================================

    def save_internal(self):
        data = {"note": self.memory_text.get("1.0", tk.END)}
        with self.internal_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        messagebox.showinfo("Saved", "Saved to internal_note.json.")

    def save_external(self):
        data = {"note": self.memory_text.get("1.0", tk.END)}
        with self.external_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        messagebox.showinfo("Saved", "Saved to external_note.json.")

    # ============================================================
    # PUSH FUNCTIONS (MERGING MEMORY)
    # ============================================================

    def push_up(self):
        bottom = self.memory_text.get("1.0", tk.END).strip()
        if bottom:
            self.session_text.insert(tk.END, "\n" + bottom + "\n")

    def push_down(self):
        top = self.session_text.get("1.0", tk.END)
        self.memory_text.delete("1.0", tk.END)
        self.memory_text.insert("1.0", top)


# ============================================================
# MAIN APP
# ============================================================

class MultiApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Multi-App Suite 1.0")
        self.geometry("750x650")

        # Styles for flashing
        style = ttk.Style(self)
        style.configure("Normal.TFrame", background="black")
        style.configure("Flash.TFrame", background="white")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        notebook.add(TodoFrame(notebook), text="To-Do List")
        notebook.add(TimerFrame(notebook, style), text="Countdown Timer")
        notebook.add(NotepadFrame(notebook), text="Notepad")


if __name__ == "__main__":
    MultiApp().mainloop()

