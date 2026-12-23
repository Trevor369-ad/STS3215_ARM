# # import time
# # import threading
# # import queue
# # import json
# # import tkinter as tk
# # from tkinter import messagebox, filedialog, ttk

# # # Import your custom modules
# # from STS_driver import set_torque, get_joint_angles, moveArm, set_gripper

# # # --- Robot Control Wrappers ---
# # def open_gripper():
# #     set_gripper(90)

# # def close_gripper():
# #     set_gripper(20)

# # class RobotTeachGUI:
# #     def __init__(self, root):
# #         self.root = root
# #         self.root.title("Robot Arm Teach Pendant")
# #         self.root.geometry("850x600")
# #         self.root.resizable(False, False)

# #         # Thread-Safe Queue for UI Updates
# #         self.gui_queue = queue.Queue()

# #         # Data Structures
# #         self.library = {}       # Dict: name -> {"angles": [list], "gripper": str, "delay": float}
# #         self.sequence = []      # List of Dicts (the exact steps to execute)
        
# #         self.is_running = False # Playback state flag

# #         self._build_ui()
        
# #         # Start the Queue processor loop
# #         self.root.after(100, self.process_queue)

# #     def _build_ui(self):
# #         # --- TOP: Global Controls (Torque & Status) ---
# #         top_frame = tk.Frame(self.root, padx=10, pady=10, relief="raised", bd=2)
# #         top_frame.pack(fill="x")

# #         tk.Label(top_frame, text="1. Free-Move (Torque)", font=("Arial", 12, "bold")).pack(side="left", padx=10)
# #         tk.Button(top_frame, text="Disable Motors (Free Move)", bg="#f8d5d5", command=lambda: self._start_thread(self.toggle_torque, False)).pack(side="left", padx=5)
# #         tk.Button(top_frame, text="Enable Motors (Lock)", bg="#d3e0dc", command=lambda: self._start_thread(self.toggle_torque, True)).pack(side="left", padx=5)

# #         self.status_label = tk.Label(top_frame, text="Status: Ready", fg="green", font=("Arial", 12, "bold"))
# #         self.status_label.pack(side="right", padx=20)

# #         # Main Body split into 3 columns
# #         body_frame = tk.Frame(self.root, padx=10, pady=10)
# #         body_frame.pack(fill="both", expand=True)

# #         # ==========================================
# #         # LEFT COLUMN: Waypoint Creator & Library
# #         # ==========================================
# #         left_frame = tk.Frame(body_frame, width=250)
# #         left_frame.pack(side="left", fill="y", padx=5)

# #         tk.Label(left_frame, text="2. Record Position", font=("Arial", 12, "bold")).pack(pady=5)
        
# #         # Name Input
# #         name_frame = tk.Frame(left_frame)
# #         name_frame.pack(fill="x", pady=2)
# #         tk.Label(name_frame, text="Point Name:").pack(side="left")
# #         self.entry_name = tk.Entry(name_frame, width=15)
# #         self.entry_name.pack(side="right")
# #         self.entry_name.insert(0, "P1")

# #         # Gripper Action
# #         grip_frame = tk.LabelFrame(left_frame, text="Gripper Action at this point")
# #         grip_frame.pack(fill="x", pady=5)
# #         self.grip_var = tk.StringVar(value="ignore")
# #         tk.Radiobutton(grip_frame, text="Ignore", variable=self.grip_var, value="ignore").pack(anchor="w")
# #         tk.Radiobutton(grip_frame, text="Open Gripper", variable=self.grip_var, value="open").pack(anchor="w")
# #         tk.Radiobutton(grip_frame, text="Close Gripper", variable=self.grip_var, value="close").pack(anchor="w")

# #         # Delay Input
# #         delay_frame = tk.Frame(left_frame)
# #         delay_frame.pack(fill="x", pady=5)
# #         tk.Label(delay_frame, text="Wait time (sec):").pack(side="left")
# #         self.entry_delay = tk.Entry(delay_frame, width=5)
# #         self.entry_delay.pack(side="right")
# #         self.entry_delay.insert(0, "2.0")

# #         # Save Button
# #         tk.Button(left_frame, text="Read Arm & Save Point", bg="#FFFACD", font=("Arial", 10, "bold"), command=self.save_waypoint).pack(fill="x", pady=10)

# #         # Library Listbox
# #         tk.Label(left_frame, text="Saved Points Library", font=("Arial", 10, "bold")).pack(pady=(10,0))
# #         self.lib_listbox = tk.Listbox(left_frame, height=12)
# #         self.lib_listbox.pack(fill="both", expand=True)
# #         tk.Button(left_frame, text="Delete Selected Point", command=self.delete_waypoint).pack(fill="x", pady=2)

# #         # ==========================================
# #         # MIDDLE COLUMN: Transfer Buttons
# #         # ==========================================
# #         mid_frame = tk.Frame(body_frame, width=50)
# #         mid_frame.pack(side="left", fill="y", padx=10)

# #         tk.Label(mid_frame, text="3. Build").pack(pady=(150, 5))
# #         tk.Button(mid_frame, text="Add >>", bg="lightblue", font=("Arial", 10, "bold"), command=self.add_to_sequence).pack(fill="x", pady=5)
# #         tk.Button(mid_frame, text="<< Remove", bg="#f8d5d5", command=self.remove_from_sequence).pack(fill="x", pady=5)

# #         # ==========================================
# #         # RIGHT COLUMN: Sequence & Execution
# #         # ==========================================
# #         right_frame = tk.Frame(body_frame, width=300)
# #         right_frame.pack(side="left", fill="both", expand=True, padx=5)

# #         tk.Label(right_frame, text="4. Execution Sequence", font=("Arial", 12, "bold")).pack(pady=5)
        
# #         # Sequence Listbox
# #         seq_list_frame = tk.Frame(right_frame)
# #         seq_list_frame.pack(fill="both", expand=True)
        
# #         self.seq_listbox = tk.Listbox(seq_list_frame, height=15)
# #         self.seq_listbox.pack(side="left", fill="both", expand=True)
        
# #         # Scrollbar for sequence
# #         scrollbar = tk.Scrollbar(seq_list_frame)
# #         scrollbar.pack(side="right", fill="y")
# #         self.seq_listbox.config(yscrollcommand=scrollbar.set)
# #         scrollbar.config(command=self.seq_listbox.yview)

# #         # Reorder buttons
# #         reorder_frame = tk.Frame(right_frame)
# #         reorder_frame.pack(fill="x", pady=5)
# #         tk.Button(reorder_frame, text="Move Up", command=lambda: self.move_seq_item(-1)).pack(side="left", expand=True, fill="x", padx=2)
# #         tk.Button(reorder_frame, text="Move Down", command=lambda: self.move_seq_item(1)).pack(side="left", expand=True, fill="x", padx=2)

# #         # Execution Controls
# #         exec_frame = tk.LabelFrame(right_frame, text="Playback Controls", pady=10)
# #         exec_frame.pack(fill="x", pady=10)
        
# #         self.btn_run = tk.Button(exec_frame, text="▶ RUN SEQUENCE", bg="#90EE90", font=("Arial", 12, "bold"), command=self.run_sequence)
# #         self.btn_run.pack(side="left", expand=True, fill="x", padx=5)
        
# #         self.btn_stop = tk.Button(exec_frame, text="⏹ STOP", bg="#FFB6C1", font=("Arial", 12, "bold"), state="disabled", command=self.stop_sequence)
# #         self.btn_stop.pack(side="left", expand=True, fill="x", padx=5)

# #         # Save/Load Sequence
# #         file_frame = tk.Frame(right_frame)
# #         file_frame.pack(fill="x", pady=5)
# #         tk.Button(file_frame, text="💾 Save Sequence to File", command=self.save_to_file).pack(side="left", expand=True, fill="x", padx=2)
# #         tk.Button(file_frame, text="📂 Load Sequence File", command=self.load_from_file).pack(side="left", expand=True, fill="x", padx=2)


# #     # --- GUI Main Thread Loop ---

# #     def process_queue(self):
# #         """ Processes messages from background threads """
# #         while not self.gui_queue.empty():
# #             msg = self.gui_queue.get()
# #             if msg[0] == "STATUS":
# #                 self.status_label.config(text=msg[1], fg=msg[2])
# #             elif msg[0] == "PLAYBACK_DONE":
# #                 self.is_running = False
# #                 self.btn_run.config(state="normal")
# #                 self.btn_stop.config(state="disabled")
# #         self.root.after(100, self.process_queue)

# #     def _start_thread(self, target_func, *args):
# #         """ Launch background tasks safely """
# #         threading.Thread(target=target_func, args=args, daemon=True).start()

# #     # --- Hardware Control Logic ---

# #     def toggle_torque(self, enable):
# #         state = "Enabling" if enable else "Disabling (Free Move)"
# #         self.gui_queue.put(("STATUS", f"Status: {state} Motors...", "blue"))
# #         try:
# #             motor_ids = [0, 1, 3, 4, 5]
# #             for motor_id in motor_ids:
# #                 set_torque(motor_id, enable)
# #             status_color = "green" if enable else "orange"
# #             self.gui_queue.put(("STATUS", f"Status: Motors {'Locked' if enable else 'Free'}", status_color))
# #         except Exception as e:
# #             self.gui_queue.put(("STATUS", "Status: Torque Error", "red"))
# #             print(f"Torque Error: {e}")

# #     # --- Teaching Logic ---

# #     def save_waypoint(self):
# #         name = self.entry_name.get().strip()
# #         if not name:
# #             messagebox.showwarning("Input Error", "Please provide a name for the point.")
# #             return
        
# #         try:
# #             delay = float(self.entry_delay.get())
# #         except ValueError:
# #             messagebox.showwarning("Input Error", "Delay must be a number.")
# #             return

# #         self.gui_queue.put(("STATUS", "Status: Reading Arm Position...", "blue"))
# #         self._start_thread(self._fetch_and_save_point, name, self.grip_var.get(), delay)

# #     def _fetch_and_save_point(self, name, gripper_state, delay):
# #         try:
# #             raw_angles = get_joint_angles()
# #             # According to get_joint_angles output: (0, status0, status1, status3, status4, 0, status2, 0)
# #             # Extrapolating the 5 standard moveArm angles:
# #             arm_angles = [raw_angles[1], raw_angles[2], raw_angles[3], raw_angles[4], raw_angles[6]]
            
# #             # Save to Library dict
# #             self.library[name] = {
# #                 "angles": arm_angles,
# #                 "gripper": gripper_state,
# #                 "delay": delay
# #             }
            
# #             # Update GUI safely
# #             self.root.after(0, self._update_lib_listbox)
# #             self.gui_queue.put(("STATUS", f"Status: Point '{name}' Saved", "green"))
            
# #             # Auto-increment name (e.g., P1 -> P2)
# #             if name.startswith("P") and name[1:].isdigit():
# #                 next_num = int(name[1:]) + 1
# #                 self.root.after(0, lambda: [self.entry_name.delete(0, tk.END), self.entry_name.insert(0, f"P{next_num}")])

# #         except Exception as e:
# #             self.gui_queue.put(("STATUS", f"Status: Failed to read arm ({e})", "red"))

# #     def _update_lib_listbox(self):
# #         self.lib_listbox.delete(0, tk.END)
# #         for name in self.library.keys():
# #             self.lib_listbox.insert(tk.END, name)

# #     def delete_waypoint(self):
# #         selection = self.lib_listbox.curselection()
# #         if not selection:
# #             return
# #         name = self.lib_listbox.get(selection[0])
# #         del self.library[name]
# #         self._update_lib_listbox()

# #     # --- Sequence Building Logic ---

# #     def add_to_sequence(self):
# #         selection = self.lib_listbox.curselection()
# #         if not selection:
# #             return
# #         name = self.lib_listbox.get(selection[0])
        
# #         # Copy the data from the library into the execution sequence
# #         step_data = self.library[name].copy()
# #         step_data["name"] = name
        
# #         self.sequence.append(step_data)
# #         self._update_seq_listbox()

# #     def remove_from_sequence(self):
# #         selection = self.seq_listbox.curselection()
# #         if not selection:
# #             return
# #         index = selection[0]
# #         self.sequence.pop(index)
# #         self._update_seq_listbox()

# #     def move_seq_item(self, direction):
# #         selection = self.seq_listbox.curselection()
# #         if not selection:
# #             return
# #         index = selection[0]
# #         new_index = index + direction
        
# #         if 0 <= new_index < len(self.sequence):
# #             # Swap items
# #             self.sequence[index], self.sequence[new_index] = self.sequence[new_index], self.sequence[index]
# #             self._update_seq_listbox()
# #             self.seq_listbox.selection_set(new_index)

# #     def _update_seq_listbox(self):
# #         self.seq_listbox.delete(0, tk.END)
# #         for i, step in enumerate(self.sequence):
# #             grip_icon = "✋" if step['gripper'] == 'open' else ("✊" if step['gripper'] == 'close' else "➖")
# #             display_text = f"{i+1}. {step['name']} [{grip_icon}] ({step['delay']}s)"
# #             self.seq_listbox.insert(tk.END, display_text)

# #     # --- Playback Logic ---

# #     def run_sequence(self):
# #         if not self.sequence:
# #             messagebox.showinfo("Empty", "Sequence is empty. Add points first.")
# #             return
            
# #         self.is_running = True
# #         self.btn_run.config(state="disabled")
# #         self.btn_stop.config(state="normal")
# #         self._start_thread(self._playback_thread)

# #     def stop_sequence(self):
# #         self.is_running = False
# #         self.gui_queue.put(("STATUS", "Status: Stopping after current move...", "orange"))

# #     def _playback_thread(self):
# #         self.gui_queue.put(("STATUS", "Status: Sequence Started", "green"))
        
# #         for i, step in enumerate(self.sequence):
# #             if not self.is_running:
# #                 break
                
# #             # Highlight current step in listbox
# #             self.root.after(0, lambda idx=i: [self.seq_listbox.selection_clear(0, tk.END), self.seq_listbox.selection_set(idx)])
            
# #             self.gui_queue.put(("STATUS", f"Executing: {step['name']}", "blue"))
            
# #             try:
# #                 # 1. Handle Gripper
# #                 if step['gripper'] == 'open':
# #                     open_gripper()
# #                     time.sleep(0.5) # Wait for mechanical movement
# #                 elif step['gripper'] == 'close':
# #                     close_gripper()
# #                     time.sleep(0.5)

# #                 # 2. Move Arm
# #                 moveArm(angles=step['angles'], speed=300)

# #                 # 3. Wait/Delay before next step
# #                 # Broken into chunks so the "STOP" button works immediately
# #                 elapsed = 0
# #                 while elapsed < step['delay']:
# #                     if not self.is_running:
# #                         break
# #                     time.sleep(0.1)
# #                     elapsed += 0.1
                    
# #             except Exception as e:
# #                 self.gui_queue.put(("STATUS", f"Error at {step['name']}", "red"))
# #                 print(f"Sequence Error: {e}")
# #                 break

# #         if self.is_running:
# #             self.gui_queue.put(("STATUS", "Status: Sequence Finished Successfully", "green"))
# #         else:
# #             self.gui_queue.put(("STATUS", "Status: Sequence Stopped", "orange"))
            
# #         self.gui_queue.put(("PLAYBACK_DONE", "", ""))

# #     # --- File I/O Logic ---

# #     def save_to_file(self):
# #         if not self.library and not self.sequence:
# #             messagebox.showinfo("Info", "Nothing to save.")
# #             return
            
# #         filepath = filedialog.asksaveasfilename(
# #             defaultextension=".json",
# #             filetypes=[("JSON Files", "*.json")],
# #             title="Save Teaching Sequence"
# #         )
# #         if not filepath: return
        
# #         data = {
# #             "library": self.library,
# #             "sequence": self.sequence
# #         }
        
# #         try:
# #             with open(filepath, 'w') as f:
# #                 json.dump(data, f, indent=4)
# #             self.gui_queue.put(("STATUS", "Status: File Saved", "green"))
# #         except Exception as e:
# #             messagebox.showerror("Save Error", str(e))

# #     def load_from_file(self):
# #         filepath = filedialog.askopenfilename(
# #             filetypes=[("JSON Files", "*.json")],
# #             title="Load Teaching Sequence"
# #         )
# #         if not filepath: return
        
# #         try:
# #             with open(filepath, 'r') as f:
# #                 data = json.load(f)
                
# #             self.library = data.get("library", {})
# #             self.sequence = data.get("sequence", [])
            
# #             self._update_lib_listbox()
# #             self._update_seq_listbox()
# #             self.gui_queue.put(("STATUS", "Status: File Loaded", "green"))
# #         except Exception as e:
# #             messagebox.showerror("Load Error", str(e))

# # if __name__ == "__main__":
# #     root = tk.Tk()
# #     app = RobotTeachGUI(root)
# #     root.mainloop()

# import time
# import threading
# import queue
# import json
# import tkinter as tk
# from tkinter import messagebox, filedialog, ttk

# # Import your custom modules
# from STS_driver import set_torque, get_joint_angles, moveArm, set_gripper, move

# # --- Robot Control Wrappers ---
# def open_gripper():
#     set_gripper(90)

# def close_gripper():
#     set_gripper(20)

# class RobotTeachGUI:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("Robot Arm Teach Pendant")
#         self.root.geometry("850x650")
#         self.root.resizable(False, False)

#         # Thread-Safe Queue for UI Updates
#         self.gui_queue = queue.Queue()

#         # Data Structures
#         self.library = {}       # Dict: name -> {"angles": [list], "gripper": str, "delay": float}
#         self.sequence = []      # List of Dicts (the exact steps to execute)
        
#         self.is_running = False # Playback state flag

#         self._build_ui()
        
#         # Start the Queue processor loop
#         self.root.after(100, self.process_queue)

#     def _build_ui(self):
#         # --- TOP: Global Controls (Torque & Status) ---
#         top_frame = tk.Frame(self.root, padx=10, pady=10, relief="raised", bd=2)
#         top_frame.pack(fill="x")

#         tk.Label(top_frame, text="1. Free-Move (Torque)", font=("Arial", 12, "bold")).pack(side="left", padx=10)
#         tk.Button(top_frame, text="Disable Motors (Free Move)", bg="#f8d5d5", command=lambda: self._start_thread(self.toggle_torque, False)).pack(side="left", padx=5)
#         tk.Button(top_frame, text="Enable Motors (Lock)", bg="#d3e0dc", command=lambda: self._start_thread(self.toggle_torque, True)).pack(side="left", padx=5)

#         self.status_label = tk.Label(top_frame, text="Status: Ready", fg="green", font=("Arial", 12, "bold"))
#         self.status_label.pack(side="right", padx=20)

#         # Main Body split into 3 columns
#         body_frame = tk.Frame(self.root, padx=10, pady=10)
#         body_frame.pack(fill="both", expand=True)

#         # ==========================================
#         # LEFT COLUMN: Waypoint Creator & Library
#         # ==========================================
#         left_frame = tk.Frame(body_frame, width=280)
#         left_frame.pack(side="left", fill="y", padx=5)

#         tk.Label(left_frame, text="2. Record Position", font=("Arial", 12, "bold")).pack(pady=5)
        
#         # Name Input
#         name_frame = tk.Frame(left_frame)
#         name_frame.pack(fill="x", pady=2)
#         tk.Label(name_frame, text="Point Name:").pack(side="left")
#         self.entry_name = tk.Entry(name_frame, width=15)
#         self.entry_name.pack(side="right")
#         self.entry_name.insert(0, "P1")

#         # MANUAL BASE ANGLE OVERRIDE
#         base_frame = tk.LabelFrame(left_frame, text="Bottom Motor (No Feedback)")
#         base_frame.pack(fill="x", pady=5)
        
#         tk.Label(base_frame, text="Base Angle:").grid(row=0, column=0, padx=5, pady=5)
#         self.entry_base = tk.Entry(base_frame, width=8)
#         self.entry_base.grid(row=0, column=1, padx=5, pady=5)
#         self.entry_base.insert(0, "0.0")
        
#         tk.Button(base_frame, text="Test Base Move", command=self.test_base_angle).grid(row=0, column=2, padx=5, pady=5)

#         # Gripper Action
#         grip_frame = tk.LabelFrame(left_frame, text="Gripper Action at this point")
#         grip_frame.pack(fill="x", pady=5)
#         self.grip_var = tk.StringVar(value="ignore")
#         tk.Radiobutton(grip_frame, text="Ignore", variable=self.grip_var, value="ignore").pack(anchor="w")
#         tk.Radiobutton(grip_frame, text="Open Gripper", variable=self.grip_var, value="open").pack(anchor="w")
#         tk.Radiobutton(grip_frame, text="Close Gripper", variable=self.grip_var, value="close").pack(anchor="w")

#         # Delay Input
#         delay_frame = tk.Frame(left_frame)
#         delay_frame.pack(fill="x", pady=5)
#         tk.Label(delay_frame, text="Wait time (sec):").pack(side="left")
#         self.entry_delay = tk.Entry(delay_frame, width=5)
#         self.entry_delay.pack(side="right")
#         self.entry_delay.insert(0, "2.0")

#         # Save Button
#         tk.Button(left_frame, text="Read Arm & Save Point", bg="#FFFACD", font=("Arial", 10, "bold"), command=self.save_waypoint).pack(fill="x", pady=10)

#         # Library Listbox
#         tk.Label(left_frame, text="Saved Points Library", font=("Arial", 10, "bold")).pack(pady=(5,0))
#         self.lib_listbox = tk.Listbox(left_frame, height=10)
#         self.lib_listbox.pack(fill="both", expand=True)
#         tk.Button(left_frame, text="Delete Selected Point", command=self.delete_waypoint).pack(fill="x", pady=2)

#         # ==========================================
#         # MIDDLE COLUMN: Transfer Buttons
#         # ==========================================
#         mid_frame = tk.Frame(body_frame, width=50)
#         mid_frame.pack(side="left", fill="y", padx=10)

#         tk.Label(mid_frame, text="3. Build").pack(pady=(180, 5))
#         tk.Button(mid_frame, text="Add >>", bg="lightblue", font=("Arial", 10, "bold"), command=self.add_to_sequence).pack(fill="x", pady=5)
#         tk.Button(mid_frame, text="<< Remove", bg="#f8d5d5", command=self.remove_from_sequence).pack(fill="x", pady=5)

#         # ==========================================
#         # RIGHT COLUMN: Sequence & Execution
#         # ==========================================
#         right_frame = tk.Frame(body_frame, width=300)
#         right_frame.pack(side="left", fill="both", expand=True, padx=5)

#         tk.Label(right_frame, text="4. Execution Sequence", font=("Arial", 12, "bold")).pack(pady=5)
        
#         # Sequence Listbox
#         seq_list_frame = tk.Frame(right_frame)
#         seq_list_frame.pack(fill="both", expand=True)
        
#         self.seq_listbox = tk.Listbox(seq_list_frame, height=15)
#         self.seq_listbox.pack(side="left", fill="both", expand=True)
        
#         # Scrollbar for sequence
#         scrollbar = tk.Scrollbar(seq_list_frame)
#         scrollbar.pack(side="right", fill="y")
#         self.seq_listbox.config(yscrollcommand=scrollbar.set)
#         scrollbar.config(command=self.seq_listbox.yview)

#         # Reorder buttons
#         reorder_frame = tk.Frame(right_frame)
#         reorder_frame.pack(fill="x", pady=5)
#         tk.Button(reorder_frame, text="Move Up", command=lambda: self.move_seq_item(-1)).pack(side="left", expand=True, fill="x", padx=2)
#         tk.Button(reorder_frame, text="Move Down", command=lambda: self.move_seq_item(1)).pack(side="left", expand=True, fill="x", padx=2)

#         # Execution Controls
#         exec_frame = tk.LabelFrame(right_frame, text="Playback Controls", pady=10)
#         exec_frame.pack(fill="x", pady=10)
        
#         self.btn_run = tk.Button(exec_frame, text="▶ RUN SEQUENCE", bg="#90EE90", font=("Arial", 12, "bold"), command=self.run_sequence)
#         self.btn_run.pack(side="left", expand=True, fill="x", padx=5)
        
#         self.btn_stop = tk.Button(exec_frame, text="⏹ STOP", bg="#FFB6C1", font=("Arial", 12, "bold"), state="disabled", command=self.stop_sequence)
#         self.btn_stop.pack(side="left", expand=True, fill="x", padx=5)

#         # Save/Load Sequence
#         file_frame = tk.Frame(right_frame)
#         file_frame.pack(fill="x", pady=5)
#         tk.Button(file_frame, text="💾 Save Sequence to File", command=self.save_to_file).pack(side="left", expand=True, fill="x", padx=2)
#         tk.Button(file_frame, text="📂 Load Sequence File", command=self.load_from_file).pack(side="left", expand=True, fill="x", padx=2)


#     # --- GUI Main Thread Loop ---

#     def process_queue(self):
#         """ Processes messages from background threads """
#         while not self.gui_queue.empty():
#             msg = self.gui_queue.get()
#             if msg[0] == "STATUS":
#                 self.status_label.config(text=msg[1], fg=msg[2])
#             elif msg[0] == "PLAYBACK_DONE":
#                 self.is_running = False
#                 self.btn_run.config(state="normal")
#                 self.btn_stop.config(state="disabled")
#         self.root.after(100, self.process_queue)

#     def _start_thread(self, target_func, *args):
#         """ Launch background tasks safely """
#         threading.Thread(target=target_func, args=args, daemon=True).start()

#     # --- Hardware Control Logic ---

#     def toggle_torque(self, enable):
#         state = "Enabling" if enable else "Disabling (Free Move)"
#         self.gui_queue.put(("STATUS", f"Status: {state} Motors...", "blue"))
#         try:
#             # We don't disable motor 0 (base) because it has no feedback to recover its position
#             motor_ids = [0, 1, 3, 4, 5] 
#             for motor_id in motor_ids:
#                 set_torque(motor_id, enable)
#             status_color = "green" if enable else "orange"
#             self.gui_queue.put(("STATUS", f"Status: Arm {'Locked' if enable else 'Free'} (Base too)", status_color))
#         except Exception as e:
#             self.gui_queue.put(("STATUS", "Status: Torque Error", "red"))
#             print(f"Torque Error: {e}")

#     def test_base_angle(self):
#         try:
#             base_angle = -float(self.entry_base.get())
#             self.gui_queue.put(("STATUS", f"Status: Testing Base -> {base_angle}°...", "blue"))
#             # Send single move command to Base Motor (ID 0)
#             self._start_thread(move, 0, base_angle, 300)
#         except ValueError:
#             messagebox.showwarning("Input Error", "Base Angle must be a valid number.")

#     # --- Teaching Logic ---

#     def save_waypoint(self):
#         name = self.entry_name.get().strip()
#         if not name:
#             messagebox.showwarning("Input Error", "Please provide a name for the point.")
#             return
        
#         try:
#             delay = float(self.entry_delay.get())
#             base_angle = float(self.entry_base.get())
#         except ValueError:
#             messagebox.showwarning("Input Error", "Delay and Base Angle must be numbers.")
#             return

#         self.gui_queue.put(("STATUS", "Status: Reading Arm Position...", "blue"))
#         self._start_thread(self._fetch_and_save_point, name, self.grip_var.get(), delay, base_angle)

#     def _fetch_and_save_point(self, name, gripper_state, delay, base_angle):
#         try:
#             raw_angles = get_joint_angles()
            
#             # Combine the manual Base Angle with the physical feedback from the rest of the joints
#             # Driver Output layout: (0, status0, status1, status3, status4, 0, status2, 0)
#             arm_angles = [-base_angle, raw_angles[2], raw_angles[3], raw_angles[4], raw_angles[6]]
            
#             # Save to Library dict
#             self.library[name] = {
#                 "angles": arm_angles,
#                 "gripper": gripper_state,
#                 "delay": delay
#             }
            
#             # Update GUI safely
#             self.root.after(0, self._update_lib_listbox)
#             self.gui_queue.put(("STATUS", f"Status: Point '{name}' Saved", "green"))
            
#             # Auto-increment name (e.g., P1 -> P2)
#             if name.startswith("P") and name[1:].isdigit():
#                 next_num = int(name[1:]) + 1
#                 self.root.after(0, lambda: [self.entry_name.delete(0, tk.END), self.entry_name.insert(0, f"P{next_num}")])

#         except Exception as e:
#             self.gui_queue.put(("STATUS", f"Status: Failed to read arm ({e})", "red"))

#     def _update_lib_listbox(self):
#         self.lib_listbox.delete(0, tk.END)
#         for name in self.library.keys():
#             self.lib_listbox.insert(tk.END, name)

#     def delete_waypoint(self):
#         selection = self.lib_listbox.curselection()
#         if not selection:
#             return
#         name = self.lib_listbox.get(selection[0])
#         del self.library[name]
#         self._update_lib_listbox()

#     # --- Sequence Building Logic ---

#     def add_to_sequence(self):
#         selection = self.lib_listbox.curselection()
#         if not selection:
#             return
#         name = self.lib_listbox.get(selection[0])
        
#         # Copy the data from the library into the execution sequence
#         step_data = self.library[name].copy()
#         step_data["name"] = name
        
#         self.sequence.append(step_data)
#         self._update_seq_listbox()

#     def remove_from_sequence(self):
#         selection = self.seq_listbox.curselection()
#         if not selection:
#             return
#         index = selection[0]
#         self.sequence.pop(index)
#         self._update_seq_listbox()

#     def move_seq_item(self, direction):
#         selection = self.seq_listbox.curselection()
#         if not selection:
#             return
#         index = selection[0]
#         new_index = index + direction
        
#         if 0 <= new_index < len(self.sequence):
#             # Swap items
#             self.sequence[index], self.sequence[new_index] = self.sequence[new_index], self.sequence[index]
#             self._update_seq_listbox()
#             self.seq_listbox.selection_set(new_index)

#     def _update_seq_listbox(self):
#         self.seq_listbox.delete(0, tk.END)
#         for i, step in enumerate(self.sequence):
#             grip_icon = "✋" if step['gripper'] == 'open' else ("✊" if step['gripper'] == 'close' else "➖")
#             display_text = f"{i+1}. {step['name']} [{grip_icon}] ({step['delay']}s)"
#             self.seq_listbox.insert(tk.END, display_text)

#     # --- Playback Logic ---

#     def run_sequence(self):
#         if not self.sequence:
#             messagebox.showinfo("Empty", "Sequence is empty. Add points first.")
#             return
            
#         self.is_running = True
#         self.btn_run.config(state="disabled")
#         self.btn_stop.config(state="normal")
#         self._start_thread(self._playback_thread)

#     def stop_sequence(self):
#         self.is_running = False
#         self.gui_queue.put(("STATUS", "Status: Stopping after current move...", "orange"))

#     def _playback_thread(self):
#         self.gui_queue.put(("STATUS", "Status: Sequence Started", "green"))
        
#         # Force Enable Torque just in case user forgot
#         self.toggle_torque(True)
#         time.sleep(0.5)

#         for i, step in enumerate(self.sequence):
#             if not self.is_running:
#                 break
                
#             # Highlight current step in listbox
#             self.root.after(0, lambda idx=i: [self.seq_listbox.selection_clear(0, tk.END), self.seq_listbox.selection_set(idx)])
            
#             self.gui_queue.put(("STATUS", f"Executing: {step['name']}", "blue"))
            
#             try:
#                 # 1. Handle Gripper
#                 if step['gripper'] == 'open':
#                     open_gripper()
#                     time.sleep(0.5)
#                 elif step['gripper'] == 'close':
#                     close_gripper()
#                     time.sleep(0.5)

#                 # 2. Move Arm
#                 moveArm(angles=step['angles'], speed=300)

#                 # 3. Wait/Delay before next step
#                 elapsed = 0
#                 while elapsed < step['delay']:
#                     if not self.is_running:
#                         break
#                     time.sleep(0.1)
#                     elapsed += 0.1
                    
#             except Exception as e:
#                 self.gui_queue.put(("STATUS", f"Error at {step['name']}", "red"))
#                 print(f"Sequence Error: {e}")
#                 break

#         if self.is_running:
#             self.gui_queue.put(("STATUS", "Status: Sequence Finished Successfully", "green"))
#         else:
#             self.gui_queue.put(("STATUS", "Status: Sequence Stopped", "orange"))
            
#         self.gui_queue.put(("PLAYBACK_DONE", "", ""))

#     # --- File I/O Logic ---

#     def save_to_file(self):
#         if not self.library and not self.sequence:
#             messagebox.showinfo("Info", "Nothing to save.")
#             return
            
#         filepath = filedialog.asksaveasfilename(
#             defaultextension=".json",
#             filetypes=[("JSON Files", "*.json")],
#             title="Save Teaching Sequence"
#         )
#         if not filepath: return
        
#         data = {
#             "library": self.library,
#             "sequence": self.sequence
#         }
        
#         try:
#             with open(filepath, 'w') as f:
#                 json.dump(data, f, indent=4)
#             self.gui_queue.put(("STATUS", "Status: File Saved", "green"))
#         except Exception as e:
#             messagebox.showerror("Save Error", str(e))

#     def load_from_file(self):
#         filepath = filedialog.askopenfilename(
#             filetypes=[("JSON Files", "*.json")],
#             title="Load Teaching Sequence"
#         )
#         if not filepath: return
        
#         try:
#             with open(filepath, 'r') as f:
#                 data = json.load(f)
                
#             self.library = data.get("library", {})
#             self.sequence = data.get("sequence", [])
            
#             self._update_lib_listbox()
#             self._update_seq_listbox()
#             self.gui_queue.put(("STATUS", "Status: File Loaded", "green"))
#         except Exception as e:
#             messagebox.showerror("Load Error", str(e))

# if __name__ == "__main__":
#     root = tk.Tk()
#     app = RobotTeachGUI(root)
#     root.mainloop()


import time
import threading
import queue
import json
import tkinter as tk
from tkinter import messagebox, filedialog, ttk

# Import your custom modules
from STS_driver import set_torque, get_joint_angles, moveArm, set_gripper, move

# --- Robot Control Wrappers ---
def open_gripper():
    set_gripper(90)

def close_gripper():
    set_gripper(20)

class RobotTeachGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Robot Arm Teach Pendant")
        self.root.geometry("850x670")
        self.root.resizable(False, False)

        # Thread-Safe Queue for UI Updates
        self.gui_queue = queue.Queue()

        # Data Structures
        self.library = {}       # Dict: name -> {"angles": [list], "gripper": str, "delay": float}
        self.sequence = []      # List of Dicts (the exact steps to execute)
        
        self.is_running = False # Playback state flag

        self._build_ui()
        
        # Start the Queue processor loop
        self.root.after(100, self.process_queue)

    def _build_ui(self):
        # --- TOP: Global Controls (Torque & Status) ---
        top_frame = tk.Frame(self.root, padx=10, pady=10, relief="raised", bd=2)
        top_frame.pack(fill="x")

        tk.Label(top_frame, text="1. Free-Move (Torque)", font=("Arial", 12, "bold")).pack(side="left", padx=10)
        tk.Button(top_frame, text="Disable Motors (Free Move)", bg="#f8d5d5", command=lambda: self._start_thread(self.toggle_torque, False)).pack(side="left", padx=5)
        tk.Button(top_frame, text="Enable Motors (Lock)", bg="#d3e0dc", command=lambda: self._start_thread(self.toggle_torque, True)).pack(side="left", padx=5)

        self.status_label = tk.Label(top_frame, text="Status: Ready", fg="green", font=("Arial", 12, "bold"))
        self.status_label.pack(side="right", padx=20)

        # Main Body split into 3 columns
        body_frame = tk.Frame(self.root, padx=10, pady=10)
        body_frame.pack(fill="both", expand=True)

        # ==========================================
        # LEFT COLUMN: Waypoint Creator & Library
        # ==========================================
        left_frame = tk.Frame(body_frame, width=280)
        left_frame.pack(side="left", fill="y", padx=5)

        tk.Label(left_frame, text="2. Record Position", font=("Arial", 12, "bold")).pack(pady=5)
        
        # Name Input
        name_frame = tk.Frame(left_frame)
        name_frame.pack(fill="x", pady=2)
        tk.Label(name_frame, text="Point Name:").pack(side="left")
        self.entry_name = tk.Entry(name_frame, width=15)
        self.entry_name.pack(side="right")
        self.entry_name.insert(0, "P1")

        # MANUAL BASE ANGLE OVERRIDE
        base_frame = tk.LabelFrame(left_frame, text="Bottom Motor (No Feedback)")
        base_frame.pack(fill="x", pady=5)
        
        tk.Label(base_frame, text="Base Angle:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_base = tk.Entry(base_frame, width=8)
        self.entry_base.grid(row=0, column=1, padx=5, pady=5)
        self.entry_base.insert(0, "0.0")
        
        tk.Button(base_frame, text="Test Base Move", command=self.test_base_angle).grid(row=0, column=2, padx=5, pady=5)

        # GRIPPER ACTION & LIVE TEST
        grip_frame = tk.LabelFrame(left_frame, text="Gripper Action")
        grip_frame.pack(fill="x", pady=5)
        
        # Live Test Buttons
        live_grip_frame = tk.Frame(grip_frame)
        live_grip_frame.pack(fill="x", pady=2)
        tk.Button(live_grip_frame, text="🔓 Live Open", bg="#90EE90", command=lambda: self.live_test_gripper("open")).pack(side="left", expand=True, fill="x", padx=2)
        tk.Button(live_grip_frame, text="🔒 Live Close", bg="#FFB6C1", command=lambda: self.live_test_gripper("close")).pack(side="left", expand=True, fill="x", padx=2)

        # Radio Buttons for what gets saved
        self.grip_var = tk.StringVar(value="ignore")
        tk.Radiobutton(grip_frame, text="Ignore (Don't change)", variable=self.grip_var, value="ignore").pack(anchor="w")
        tk.Radiobutton(grip_frame, text="Save as: Open Gripper", variable=self.grip_var, value="open").pack(anchor="w")
        tk.Radiobutton(grip_frame, text="Save as: Close Gripper", variable=self.grip_var, value="close").pack(anchor="w")

        # Delay Input
        delay_frame = tk.Frame(left_frame)
        delay_frame.pack(fill="x", pady=5)
        tk.Label(delay_frame, text="Wait time (sec):").pack(side="left")
        self.entry_delay = tk.Entry(delay_frame, width=5)
        self.entry_delay.pack(side="right")
        self.entry_delay.insert(0, "2.0")

        # Save Button
        tk.Button(left_frame, text="Read Arm & Save Point", bg="#FFFACD", font=("Arial", 10, "bold"), command=self.save_waypoint).pack(fill="x", pady=10)

        # Library Listbox
        tk.Label(left_frame, text="Saved Points Library", font=("Arial", 10, "bold")).pack(pady=(5,0))
        self.lib_listbox = tk.Listbox(left_frame, height=9)
        self.lib_listbox.pack(fill="both", expand=True)
        tk.Button(left_frame, text="Delete Selected Point", command=self.delete_waypoint).pack(fill="x", pady=2)

        # ==========================================
        # MIDDLE COLUMN: Transfer Buttons
        # ==========================================
        mid_frame = tk.Frame(body_frame, width=50)
        mid_frame.pack(side="left", fill="y", padx=10)

        tk.Label(mid_frame, text="3. Build").pack(pady=(200, 5))
        tk.Button(mid_frame, text="Add >>", bg="lightblue", font=("Arial", 10, "bold"), command=self.add_to_sequence).pack(fill="x", pady=5)
        tk.Button(mid_frame, text="<< Remove", bg="#f8d5d5", command=self.remove_from_sequence).pack(fill="x", pady=5)

        # ==========================================
        # RIGHT COLUMN: Sequence & Execution
        # ==========================================
        right_frame = tk.Frame(body_frame, width=300)
        right_frame.pack(side="left", fill="both", expand=True, padx=5)

        tk.Label(right_frame, text="4. Execution Sequence", font=("Arial", 12, "bold")).pack(pady=5)
        
        # Sequence Listbox
        seq_list_frame = tk.Frame(right_frame)
        seq_list_frame.pack(fill="both", expand=True)
        
        self.seq_listbox = tk.Listbox(seq_list_frame, height=15)
        self.seq_listbox.pack(side="left", fill="both", expand=True)
        
        # Scrollbar for sequence
        scrollbar = tk.Scrollbar(seq_list_frame)
        scrollbar.pack(side="right", fill="y")
        self.seq_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.seq_listbox.yview)

        # Reorder buttons
        reorder_frame = tk.Frame(right_frame)
        reorder_frame.pack(fill="x", pady=5)
        tk.Button(reorder_frame, text="Move Up", command=lambda: self.move_seq_item(-1)).pack(side="left", expand=True, fill="x", padx=2)
        tk.Button(reorder_frame, text="Move Down", command=lambda: self.move_seq_item(1)).pack(side="left", expand=True, fill="x", padx=2)

        # Execution Controls
        exec_frame = tk.LabelFrame(right_frame, text="Playback Controls", pady=10)
        exec_frame.pack(fill="x", pady=10)
        
        self.btn_run = tk.Button(exec_frame, text="▶ RUN SEQUENCE", bg="#90EE90", font=("Arial", 12, "bold"), command=self.run_sequence)
        self.btn_run.pack(side="left", expand=True, fill="x", padx=5)
        
        self.btn_stop = tk.Button(exec_frame, text="⏹ STOP", bg="#FFB6C1", font=("Arial", 12, "bold"), state="disabled", command=self.stop_sequence)
        self.btn_stop.pack(side="left", expand=True, fill="x", padx=5)

        # Save/Load Sequence
        file_frame = tk.Frame(right_frame)
        file_frame.pack(fill="x", pady=5)
        tk.Button(file_frame, text="💾 Save Sequence to File", command=self.save_to_file).pack(side="left", expand=True, fill="x", padx=2)
        tk.Button(file_frame, text="📂 Load Sequence File", command=self.load_from_file).pack(side="left", expand=True, fill="x", padx=2)


    # --- GUI Main Thread Loop ---

    def process_queue(self):
        """ Processes messages from background threads """
        while not self.gui_queue.empty():
            msg = self.gui_queue.get()
            if msg[0] == "STATUS":
                self.status_label.config(text=msg[1], fg=msg[2])
            elif msg[0] == "PLAYBACK_DONE":
                self.is_running = False
                self.btn_run.config(state="normal")
                self.btn_stop.config(state="disabled")
        self.root.after(100, self.process_queue)

    def _start_thread(self, target_func, *args):
        """ Launch background tasks safely """
        threading.Thread(target=target_func, args=args, daemon=True).start()

    # --- Hardware Control Logic ---

    def toggle_torque(self, enable):
        state = "Enabling" if enable else "Disabling (Free Move)"
        self.gui_queue.put(("STATUS", f"Status: {state} Motors...", "blue"))
        try:
            # We don't disable motor 0 (base) because it has no feedback to recover its position
            motor_ids = [0, 1, 3, 4, 5] 
            for motor_id in motor_ids:
                set_torque(motor_id, enable)
            status_color = "green" if enable else "orange"
            self.gui_queue.put(("STATUS", f"Status: Arm {'Locked' if enable else 'Free'} (Base holds pos)", status_color))
        except Exception as e:
            self.gui_queue.put(("STATUS", "Status: Torque Error", "red"))
            print(f"Torque Error: {e}")

    def test_base_angle(self):
        try:
            base_angle = float(self.entry_base.get())
            self.gui_queue.put(("STATUS", f"Status: Testing Base -> {base_angle}°...", "blue"))
            self._start_thread(move, 0, -base_angle, 300)
        except ValueError:
            messagebox.showwarning("Input Error", "Base Angle must be a valid number.")

    def live_test_gripper(self, action):
        """ Actuates the gripper physically AND updates the radio button selection """
        self.grip_var.set(action) # Auto-select the save radio button
        self._start_thread(self._live_grip_thread, action)

    def _live_grip_thread(self, action):
        try:
            self.gui_queue.put(("STATUS", f"Status: {'Opening' if action=='open' else 'Closing'} Gripper...", "blue"))
            if action == "open":
                open_gripper()
            else:
                close_gripper()
            self.gui_queue.put(("STATUS", f"Status: Gripper {'Opened' if action=='open' else 'Closed'}", "green"))
        except Exception as e:
            self.gui_queue.put(("STATUS", "Status: Gripper Error", "red"))

    # --- Teaching Logic ---

    def save_waypoint(self):
        name = self.entry_name.get().strip()
        if not name:
            messagebox.showwarning("Input Error", "Please provide a name for the point.")
            return
        
        try:
            delay = float(self.entry_delay.get())
            base_angle = float(self.entry_base.get())
        except ValueError:
            messagebox.showwarning("Input Error", "Delay and Base Angle must be numbers.")
            return

        self.gui_queue.put(("STATUS", "Status: Reading Arm Position...", "blue"))
        self._start_thread(self._fetch_and_save_point, name, self.grip_var.get(), delay, base_angle)

    def _fetch_and_save_point(self, name, gripper_state, delay, base_angle):
        try:
            raw_angles = get_joint_angles()
            
            # Combine the manual Base Angle with the physical feedback from the rest of the joints
            arm_angles = [-base_angle, raw_angles[2], raw_angles[3], raw_angles[4], raw_angles[6]]
            
            # Save to Library dict
            self.library[name] = {
                "angles": arm_angles,
                "gripper": gripper_state,
                "delay": delay
            }
            
            # Update GUI safely
            self.root.after(0, self._update_lib_listbox)
            self.gui_queue.put(("STATUS", f"Status: Point '{name}' Saved", "green"))
            
            # Auto-increment name (e.g., P1 -> P2)
            if name.startswith("P") and name[1:].isdigit():
                next_num = int(name[1:]) + 1
                self.root.after(0, lambda: [self.entry_name.delete(0, tk.END), self.entry_name.insert(0, f"P{next_num}")])

        except Exception as e:
            self.gui_queue.put(("STATUS", f"Status: Failed to read arm ({e})", "red"))

    def _update_lib_listbox(self):
        self.lib_listbox.delete(0, tk.END)
        for name in self.library.keys():
            self.lib_listbox.insert(tk.END, name)

    def delete_waypoint(self):
        selection = self.lib_listbox.curselection()
        if not selection:
            return
        name = self.lib_listbox.get(selection[0])
        del self.library[name]
        self._update_lib_listbox()

    # --- Sequence Building Logic ---

    def add_to_sequence(self):
        selection = self.lib_listbox.curselection()
        if not selection:
            return
        name = self.lib_listbox.get(selection[0])
        
        # Copy the data from the library into the execution sequence
        step_data = self.library[name].copy()
        step_data["name"] = name
        
        self.sequence.append(step_data)
        self._update_seq_listbox()

    def remove_from_sequence(self):
        selection = self.seq_listbox.curselection()
        if not selection:
            return
        index = selection[0]
        self.sequence.pop(index)
        self._update_seq_listbox()

    def move_seq_item(self, direction):
        selection = self.seq_listbox.curselection()
        if not selection:
            return
        index = selection[0]
        new_index = index + direction
        
        if 0 <= new_index < len(self.sequence):
            # Swap items
            self.sequence[index], self.sequence[new_index] = self.sequence[new_index], self.sequence[index]
            self._update_seq_listbox()
            self.seq_listbox.selection_set(new_index)

    def _update_seq_listbox(self):
        self.seq_listbox.delete(0, tk.END)
        for i, step in enumerate(self.sequence):
            grip_icon = "✋" if step['gripper'] == 'open' else ("✊" if step['gripper'] == 'close' else "➖")
            display_text = f"{i+1}. {step['name']} [{grip_icon}] ({step['delay']}s)"
            self.seq_listbox.insert(tk.END, display_text)

    # --- Playback Logic ---

    def run_sequence(self):
        if not self.sequence:
            messagebox.showinfo("Empty", "Sequence is empty. Add points first.")
            return
            
        self.is_running = True
        self.btn_run.config(state="disabled")
        self.btn_stop.config(state="normal")
        self._start_thread(self._playback_thread)

    def stop_sequence(self):
        self.is_running = False
        self.gui_queue.put(("STATUS", "Status: Stopping after current move...", "orange"))

    def _playback_thread(self):
        self.gui_queue.put(("STATUS", "Status: Sequence Started", "green"))
        
        # Force Enable Torque just in case user forgot
        self.toggle_torque(True)
        time.sleep(0.5)

        for i, step in enumerate(self.sequence):
            if not self.is_running:
                break
                
            # Highlight current step in listbox
            self.root.after(0, lambda idx=i: [self.seq_listbox.selection_clear(0, tk.END), self.seq_listbox.selection_set(idx)])
            
            self.gui_queue.put(("STATUS", f"Executing: {step['name']}", "blue"))
            
            try:
                # 1. Handle Gripper
                if step['gripper'] == 'open':
                    open_gripper()
                    time.sleep(0.5)
                elif step['gripper'] == 'close':
                    close_gripper()
                    time.sleep(0.5)

                # 2. Move Arm
                moveArm(angles=step['angles'], speed=300)

                # 3. Wait/Delay before next step
                elapsed = 0
                while elapsed < step['delay']:
                    if not self.is_running:
                        break
                    time.sleep(0.1)
                    elapsed += 0.1
                    
            except Exception as e:
                self.gui_queue.put(("STATUS", f"Error at {step['name']}", "red"))
                print(f"Sequence Error: {e}")
                break

        if self.is_running:
            self.gui_queue.put(("STATUS", "Status: Sequence Finished Successfully", "green"))
        else:
            self.gui_queue.put(("STATUS", "Status: Sequence Stopped", "orange"))
            
        self.gui_queue.put(("PLAYBACK_DONE", "", ""))

    # --- File I/O Logic ---

    def save_to_file(self):
        if not self.library and not self.sequence:
            messagebox.showinfo("Info", "Nothing to save.")
            return
            
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json")],
            title="Save Teaching Sequence"
        )
        if not filepath: return
        
        data = {
            "library": self.library,
            "sequence": self.sequence
        }
        
        try:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=4)
            self.gui_queue.put(("STATUS", "Status: File Saved", "green"))
        except Exception as e:
            messagebox.showerror("Save Error", str(e))

    def load_from_file(self):
        filepath = filedialog.askopenfilename(
            filetypes=[("JSON Files", "*.json")],
            title="Load Teaching Sequence"
        )
        if not filepath: return
        
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
                
            self.library = data.get("library", {})
            self.sequence = data.get("sequence", [])
            
            self._update_lib_listbox()
            self._update_seq_listbox()
            self.gui_queue.put(("STATUS", "Status: File Loaded", "green"))
        except Exception as e:
            messagebox.showerror("Load Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = RobotTeachGUI(root)
    root.mainloop()