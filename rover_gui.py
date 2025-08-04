# gui_runner.py (beautiful version)
import tkinter as tk
from tkinter import ttk, messagebox
from mars_rover_simulation import MarsRover, TerrainType, Direction
import time

class RoverGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🌌 Mars Rover Simulation")
        self.root.configure(bg="#1e1e2f")
        self.map = [
            ["E", "R", "A"],
            ["C", "E", "R"],
            ["E", "A", "C"]
        ]
        self.rover = MarsRover(
            plateau_map=self.map,
            initial_state={"position": [0, 0], "direction": "N"},
            max_power=10,
            charging_rate=2,
            command_sequence=""
        )

        self.terrain_colors = {
            TerrainType.EASY: "#FFD700",      # Gold
            TerrainType.ROUGH: "#a0522d",     # Sienna
            TerrainType.CHARGING: "#32CD32",  # Lime Green
            TerrainType.ANOMALY: "#FF69B4",   # Hot Pink
            TerrainType.OUT_OF_BOUNDS: "#4b4b4b"  # Dark Gray
        }

        self.terrain_emojis = {
            TerrainType.EASY: "🟨",
            TerrainType.ROUGH: "🪨",
            TerrainType.CHARGING: "⚡",
            TerrainType.ANOMALY: "🧪",
            TerrainType.OUT_OF_BOUNDS: "❌"
        }

        self.cell_size = 60
        self.log = []
        self.setup_ui()
        self.draw_map()
        self.update_status()

    def setup_ui(self):
        style = ttk.Style()
        style.theme_use('default')
        style.configure("TFrame", background="#1e1e2f")
        style.configure("TLabel", background="#1e1e2f", foreground="white", font=("Segoe UI", 10))
        style.configure("TButton", padding=6, relief="flat", background="#3e3e5e", foreground="white", font=("Segoe UI", 10, "bold"))
        style.map("TButton", background=[("active", "#ff5e5e")])

        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.grid(row=0, column=0)

        self.map_frame = ttk.Frame(main_frame)
        self.map_frame.grid(row=0, column=0, rowspan=2)

        status_frame = ttk.LabelFrame(main_frame, text="Rover Status")
        status_frame.grid(row=0, column=1, sticky="nw", padx=10)

        self.status_labels = {}
        for i, label in enumerate(["Position", "Direction", "Power", "Scientific Data"]):
            ttk.Label(status_frame, text=label + ":").grid(row=i, column=0, sticky="w")
            self.status_labels[label] = ttk.Label(status_frame, text="")
            self.status_labels[label].grid(row=i, column=1, sticky="w")

        self.battery_bar = ttk.Progressbar(status_frame, length=150, maximum=10)
        self.battery_bar.grid(row=2, column=2, padx=10)
        self.data_bar = ttk.Progressbar(status_frame, length=150, maximum=10)
        self.data_bar.grid(row=3, column=2, padx=10)

        control_frame = ttk.LabelFrame(main_frame, text="Controls")
        control_frame.grid(row=1, column=1, sticky="sw", padx=10, pady=10)

        btn_frame = ttk.Frame(control_frame)
        btn_frame.grid(row=0, column=0, pady=5)
        ttk.Button(btn_frame, text="↑", command=lambda: self.execute_command("M"), width=3).grid(row=0, column=1)
        ttk.Button(btn_frame, text="←", command=lambda: self.execute_command("L"), width=3).grid(row=1, column=0)
        ttk.Button(btn_frame, text="→", command=lambda: self.execute_command("R"), width=3).grid(row=1, column=2)
        ttk.Button(btn_frame, text="P", command=lambda: self.execute_command("P"), width=3).grid(row=1, column=1)

        ttk.Label(control_frame, text="Command Sequence:").grid(row=2, column=0, sticky="w", pady=5)
        self.cmd_entry = ttk.Entry(control_frame)
        self.cmd_entry.grid(row=3, column=0, sticky="ew")

        ttk.Button(control_frame, text="Execute Sequence", command=self.execute_sequence).grid(row=4, column=0, pady=5)
        ttk.Button(control_frame, text="Reset Rover", command=self.reset_rover).grid(row=5, column=0, pady=5)

        self.canvas = tk.Canvas(self.map_frame, width=self.cell_size * len(self.map[0]), height=self.cell_size * len(self.map), bg="#2e2e3f")
        self.canvas.grid(row=0, column=0)

        log_frame = ttk.LabelFrame(main_frame, text="Mission Log")
        log_frame.grid(row=0, column=2, rowspan=2, sticky="nsew", padx=10)
        self.log_text = tk.Text(log_frame, height=20, width=40, state="disabled", bg="#1e1e2f", fg="#dddddd", font=("Consolas", 9))
        self.log_text.grid(row=0, column=0)

    def draw_map(self):
        self.canvas.delete("all")
        for y in range(len(self.map)):
            for x in range(len(self.map[0])):
                terrain = self.map[y][x]
                color = self.terrain_colors[TerrainType(terrain)]
                emoji = self.terrain_emojis[TerrainType(terrain)]
                self.canvas.create_rectangle(
                    x * self.cell_size, (len(self.map) - 1 - y) * self.cell_size,
                    (x + 1) * self.cell_size, (len(self.map) - y) * self.cell_size,
                    fill=color, outline="black"
                )
                self.canvas.create_text(
                    x * self.cell_size + self.cell_size // 2,
                    (len(self.map) - 1 - y) * self.cell_size + self.cell_size // 2,
                    text=emoji, font=("Segoe UI Emoji", 18)
                )
        self.draw_rover()

    def draw_rover(self):
        x = self.rover.x * self.cell_size + self.cell_size // 2
        y = (len(self.map) - 1 - self.rover.y) * self.cell_size + self.cell_size // 2
        self.canvas.create_oval(x - 15, y - 15, x + 15, y + 15, fill="red", outline="white", width=2)
        arrow = {
            Direction.NORTH: (0, -20),
            Direction.EAST: (20, 0),
            Direction.SOUTH: (0, 20),
            Direction.WEST: (-20, 0)
        }[self.rover.direction]
        self.canvas.create_line(x, y, x + arrow[0], y + arrow[1], arrow=tk.LAST, width=3, fill="white")

    def update_status(self):
        state = self.rover.get_current_state()
        self.status_labels["Position"].config(text=f"[{state.position[0]}, {state.position[1]}]")
        self.status_labels["Direction"].config(text=state.direction)
        self.status_labels["Power"].config(text=str(state.power))
        self.status_labels["Scientific Data"].config(text=str(state.scientific_data))
        self.battery_bar["value"] = state.power
        self.data_bar["value"] = state.scientific_data

    def log_command(self, cmd):
        status = f"✅ Executed: {cmd}\n" if self.rover.power > 0 else f"⚠️ Failed: {cmd}\n"
        self.log_text.config(state="normal")
        self.log_text.insert("end", status)
        self.log_text.see("end")
        self.log_text.config(state="disabled")

    def execute_command(self, cmd):
        if self.rover.power <= 0:
            messagebox.showwarning("Warning", "No power remaining!")
            return

        temp_rover = MarsRover(
            plateau_map=self.map,
            initial_state={"position": [self.rover.x, self.rover.y], "direction": self.rover.direction},
            max_power=self.rover.power,
            charging_rate=self.rover.charging_rate,
            command_sequence=cmd
        )
        result = temp_rover.simulate()
        self.rover = temp_rover
        self.log_command(cmd)
        self.draw_map()
        self.update_status()

        if "Failed" in result["status"]:
            messagebox.showwarning("Mission Status", result["status"])

    def execute_sequence(self):
        sequence = self.cmd_entry.get().upper()
        if not sequence or not all(c in "MLRP" for c in sequence):
            messagebox.showerror("Invalid Input", "Use only M, L, R, P")
            return

        for cmd in sequence:
            if self.rover.power <= 0:
                break
            self.execute_command(cmd)
            self.root.update()
            time.sleep(0.3)

    def reset_rover(self):
        self.rover = MarsRover(
            plateau_map=self.map,
            initial_state={"position": [0, 0], "direction": "N"},
            max_power=10,
            charging_rate=2,
            command_sequence=""
        )
        self.cmd_entry.delete(0, tk.END)
        self.log_text.config(state="normal")
        self.log_text.delete("1.0", tk.END)
        self.log_text.config(state="disabled")
        self.log = []
        self.draw_map()
        self.update_status()

if __name__ == "__main__":
    root = tk.Tk()
    app = RoverGUI(root)
    root.mainloop()
