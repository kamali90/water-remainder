import tkinter as tk
from tkinter import messagebox, simpledialog
import json
import os
import threading
import time
from datetime import datetime
from plyer import notification

DATA_FILE = "hydration_data.json"

# === App State ===
data = {
    "date": "",
    "name": "",
    "weight": "",
    "goal": 2.5,
    "interval": 60,
    "intake": 0.0,
    "history": []
}

running = False


# === Data Handling ===
def load_data():
    global data
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            saved = json.load(f)
            today = datetime.now().strftime("%x")

            if saved["date"] == today:
                data = saved
            else:
                data["date"] = today
                data["name"] = saved.get("name", "")
                data["weight"] = saved.get("weight", "")
                data["goal"] = saved.get("goal", 2.5)
    else:
        data["date"] = datetime.now().strftime("%x")


def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)


# === Logic ===
def calculate_goal():
    try:
        weight = float(weight_entry.get())
        goal = round(weight * 0.033, 2)
        goal_entry.delete(0, tk.END)
        goal_entry.insert(0, str(goal))
        data["goal"] = goal
        save_data()
        update_ui()
    except:
        messagebox.showerror("Error", "Enter valid weight")


def add_water(amount):
    data["intake"] += amount
    now = datetime.now().strftime("%H:%M")
    data["history"].insert(0, {"time": now, "amount": amount})
    save_data()
    update_ui()

    if data["intake"] >= data["goal"]:
        messagebox.showinfo("Congrats 🎉", "You reached your goal!")


def custom_water():
    val = simpledialog.askinteger("Custom", "Enter ml:")
    if val:
        add_water(val / 1000)


def reset_day():
    if messagebox.askyesno("Reset", "Reset today?"):
        data["intake"] = 0
        data["history"] = []
        save_data()
        update_ui()


# === Reminder ===
def reminder_loop():
    global running
    while running:
        mins = int(interval_entry.get())
        time.sleep(mins * 60)

        if running:
            notification.notify(
                title="Hydration Reminder",
                message=f"Hey {data['name']}, drink water 💧",
                timeout=5
            )


def start_reminder():
    global running
    running = True
    threading.Thread(target=reminder_loop, daemon=True).start()
    status_label.config(text="Reminder ON", fg="green")


def stop_reminder():
    global running
    running = False
    status_label.config(text="Reminder OFF", fg="gray")


# === UI Update ===
def update_ui():
    intake_label.config(text=f"{data['intake']:.2f} / {data['goal']:.2f} L")

    percent = min((data["intake"] / data["goal"]) * 100, 100)
    progress["value"] = percent

    history_box.delete(0, tk.END)
    for item in data["history"]:
        ml = int(item["amount"] * 1000)
        history_box.insert(tk.END, f"{ml} ml at {item['time']}")


# === GUI ===
root = tk.Tk()
root.title("Hydration Tracker")
root.geometry("400x600")

# Inputs
tk.Label(root, text="Name").pack()
name_entry = tk.Entry(root)
name_entry.pack()

tk.Label(root, text="Weight (kg)").pack()
weight_entry = tk.Entry(root)
weight_entry.pack()

tk.Button(root, text="Calculate Goal", command=calculate_goal).pack()

tk.Label(root, text="Goal (L)").pack()
goal_entry = tk.Entry(root)
goal_entry.pack()

tk.Label(root, text="Interval (mins)").pack()
interval_entry = tk.Entry(root)
interval_entry.insert(0, "60")
interval_entry.pack()

# Controls
tk.Button(root, text="Start Reminder", command=start_reminder).pack()
tk.Button(root, text="Stop Reminder", command=stop_reminder).pack()

status_label = tk.Label(root, text="Reminder OFF", fg="gray")
status_label.pack()

# Progress
from tkinter.ttk import Progressbar
progress = Progressbar(root, length=200)
progress.pack()

intake_label = tk.Label(root, text="0 / 0 L")
intake_label.pack()

# Buttons
tk.Button(root, text="+250ml", command=lambda: add_water(0.25)).pack()
tk.Button(root, text="+500ml", command=lambda: add_water(0.5)).pack()
tk.Button(root, text="+Custom", command=custom_water).pack()

# History
tk.Label(root, text="History").pack()
history_box = tk.Listbox(root, height=10)
history_box.pack(fill="both", expand=True)

tk.Button(root, text="Reset Day", command=reset_day).pack()

# Load data
load_data()
update_ui()

root.mainloop()
