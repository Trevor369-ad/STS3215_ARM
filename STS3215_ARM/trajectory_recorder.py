# import tkinter as tk
# from tkinter import ttk, messagebox, filedialog
# import threading
# import queue
# import time
# import json
# import os

# # Import ONLY the raw commands from your driver
# from STS_driver import move, set_torque, get_status

# class TrajectoryRecorderGUI:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("STS3215 Raw Trajectory Recorder")
#         self.root.geometry("480x600")
#         self.root.resizable(False, False)

#         # Thread-safe queue for UI updates
#         self.gui_queue = queue.Queue()

#         # State Variables
#         self.active_ids = []       # Motors currently discovered
#         self.is_recording = False
#         self.is_playing = False
#         self.trajectory = []       # List of frames: [{'time': 0.1, 'positions': {0: 2048, 1: 1024}}, ...]

#         self._build_ui()
#         self.root.after(100, self.process_queue)

#     def _build_ui(self):
#         tk.Label(self.root, text="Raw Motor Trajectory Recorder", font=("Arial", 14, "bold")).pack(pady=5)
#         tk.Label(self.root, text="(Reads pure 0-4095 steps - No conversions, No homing)", fg="gray", font=("Arial", 9)).pack(pady=(0, 10))

#         # --- Discovery Panel ---
#         disc_frame = tk.LabelFrame(self.root, text="1. Motor Discovery", padx=10, pady=10)
#         disc_frame.pack(fill="x", padx=15, pady=5)
        
#         self.lbl_motors = tk.Label(disc_frame, text="Discovered Motors: None", fg="gray", font=("Arial", 10))
#         self.lbl_motors.pack(side="left")
        
#         tk.Button(disc_frame, text="Scan (0-10)", bg="#d3e0dc", command=self.scan_motors).pack(side="right")

#         # --- Record Panel ---
#         rec_frame = tk.LabelFrame(self.root, text="2. Record Raw Movement (Torque OFF)", padx=10, pady=10)
#         rec_frame.pack(fill="x", padx=15, pady=5)

#         self.btn_record = tk.Button(rec_frame, text="Start Recording", bg="#FFB6C1", font=("Arial", 10, "bold"), command=self.toggle_record)
#         self.btn_record.pack(fill="x", pady=5)
        
#         self.lbl_frames = tk.Label(rec_frame, text="Recorded Frames: 0 | Duration: 0.0s", font=("Arial", 10))
#         self.lbl_frames.pack(pady=2)

#         # Live data display to prove we are reading raw values
#         self.lbl_raw_data = tk.Label(rec_frame, text="Live Raw Pos: [Waiting...]", fg="blue", font=("Courier", 9))
#         self.lbl_raw_data.pack(pady=2)

#         # --- Save / Load Panel ---
#         file_frame = tk.LabelFrame(self.root, text="3. Save / Load", padx=10, pady=10)
#         file_frame.pack(fill="x", padx=15, pady=5)

#         tk.Button(file_frame, text="Save Trajectory", bg="#e6e6fa", command=self.save_trajectory).pack(side="left", expand=True, fill="x", padx=2)
#         tk.Button(file_frame, text="Load Trajectory", bg="#FFFACD", command=self.load_trajectory).pack(side="left", expand=True, fill="x", padx=2)

#         # --- Playback Panel ---
#         play_frame = tk.LabelFrame(self.root, text="4. Playback (Torque ON)", padx=10, pady=10)
#         play_frame.pack(fill="x", padx=15, pady=5)

#         self.btn_play = tk.Button(play_frame, text="Replay Trajectory", bg="#90EE90", font=("Arial", 10, "bold"), command=self.start_playback)
#         self.btn_play.pack(fill="x", pady=5)

#         self.progress = ttk.Progressbar(play_frame, orient="horizontal", length=100, mode="determinate")
#         self.progress.pack(fill="x", pady=5)

#         # Status Bar
#         self.status_label = tk.Label(self.root, text="Status: Ready", fg="blue", font=("Arial", 10))
#         self.status_label.pack(side="bottom", pady=10)

#     # --- QUEUE PROCESSOR ---
#     def process_queue(self):
#         try:
#             while True:
#                 msg_type, data = self.gui_queue.get_nowait()
#                 if msg_type == "status":
#                     self.status_label.config(text=f"Status: {data}")
#                 elif msg_type == "error":
#                     self.status_label.config(text=f"Error: {data}", fg="red")
#                 elif msg_type == "success":
#                     self.status_label.config(text=f"Status: {data}", fg="green")
#                 elif msg_type == "motors_found":
#                     self.active_ids = data
#                     self.lbl_motors.config(text=f"Discovered IDs: {self.active_ids}", fg="black")
#                 elif msg_type == "update_frames":
#                     self.lbl_frames.config(text=f"Recorded Frames: {data['frames']} | Duration: {data['time']:.1f}s")
#                 elif msg_type == "update_raw_data":
#                     self.lbl_raw_data.config(text=f"Live Raw Pos: {data}")
#                 elif msg_type == "progress":
#                     self.progress['value'] = data
#         except queue.Empty:
#             pass
#         self.root.after(100, self.process_queue)

#     def run_thread(self, target_func, *args):
#         threading.Thread(target=target_func, args=args, daemon=True).start()

#     # --- 1. SCAN MOTORS ---
#     def scan_motors(self):
#         self.gui_queue.put(("status", "Scanning motors 0-10..."))
#         self.run_thread(self._scan_thread)

#     def _scan_thread(self):
#         found = []
#         for i in range(11):
#             if get_status(i) is not None:
#                 found.append(i)
        
#         if found:
#             self.gui_queue.put(("motors_found", found))
#             self.gui_queue.put(("success", f"Found {len(found)} motors."))
#         else:
#             self.gui_queue.put(("error", "No motors found!"))

#     # --- 2. RECORDING ---
#     def toggle_record(self):
#         if not self.active_ids:
#             messagebox.showwarning("Warning", "Scan for motors first!")
#             return

#         if not self.is_recording:
#             # Start Recording
#             self.is_recording = True
#             self.trajectory = []
#             self.btn_record.config(text="Stop Recording", bg="#f8d5d5")
#             self.btn_play.config(state="disabled")
#             self.run_thread(self._record_thread)
#         else:
#             # Stop Recording
#             self.is_recording = False
#             self.btn_record.config(text="Start Recording", bg="#FFB6C1")
#             self.btn_play.config(state="normal")
            
#             # Re-enable torque so the arm doesn't drop
#             self.run_thread(self._set_torque_all, True)
#             self.gui_queue.put(("update_raw_data", "[Recording Stopped]"))

#     def _record_thread(self):
#         self.gui_queue.put(("status", "Disabling torque for free movement..."))
        
#         # Turn off torque for puppet mode
#         for m_id in self.active_ids:
#             set_torque(m_id, False)

#         self.gui_queue.put(("status", "Recording..."))
#         start_time = time.time()
        
#         while self.is_recording:
#             frame_time = time.time() - start_time
#             current_positions = {}
            
#             # Fetch raw data directly from the status json
#             for m_id in self.active_ids:
#                 if not self.is_recording: break
                
#                 status = get_status(m_id)
#                 if status and 'pos' in status:
#                     # Extracts the pure 0-4095 integer
#                     current_positions[m_id] = int(status['pos'])
            
#             if current_positions:
#                 self.trajectory.append({
#                     "time": frame_time,
#                     "positions": current_positions
#                 })
                
#                 self.gui_queue.put(("update_frames", {"frames": len(self.trajectory), "time": frame_time}))
                
#                 # Format a string to show the raw values on the GUI
#                 raw_str = " | ".join([f"ID {k}: {v}" for k, v in current_positions.items()])
#                 self.gui_queue.put(("update_raw_data", raw_str))
            
#             # Limit polling rate so we don't overwhelm the ESP32 Wi-Fi (~20Hz)
#             time.sleep(0.05)

#         self.gui_queue.put(("success", "Recording stopped."))

#     def _set_torque_all(self, enable):
#         for m_id in self.active_ids:
#             set_torque(m_id, enable)
#         state = "Enabled" if enable else "Disabled"
#         self.gui_queue.put(("status", f"Torque {state} on all motors."))

#     # --- 3. SAVE / LOAD ---
#     def save_trajectory(self):
#         if not self.trajectory:
#             messagebox.showwarning("Warning", "No trajectory to save!")
#             return

#         filepath = filedialog.asksaveasfilename(
#             defaultextension=".json",
#             filetypes=[("JSON Files", "*.json")],
#             title="Save Trajectory"
#         )
#         if filepath:
#             try:
#                 with open(filepath, 'w') as f:
#                     json.dump(self.trajectory, f, indent=4)
#                 self.gui_queue.put(("success", f"Saved to {os.basename(filepath)}"))
#             except Exception as e:
#                 self.gui_queue.put(("error", f"Save failed: {e}"))

#     def load_trajectory(self):
#         filepath = filedialog.askopenfilename(
#             filetypes=[("JSON Files", "*.json")],
#             title="Load Trajectory"
#         )
#         if filepath:
#             try:
#                 with open(filepath, 'r') as f:
#                     self.trajectory = json.load(f)
                
#                 # Update UI
#                 duration = self.trajectory[-1]["time"] if self.trajectory else 0
#                 self.gui_queue.put(("update_frames", {"frames": len(self.trajectory), "time": duration}))
#                 self.gui_queue.put(("success", f"Loaded {os.basename(filepath)}"))
                
#                 # Parse IDs from file
#                 if self.trajectory:
#                     loaded_ids = set(self.trajectory[0]["positions"].keys())
#                     loaded_ids = {int(k) for k in loaded_ids} # JSON dict keys are strings, make them ints
                    
#                     if not self.active_ids:
#                         self.active_ids = list(loaded_ids)
#                         self.gui_queue.put(("motors_found", self.active_ids))

#             except Exception as e:
#                 self.gui_queue.put(("error", f"Load failed: {e}"))

#     # --- 4. PLAYBACK ---
#     def start_playback(self):
#         if not self.trajectory:
#             messagebox.showwarning("Warning", "No trajectory loaded or recorded!")
#             return
        
#         if self.is_playing:
#             return

#         self.is_playing = True
#         self.btn_play.config(state="disabled")
#         self.btn_record.config(state="disabled")
#         self.run_thread(self._playback_thread)

#     def _playback_thread(self):
#         self.gui_queue.put(("status", "Enabling torque and preparing playback..."))
        
#         # Get all unique motors
#         all_motors = set()
#         for frame in self.trajectory:
#             for k in frame["positions"].keys():
#                 all_motors.add(int(k))

#         # Enable torque
#         for m_id in all_motors:
#             set_torque(m_id, True)

#         self.gui_queue.put(("status", "Replaying trajectory (Raw Positions)..."))
        
#         start_time = time.time()
#         total_frames = len(self.trajectory)
        
#         for i, frame in enumerate(self.trajectory):
#             # Wait precisely to match recorded timestamps
#             target_time = start_time + frame["time"]
#             time_to_wait = target_time - time.time()
            
#             if time_to_wait > 0:
#                 time.sleep(time_to_wait)
            
#             # Send movement commands
#             for m_id_str, pos in frame["positions"].items():
#                 m_id = int(m_id_str)
#                 raw_position = int(pos)
                
#                 # By passing type='position', we explicitly skip all angle geometry math, 
#                 # gear ratios, and limits in STS_driver.py. It sends the pure 0-4095 int.
#                 move(m_id, raw_position, speed=2500, type='position')
            
#             # Update progress bar
#             progress_pct = int((i + 1) / total_frames * 100)
#             self.gui_queue.put(("progress", progress_pct))

#         self.gui_queue.put(("success", "Playback finished."))
#         self.gui_queue.put(("progress", 0))
        
#         self.is_playing = False
#         self.root.after(0, lambda: self.btn_play.config(state="normal"))
#         self.root.after(0, lambda: self.btn_record.config(state="normal"))

# if __name__ == "__main__":
#     root = tk.Tk()
#     app = TrajectoryRecorderGUI(root)
#     root.mainloop()

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import queue
import time
import json
import os

# Import ONLY the raw commands from your driver
from STS_driver import move, set_torque, get_status

class TrajectoryRecorderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Raw Trajectory Recorder (IDs 4 & 5)")
        self.root.geometry("480x600")
        self.root.resizable(False, False)

        # Thread-safe queue for UI updates
        self.gui_queue = queue.Queue()

        # State Variables
        self.target_motors = [4, 5]  # Hardcoded restriction
        self.active_ids = []         # Motors currently discovered (subset of target_motors)
        self.is_recording = False
        self.is_playing = False
        self.trajectory = []         # List of frames: [{'time': 0.1, 'positions': {4: 2048, 5: 1024}}, ...]

        self._build_ui()
        self.root.after(100, self.process_queue)

    def _build_ui(self):
        tk.Label(self.root, text="Raw Motor Trajectory Recorder", font=("Arial", 14, "bold")).pack(pady=5)
        tk.Label(self.root, text="(Restricted strictly to Motors ID 4 and 5)", fg="gray", font=("Arial", 10, "bold")).pack(pady=(0, 10))

        # --- Discovery Panel ---
        disc_frame = tk.LabelFrame(self.root, text="1. Motor Discovery", padx=10, pady=10)
        disc_frame.pack(fill="x", padx=15, pady=5)
        
        self.lbl_motors = tk.Label(disc_frame, text="Discovered: None (Looking for 4 & 5)", fg="gray", font=("Arial", 10))
        self.lbl_motors.pack(side="left")
        
        tk.Button(disc_frame, text="Scan (IDs 4 & 5)", bg="#d3e0dc", command=self.scan_motors).pack(side="right")

        # --- Record Panel ---
        rec_frame = tk.LabelFrame(self.root, text="2. Record Raw Movement (Torque OFF)", padx=10, pady=10)
        rec_frame.pack(fill="x", padx=15, pady=5)

        self.btn_record = tk.Button(rec_frame, text="Start Recording", bg="#FFB6C1", font=("Arial", 10, "bold"), command=self.toggle_record)
        self.btn_record.pack(fill="x", pady=5)
        
        self.lbl_frames = tk.Label(rec_frame, text="Recorded Frames: 0 | Duration: 0.0s", font=("Arial", 10))
        self.lbl_frames.pack(pady=2)

        # Live data display to prove we are reading raw values
        self.lbl_raw_data = tk.Label(rec_frame, text="Live Raw Pos: [Waiting...]", fg="blue", font=("Courier", 9))
        self.lbl_raw_data.pack(pady=2)

        # --- Save / Load Panel ---
        file_frame = tk.LabelFrame(self.root, text="3. Save / Load", padx=10, pady=10)
        file_frame.pack(fill="x", padx=15, pady=5)

        tk.Button(file_frame, text="Save Trajectory", bg="#e6e6fa", command=self.save_trajectory).pack(side="left", expand=True, fill="x", padx=2)
        tk.Button(file_frame, text="Load Trajectory", bg="#FFFACD", command=self.load_trajectory).pack(side="left", expand=True, fill="x", padx=2)

        # --- Playback Panel ---
        play_frame = tk.LabelFrame(self.root, text="4. Playback (Torque ON)", padx=10, pady=10)
        play_frame.pack(fill="x", padx=15, pady=5)

        self.btn_play = tk.Button(play_frame, text="Replay Trajectory", bg="#90EE90", font=("Arial", 10, "bold"), command=self.start_playback)
        self.btn_play.pack(fill="x", pady=5)

        self.progress = ttk.Progressbar(play_frame, orient="horizontal", length=100, mode="determinate")
        self.progress.pack(fill="x", pady=5)

        # Status Bar
        self.status_label = tk.Label(self.root, text="Status: Ready", fg="blue", font=("Arial", 10))
        self.status_label.pack(side="bottom", pady=10)

    # --- QUEUE PROCESSOR ---
    def process_queue(self):
        try:
            while True:
                msg_type, data = self.gui_queue.get_nowait()
                if msg_type == "status":
                    self.status_label.config(text=f"Status: {data}")
                elif msg_type == "error":
                    self.status_label.config(text=f"Error: {data}", fg="red")
                elif msg_type == "success":
                    self.status_label.config(text=f"Status: {data}", fg="green")
                elif msg_type == "motors_found":
                    self.active_ids = data
                    self.lbl_motors.config(text=f"Ready to record IDs: {self.active_ids}", fg="black")
                elif msg_type == "update_frames":
                    self.lbl_frames.config(text=f"Recorded Frames: {data['frames']} | Duration: {data['time']:.1f}s")
                elif msg_type == "update_raw_data":
                    self.lbl_raw_data.config(text=f"Live Raw Pos: {data}")
                elif msg_type == "progress":
                    self.progress['value'] = data
        except queue.Empty:
            pass
        self.root.after(100, self.process_queue)

    def run_thread(self, target_func, *args):
        threading.Thread(target=target_func, args=args, daemon=True).start()

    # --- 1. SCAN MOTORS ---
    def scan_motors(self):
        self.gui_queue.put(("status", "Checking connection for IDs 4 and 5..."))
        self.run_thread(self._scan_thread)

    def _scan_thread(self):
        found = []
        # Strictly look ONLY for the target motors (4 and 5)
        for i in self.target_motors:
            if get_status(i) is not None:
                found.append(i)
        
        if found:
            self.gui_queue.put(("motors_found", found))
            self.gui_queue.put(("success", f"Found motors: {found}"))
        else:
            self.gui_queue.put(("error", "Could not find ID 4 or 5! Check connections."))

    # --- 2. RECORDING ---
    def toggle_record(self):
        if not self.active_ids:
            messagebox.showwarning("Warning", "Scan for motors first! Make sure 4 and/or 5 are connected.")
            return

        if not self.is_recording:
            # Start Recording
            self.is_recording = True
            self.trajectory = []
            self.btn_record.config(text="Stop Recording", bg="#f8d5d5")
            self.btn_play.config(state="disabled")
            self.run_thread(self._record_thread)
        else:
            # Stop Recording
            self.is_recording = False
            self.btn_record.config(text="Start Recording", bg="#FFB6C1")
            self.btn_play.config(state="normal")
            
            # Re-enable torque so the motors hold position
            self.run_thread(self._set_torque_all, True)
            self.gui_queue.put(("update_raw_data", "[Recording Stopped]"))

    def _record_thread(self):
        self.gui_queue.put(("status", "Disabling torque on 4 & 5 for free movement..."))
        
        # Turn off torque strictly for discovered 4 and 5
        for m_id in self.active_ids:
            set_torque(m_id, False)

        self.gui_queue.put(("status", "Recording..."))
        start_time = time.time()
        
        while self.is_recording:
            frame_time = time.time() - start_time
            current_positions = {}
            
            # Fetch raw data for 4 and 5 directly from JSON
            for m_id in self.active_ids:
                if not self.is_recording: break
                
                status = get_status(m_id)
                if status and 'pos' in status:
                    current_positions[m_id] = int(status['pos'])
            
            if current_positions:
                self.trajectory.append({
                    "time": frame_time,
                    "positions": current_positions
                })
                
                self.gui_queue.put(("update_frames", {"frames": len(self.trajectory), "time": frame_time}))
                
                # Update live feed
                raw_str = " | ".join([f"ID {k}: {v}" for k, v in current_positions.items()])
                self.gui_queue.put(("update_raw_data", raw_str))
            
            # Limit polling rate (~20Hz)
            time.sleep(0.05)

        self.gui_queue.put(("success", "Recording stopped."))

    def _set_torque_all(self, enable):
        for m_id in self.active_ids:
            set_torque(m_id, enable)
        state = "Enabled" if enable else "Disabled"
        self.gui_queue.put(("status", f"Torque {state} on IDs {self.active_ids}."))

    # --- 3. SAVE / LOAD ---
    def save_trajectory(self):
        if not self.trajectory:
            messagebox.showwarning("Warning", "No trajectory to save!")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json")],
            title="Save Trajectory"
        )
        if filepath:
            try:
                with open(filepath, 'w') as f:
                    json.dump(self.trajectory, f, indent=4)
                self.gui_queue.put(("success", f"Saved to {os.basename(filepath)}"))
            except Exception as e:
                self.gui_queue.put(("error", f"Save failed: {e}"))

    def load_trajectory(self):
        filepath = filedialog.askopenfilename(
            filetypes=[("JSON Files", "*.json")],
            title="Load Trajectory"
        )
        if filepath:
            try:
                with open(filepath, 'r') as f:
                    self.trajectory = json.load(f)
                
                # Update UI
                duration = self.trajectory[-1]["time"] if self.trajectory else 0
                self.gui_queue.put(("update_frames", {"frames": len(self.trajectory), "time": duration}))
                self.gui_queue.put(("success", f"Loaded {os.basename(filepath)}"))
                
                # Ensure we only care about 4 & 5 from the file
                if self.trajectory:
                    loaded_ids = set(self.trajectory[0]["positions"].keys())
                    # Filter out anything that isn't 4 or 5 just to be extremely safe
                    filtered_ids = [int(k) for k in loaded_ids if int(k) in self.target_motors]
                    
                    if not self.active_ids and filtered_ids:
                        self.active_ids = filtered_ids
                        self.gui_queue.put(("motors_found", self.active_ids))

            except Exception as e:
                self.gui_queue.put(("error", f"Load failed: {e}"))

    # --- 4. PLAYBACK ---
    def start_playback(self):
        if not self.trajectory:
            messagebox.showwarning("Warning", "No trajectory loaded or recorded!")
            return
        
        if self.is_playing:
            return

        self.is_playing = True
        self.btn_play.config(state="disabled")
        self.btn_record.config(state="disabled")
        self.run_thread(self._playback_thread)

    def _playback_thread(self):
        self.gui_queue.put(("status", "Enabling torque and preparing playback..."))
        
        # Enable torque only for 4 and 5
        for m_id in self.active_ids:
            set_torque(m_id, True)

        self.gui_queue.put(("status", "Replaying trajectory on IDs 4 & 5..."))
        
        start_time = time.time()
        total_frames = len(self.trajectory)
        
        for i, frame in enumerate(self.trajectory):
            # Wait precisely to match recorded timestamps
            target_time = start_time + frame["time"]
            time_to_wait = target_time - time.time()
            
            if time_to_wait > 0:
                time.sleep(time_to_wait)
            
            # Send movement commands
            for m_id_str, pos in frame["positions"].items():
                m_id = int(m_id_str)
                
                # Double-check that we ONLY send commands to 4 and 5
                if m_id in self.target_motors:
                    raw_position = int(pos)
                    # type='position' skips all STS_driver.py angle limitations
                    move(m_id, raw_position, speed=2500, type='position')
            
            # Update progress bar
            progress_pct = int((i + 1) / total_frames * 100)
            self.gui_queue.put(("progress", progress_pct))

        self.gui_queue.put(("success", "Playback finished."))
        self.gui_queue.put(("progress", 0))
        
        self.is_playing = False
        self.root.after(0, lambda: self.btn_play.config(state="normal"))
        self.root.after(0, lambda: self.btn_record.config(state="normal"))

if __name__ == "__main__":
    root = tk.Tk()
    app = TrajectoryRecorderGUI(root)
    root.mainloop()