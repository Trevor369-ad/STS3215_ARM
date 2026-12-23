# import time
# import threading
# import tkinter as tk
# from tkinter import messagebox

# # Import your custom modules
# from STS_driver import move, set_torque, set_mode, get_status, get_joint_angles, get_individual_motor_statuses, moveArm, set_gripper
# from inverse_kinematics import calculate_joint_angles, verify, plot_Arm, static_plot_Arm

# # --- Robot Control Functions ---

# def open_gripper():
#     set_gripper(90)

# def close_gripper():
#     set_gripper(20)  

# # --- GUI Class ---

# class RobotArmGUI:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("Robot Arm Controller")
#         self.root.geometry("380x600")
#         self.root.resizable(False, False)

#         # Plot Tracking Variables
#         self.tracking = False
#         self.start_time = 0

#         # Main frame
#         self.main_frame = tk.Frame(root, padx=20, pady=20)
#         self.main_frame.pack(expand=True, fill="both")

#         # Title Label
#         tk.Label(self.main_frame, text="Target Position (XYZ)", font=("Arial", 14, "bold")).pack(pady=(0, 10))

#         # --- Coordinates Input Frame ---
#         self.coord_frame = tk.Frame(self.main_frame)
#         self.coord_frame.pack(pady=5)

#         tk.Label(self.coord_frame, text="X:").grid(row=0, column=0, padx=5, pady=5)
#         self.entry_x = tk.Entry(self.coord_frame, width=10)
#         self.entry_x.grid(row=0, column=1, padx=5, pady=5)
#         self.entry_x.insert(0, "174") 

#         tk.Label(self.coord_frame, text="Y:").grid(row=1, column=0, padx=5, pady=5)
#         self.entry_y = tk.Entry(self.coord_frame, width=10)
#         self.entry_y.grid(row=1, column=1, padx=5, pady=5)
#         self.entry_y.insert(0, "93") 

#         tk.Label(self.coord_frame, text="Z:").grid(row=2, column=0, padx=5, pady=5)
#         self.entry_z = tk.Entry(self.coord_frame, width=10)
#         self.entry_z.grid(row=2, column=1, padx=5, pady=5)
#         self.entry_z.insert(0, "60") 

#         # --- Tracking Checkbox ---
#         self.track_var = tk.BooleanVar(value=True)
#         self.chk_track = tk.Checkbutton(self.main_frame, text="Live Track 3D Plot while moving", variable=self.track_var)
#         self.chk_track.pack(pady=5)

#         # --- Action Buttons ---
#         self.btn_move = tk.Button(self.main_frame, text="Move to Target", bg="lightblue", font=("Arial", 10, "bold"), command=self.move_arm)
#         self.btn_move.pack(pady=5, fill="x")

#         self.btn_static = tk.Button(self.main_frame, text="Show Static Plot Only", command=self.show_static_plot)
#         self.btn_static.pack(pady=5, fill="x")

#         self.btn_home = tk.Button(self.main_frame, text="Home Arm (Z-lift first)", bg="#FFFACD", font=("Arial", 10, "bold"), command=self.home_arm)
#         self.btn_home.pack(pady=5, fill="x")

#         # Divider
#         tk.Frame(self.main_frame, height=2, bd=1, relief="sunken").pack(fill="x", pady=10)

#         # --- Gripper Control Frame ---
#         tk.Label(self.main_frame, text="Gripper Controls", font=("Arial", 12, "bold")).pack(pady=(0, 5))
        
#         self.grip_frame = tk.Frame(self.main_frame)
#         self.grip_frame.pack(pady=5)

#         self.btn_open = tk.Button(self.grip_frame, text="Open Gripper", bg="#90EE90", width=12, command=self.open_grip)
#         self.btn_open.grid(row=0, column=0, padx=10)

#         self.btn_close = tk.Button(self.grip_frame, text="Close Gripper", bg="#FFB6C1", width=12, command=self.close_grip)
#         self.btn_close.grid(row=0, column=1, padx=10)

#         # Divider
#         tk.Frame(self.main_frame, height=2, bd=1, relief="sunken").pack(fill="x", pady=10)

#         # --- Torque Control Frame ---
#         tk.Label(self.main_frame, text="Motor Power (Torque)", font=("Arial", 12, "bold")).pack(pady=(0, 5))
        
#         self.torque_frame = tk.Frame(self.main_frame)
#         self.torque_frame.pack(pady=5)

#         self.btn_en_torque = tk.Button(self.torque_frame, text="Enable All", bg="#d3e0dc", width=12, command=lambda: self.toggle_torque(True))
#         self.btn_en_torque.grid(row=0, column=0, padx=10)

#         self.btn_dis_torque = tk.Button(self.torque_frame, text="Disable All", bg="#f8d5d5", width=12, command=lambda: self.toggle_torque(False))
#         self.btn_dis_torque.grid(row=0, column=1, padx=10)

#         # --- Status Label ---
#         self.status_label = tk.Label(self.main_frame, text="Status: Ready", fg="gray")
#         self.status_label.pack(side="bottom", pady=10)


#     # --- Arm Movement Logic ---

#     def move_arm(self):
#         try:
#             x = float(self.entry_x.get())
#             y = float(self.entry_y.get())
#             z = float(self.entry_z.get())
#             target_position = [x, y, z]
            
#             self.status_label.config(text=f"Status: Moving to {target_position}...", fg="blue")
            
#             threading.Thread(target=self._move_thread, args=(target_position,), daemon=True).start()
#         except ValueError:
#             messagebox.showerror("Input Error", "Please enter valid numerical values for X, Y, and Z.")

#     def _move_thread(self, target_position):
#         try:
#             initial_joint_angles = get_joint_angles()
#             joint_angles_degrees, joint_angles_radians, arm_angles = calculate_joint_angles(
#                 target_position=target_position, 
#                 joint_angles=initial_joint_angles
#             )
            
#             if self.track_var.get():
#                 self.root.after(0, self.start_tracking, target_position, joint_angles_degrees)
#                 time.sleep(0.5) 
            
#             moveArm(angles=arm_angles, speed=300)
            
#             if not self.track_var.get():
#                 self.root.after(0, lambda: self.status_label.config(text="Status: Move Complete", fg="green"))
            
#         except Exception as e:
#             self.root.after(0, lambda: self.status_label.config(text="Status: Error during move", fg="red"))
#             print(f"Move Error: {e}")

#     # --- Homing Logic ---

#     def home_arm(self):
#         try:
#             # We grab current X and Y from input to lift straight up before homing
#             x = float(self.entry_x.get())
#             y = float(self.entry_y.get())
#             target_position = [x, y]
            
#             self.status_label.config(text="Status: Homing Arm...", fg="blue")
#             threading.Thread(target=self._home_thread, args=(target_position,), daemon=True).start()
#         except ValueError:
#             messagebox.showerror("Input Error", "Please ensure X and Y are valid numbers for vertical lift.")

#     def _home_thread(self, target_position):
#         try:
#             initial_joint_angles = get_joint_angles()
            
#             # 1. Lift Z first
#             z = 200
#             safe_target = [target_position[0], target_position[1], z]
#             self.root.after(0, lambda: self.status_label.config(text="Status: Homing (Lifting Z)...", fg="blue"))
#             _, _, arm_angles = calculate_joint_angles(target_position=safe_target, joint_angles=initial_joint_angles)
#             moveArm(angles=arm_angles, speed=300)

#             time.sleep(2)

#             # 2. Move to home position
#             self.root.after(0, lambda: self.status_label.config(text="Status: Homing (Moving to Zero)...", fg="blue"))
#             moveArm(angles=[0.0, 156.3, 9.53, 9.71, 0], speed=300) 
            
#             self.root.after(0, lambda: self.status_label.config(text="Status: Arm Homed Successfully", fg="green"))
#         except Exception as e:
#             print(f"Error during homing: {e}")
#             self.root.after(0, lambda: self.status_label.config(text="Status: Error during homing", fg="red"))

#     # --- Live Tracking Logic ---
    
#     def start_tracking(self, target_position, joint_angles_degrees):
#         self.tracking = True
#         self.start_time = time.time()
#         self.target_position = target_position
#         self.joint_angles_degrees = joint_angles_degrees
#         self.update_plot_loop()

#     def update_plot_loop(self):
#         if not self.tracking:
#             return
            
#         try:
#             current_angles = get_joint_angles()
#             plot_Arm(current_angles, target_position=self.target_position)
            
#             if time.time() - self.start_time > 10:
#                 self.tracking = False
#                 flg = verify(joint_angles=self.joint_angles_degrees, target_position=self.target_position)
#                 if flg:
#                     print("Arm is in the correct position.")
#                 self.status_label.config(text="Status: Move & Tracking Complete", fg="green")
#                 return
                
#             self.root.after(50, self.update_plot_loop)
#         except Exception as e:
#             print(f"Plotting error: {e}")
#             self.tracking = False

#     def show_static_plot(self):
#         try:
#             x = float(self.entry_x.get())
#             y = float(self.entry_y.get())
#             z = float(self.entry_z.get())
#             target_position = [x, y, z]
            
#             current_angles = get_joint_angles()
#             self.status_label.config(text="Status: Generating Static Plot...", fg="blue")
#             static_plot_Arm(joint_angles_degrees=current_angles, target_position=target_position)
#             self.status_label.config(text="Status: Static Plot Generated", fg="green")
#         except Exception as e:
#             messagebox.showerror("Plot Error", f"Could not generate plot: {e}")

#     # --- Gripper Logic ---

#     def open_grip(self):
#         try:
#             self.status_label.config(text="Status: Opening Gripper...", fg="blue")
#             threading.Thread(target=open_gripper, daemon=True).start()
#             self.status_label.config(text="Status: Gripper Opened", fg="green")
#         except Exception as e:
#             self.status_label.config(text="Status: Gripper Error", fg="red")

#     def close_grip(self):
#         try:
#             self.status_label.config(text="Status: Closing Gripper...", fg="blue")
#             threading.Thread(target=close_gripper, daemon=True).start()
#             self.status_label.config(text="Status: Gripper Closed", fg="green")
#         except Exception as e:
#             self.status_label.config(text="Status: Gripper Error", fg="red")

#     # --- Torque Logic ---

#     def toggle_torque(self, enable):
#         state = "Enabling" if enable else "Disabling"
#         self.status_label.config(text=f"Status: {state} Torque...", fg="blue")
#         threading.Thread(target=self._torque_thread, args=(enable,), daemon=True).start()

#     def _torque_thread(self, enable):
#         try:
#             # According to your moveArm function, the relevant IDs are 0, 1, 3, 4, 5
#             motor_ids = [0, 1, 3, 4, 5]
#             for motor_id in motor_ids:
#                 set_torque(motor_id, enable)
            
#             state = "Enabled" if enable else "Disabled"
#             self.root.after(0, lambda: self.status_label.config(text=f"Status: Torque {state}", fg="green"))
#         except Exception as e:
#             self.root.after(0, lambda: self.status_label.config(text="Status: Torque Error", fg="red"))
#             print(f"Torque Error: {e}")


# if __name__ == "__main__":
#     try:
#         print(f"Current joint angles: {get_joint_angles()}")
#         print(get_individual_motor_statuses())
#     except Exception as e:
#         print(f"Could not read initial statuses: {e}")

#     # Start the GUI
#     root = tk.Tk()
#     app = RobotArmGUI(root)
#     root.mainloop()




# import time
# import threading
# import tkinter as tk
# from tkinter import messagebox

# # Import your custom modules
# from STS_driver import move, set_torque, set_mode, get_status, get_joint_angles, get_individual_motor_statuses, moveArm, set_gripper
# from inverse_kinematics import calculate_joint_angles, verify, plot_Arm, static_plot_Arm

# # --- Robot Control Functions ---

# def open_gripper():
#    set_gripper(90)

# def close_gripper():
#    set_gripper(20)  

# # --- GUI Class ---

# class RobotArmGUI:
#    def __init__(self, root):
#        self.root = root
#        self.root.title("Robot Arm Controller")
#        self.root.geometry("380x680")
#        self.root.resizable(False, False)

#        # Tracking Variables
#        self.tracking = False
#        self.start_time = 0
        
#        # Free-Move Tracking Variables
#        self.free_tracking = False
#        self.latest_angles = None

#        # Main frame
#        self.main_frame = tk.Frame(root, padx=20, pady=10)
#        self.main_frame.pack(expand=True, fill="both")

#        # Title Label
#        tk.Label(self.main_frame, text="Target Position (XYZ)", font=("Arial", 14, "bold")).pack(pady=(0, 5))

#        # --- Coordinates Input Frame ---
#        self.coord_frame = tk.Frame(self.main_frame)
#        self.coord_frame.pack(pady=5)

#        tk.Label(self.coord_frame, text="X:").grid(row=0, column=0, padx=5, pady=5)
#        self.entry_x = tk.Entry(self.coord_frame, width=10)
#        self.entry_x.grid(row=0, column=1, padx=5, pady=5)
#        self.entry_x.insert(0, "174") 

#        tk.Label(self.coord_frame, text="Y:").grid(row=1, column=0, padx=5, pady=5)
#        self.entry_y = tk.Entry(self.coord_frame, width=10)
#        self.entry_y.grid(row=1, column=1, padx=5, pady=5)
#        self.entry_y.insert(0, "93") 

#        tk.Label(self.coord_frame, text="Z:").grid(row=2, column=0, padx=5, pady=5)
#        self.entry_z = tk.Entry(self.coord_frame, width=10)
#        self.entry_z.grid(row=2, column=1, padx=5, pady=5)
#        self.entry_z.insert(0, "60") 

#        # --- Tracking Checkbox ---
#        self.track_var = tk.BooleanVar(value=True)
#        self.chk_track = tk.Checkbutton(self.main_frame, text="Live Track 3D Plot during Auto-Move", variable=self.track_var)
#        self.chk_track.pack(pady=2)

#        # --- Action Buttons ---
#        self.btn_move = tk.Button(self.main_frame, text="Move to Target", bg="lightblue", font=("Arial", 10, "bold"), command=self.move_arm)
#        self.btn_move.pack(pady=5, fill="x")

#        self.btn_home = tk.Button(self.main_frame, text="Home Arm (Z-lift first)", bg="#FFFACD", font=("Arial", 10, "bold"), command=self.home_arm)
#        self.btn_home.pack(pady=5, fill="x")

#        # Divider
#        tk.Frame(self.main_frame, height=2, bd=1, relief="sunken").pack(fill="x", pady=5)

#        # --- Plotting & Free Move Frame ---
#        tk.Label(self.main_frame, text="Plotting & Free Move", font=("Arial", 12, "bold")).pack(pady=(0, 5))
        
#        self.btn_static = tk.Button(self.main_frame, text="Show Static Plot Only", command=self.show_static_plot)
#        self.btn_static.pack(pady=2, fill="x")

#        self.btn_free_track = tk.Button(self.main_frame, text="Start Free-Move Tracking", bg="#e6e6fa", font=("Arial", 10, "bold"), command=self.toggle_free_tracking)
#        self.btn_free_track.pack(pady=5, fill="x")

#        # Divider
#        tk.Frame(self.main_frame, height=2, bd=1, relief="sunken").pack(fill="x", pady=5)

#        # --- Gripper Control Frame ---
#        tk.Label(self.main_frame, text="Gripper Controls", font=("Arial", 12, "bold")).pack(pady=(0, 5))
        
#        self.grip_frame = tk.Frame(self.main_frame)
#        self.grip_frame.pack(pady=2)

#        self.btn_open = tk.Button(self.grip_frame, text="Open Gripper", bg="#90EE90", width=12, command=self.open_grip)
#        self.btn_open.grid(row=0, column=0, padx=10)

#        self.btn_close = tk.Button(self.grip_frame, text="Close Gripper", bg="#FFB6C1", width=12, command=self.close_grip)
#        self.btn_close.grid(row=0, column=1, padx=10)

#        # Divider
#        tk.Frame(self.main_frame, height=2, bd=1, relief="sunken").pack(fill="x", pady=5)

#        # --- Torque Control Frame ---
#        tk.Label(self.main_frame, text="Motor Power (Torque)", font=("Arial", 12, "bold")).pack(pady=(0, 5))
        
#        self.torque_frame = tk.Frame(self.main_frame)
#        self.torque_frame.pack(pady=2)

#        self.btn_en_torque = tk.Button(self.torque_frame, text="Enable All", bg="#d3e0dc", width=12, command=lambda: self.toggle_torque(True))
#        self.btn_en_torque.grid(row=0, column=0, padx=10)

#        self.btn_dis_torque = tk.Button(self.torque_frame, text="Disable All", bg="#f8d5d5", width=12, command=lambda: self.toggle_torque(False))
#        self.btn_dis_torque.grid(row=0, column=1, padx=10)

#        # --- Status Label ---
#        self.status_label = tk.Label(self.main_frame, text="Status: Ready", fg="gray")
#        self.status_label.pack(side="bottom", pady=5)


#    # --- Arm Movement Logic ---

#    def move_arm(self):
#        try:
#            x = float(self.entry_x.get())
#            y = float(self.entry_y.get())
#            z = float(self.entry_z.get())
#            target_position = [x, y, z]
            
#            self.status_label.config(text=f"Status: Moving to {target_position}...", fg="blue")
#            threading.Thread(target=self._move_thread, args=(target_position,), daemon=True).start()
#        except ValueError:
#            messagebox.showerror("Input Error", "Please enter valid numerical values for X, Y, and Z.")

#    def _move_thread(self, target_position):
#        try:
#            initial_joint_angles = get_joint_angles()
#            joint_angles_degrees, joint_angles_radians, arm_angles = calculate_joint_angles(
#                target_position=target_position, 
#                joint_angles=initial_joint_angles
#            )
            
#            if self.track_var.get() and not self.free_tracking:
#                self.root.after(0, self.start_tracking, target_position, joint_angles_degrees)
#                time.sleep(0.5) 
            
#            moveArm(angles=arm_angles, speed=300)
            
#            if not self.track_var.get():
#                self.root.after(0, lambda: self.status_label.config(text="Status: Move Complete", fg="green"))
            
#        except Exception as e:
#            self.root.after(0, lambda: self.status_label.config(text="Status: Error during move", fg="red"))
#            print(f"Move Error: {e}")

#    # --- Homing Logic ---

#    def home_arm(self):
#        try:
#            x = float(self.entry_x.get())
#            y = float(self.entry_y.get())
#            target_position = [x, y]
            
#            self.status_label.config(text="Status: Homing Arm...", fg="blue")
#            threading.Thread(target=self._home_thread, args=(target_position,), daemon=True).start()
#        except ValueError:
#            messagebox.showerror("Input Error", "Please ensure X and Y are valid numbers for vertical lift.")

#    def _home_thread(self, target_position):
#        try:
#            initial_joint_angles = get_joint_angles()
#            z = 200
#            safe_target = [target_position[0], target_position[1], z]
#            self.root.after(0, lambda: self.status_label.config(text="Status: Homing (Lifting Z)...", fg="blue"))
#            _, _, arm_angles = calculate_joint_angles(target_position=safe_target, joint_angles=initial_joint_angles)
#            moveArm(angles=arm_angles, speed=300)

#            time.sleep(2)
#            self.root.after(0, lambda: self.status_label.config(text="Status: Homing (Moving to Zero)...", fg="blue"))
#            moveArm(angles=[0.0, 156.3, 9.53, 9.71, 0], speed=300) 
#            self.root.after(0, lambda: self.status_label.config(text="Status: Arm Homed Successfully", fg="green"))
#        except Exception as e:
#            print(f"Error during homing: {e}")
#            self.root.after(0, lambda: self.status_label.config(text="Status: Error during homing", fg="red"))

#    # --- Standard Live Tracking (Auto-Move) ---
    
#    def start_tracking(self, target_position, joint_angles_degrees):
#        self.tracking = True
#        self.start_time = time.time()
#        self.target_position = target_position
#        self.joint_angles_degrees = joint_angles_degrees
#        self.update_plot_loop()

#    def update_plot_loop(self):
#        if not self.tracking:
#            return
#        try:
#            current_angles = get_joint_angles()
#            plot_Arm(current_angles, target_position=self.target_position)
            
#            if time.time() - self.start_time > 10:
#                self.tracking = False
#                flg = verify(joint_angles=self.joint_angles_degrees, target_position=self.target_position)
#                if flg:
#                    print("Arm is in the correct position.")
#                self.status_label.config(text="Status: Move & Tracking Complete", fg="green")
#                return
#            self.root.after(50, self.update_plot_loop)
#        except Exception as e:
#            print(f"Plotting error: {e}")
#            self.tracking = False

#    def show_static_plot(self):
#        try:
#            x = float(self.entry_x.get())
#            y = float(self.entry_y.get())
#            z = float(self.entry_z.get())
#            target_position = [x, y, z]
            
#            current_angles = get_joint_angles()
#            self.status_label.config(text="Status: Generating Static Plot...", fg="blue")
#            static_plot_Arm(joint_angles_degrees=current_angles, target_position=target_position)
#            self.status_label.config(text="Status: Static Plot Generated", fg="green")
#        except Exception as e:
#            messagebox.showerror("Plot Error", f"Could not generate plot: {e}")


#    # --- Free Move Tracking (Torque Disabled) ---

#    def toggle_free_tracking(self):
#        if not self.free_tracking:
#            # Turn ON Free Tracking
#            self.free_tracking = True
#            self.btn_free_track.config(text="Stop Free-Move Tracking", bg="#f8d5d5")
#            self.status_label.config(text="Status: Free-Move Tracking Active...", fg="blue")
            
#            try:
#                x = float(self.entry_x.get())
#                y = float(self.entry_y.get())
#                z = float(self.entry_z.get())
#                self.free_target = [x, y, z]
#            except:
#                self.free_target = [174, 93, 60] # Default fallback

#            # Start fetching thread to prevent network delay from freezing GUI
#            threading.Thread(target=self._fetch_angles_loop, daemon=True).start()
            
#            # Start GUI loop to render the fetched angles
#            self.root.after(100, self._render_plot_loop)
#        else:
#            # Turn OFF Free Tracking
#            self.free_tracking = False
#            self.btn_free_track.config(text="Start Free-Move Tracking", bg="#e6e6fa")
#            self.status_label.config(text="Status: Free-Move Tracking Stopped", fg="green")

#    def _fetch_angles_loop(self):
#        """ Runs in background to constantly pull data over Wi-Fi """
#        while self.free_tracking:
#            try:
#                angles = get_joint_angles()
#                self.latest_angles = angles
#            except Exception as e:
#                print(f"Wi-Fi fetch error: {e}")
#            time.sleep(0.1) # 10 times a second to not overload the ESP32

#    def _render_plot_loop(self):
#        """ Runs on GUI thread to draw the 3D plot """
#        if not self.free_tracking:
#            return
            
#        try:
#            if self.latest_angles:
#                plot_Arm(self.latest_angles, target_position=self.free_target)
#        except Exception as e:
#            print(f"Plot render error: {e}")
            
#        self.root.after(100, self._render_plot_loop) # repeat every 100ms


#    # --- Gripper Logic ---

#    def open_grip(self):
#        try:
#            self.status_label.config(text="Status: Opening Gripper...", fg="blue")
#            threading.Thread(target=open_gripper, daemon=True).start()
#            self.status_label.config(text="Status: Gripper Opened", fg="green")
#        except Exception as e:
#            self.status_label.config(text="Status: Gripper Error", fg="red")

#    def close_grip(self):
#        try:
#            self.status_label.config(text="Status: Closing Gripper...", fg="blue")
#            threading.Thread(target=close_gripper, daemon=True).start()
#            self.status_label.config(text="Status: Gripper Closed", fg="green")
#        except Exception as e:
#            self.status_label.config(text="Status: Gripper Error", fg="red")

#    # --- Torque Logic ---

#    def toggle_torque(self, enable):
#        state = "Enabling" if enable else "Disabling"
#        self.status_label.config(text=f"Status: {state} Torque...", fg="blue")
#        threading.Thread(target=self._torque_thread, args=(enable,), daemon=True).start()

#    def _torque_thread(self, enable):
#        try:
#            motor_ids = [0, 1, 3, 4, 5]
#            for motor_id in motor_ids:
#                set_torque(motor_id, enable)
            
#            state = "Enabled" if enable else "Disabled"
#            self.root.after(0, lambda: self.status_label.config(text=f"Status: Torque {state}", fg="green"))
#        except Exception as e:
#            self.root.after(0, lambda: self.status_label.config(text="Status: Torque Error", fg="red"))
#            print(f"Torque Error: {e}")


# if __name__ == "__main__":
#    try:
#        print(f"Current joint angles: {get_joint_angles()}")
#    except Exception as e:
#        print(f"Could not read initial statuses: {e}")

#    # Start the GUI
#    root = tk.Tk()
#    app = RobotArmGUI(root)
#    root.mainloop()

import time
import threading
import queue
import tkinter as tk
from tkinter import messagebox

# Import your custom modules
from STS_driver import move, set_torque, set_mode, get_status, get_joint_angles, get_individual_motor_statuses, moveArm, set_gripper
from inverse_kinematics import calculate_joint_angles, verify, plot_Arm, static_plot_Arm

# --- Robot Control Functions ---

def open_gripper():
    set_gripper(90)

def close_gripper():
    set_gripper(20)  

# --- GUI Class ---

class RobotArmGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Robot Arm Controller")
        self.root.geometry("380x680")
        self.root.resizable(False, False)

        # Thread-Safe Queue for UI Updates
        self.gui_queue = queue.Queue()

        # Tracking Variables
        self.tracking = False
        self.start_time = 0
        
        # Free-Move Tracking Variables
        self.free_tracking = False
        self.is_fetching = False
        self.latest_angles = None

        # Main frame
        self.main_frame = tk.Frame(root, padx=20, pady=10)
        self.main_frame.pack(expand=True, fill="both")

        # Title Label
        tk.Label(self.main_frame, text="Target Position (XYZ)", font=("Arial", 14, "bold")).pack(pady=(0, 5))

        # --- Coordinates Input Frame ---
        self.coord_frame = tk.Frame(self.main_frame)
        self.coord_frame.pack(pady=5)

        tk.Label(self.coord_frame, text="X:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_x = tk.Entry(self.coord_frame, width=10)
        self.entry_x.grid(row=0, column=1, padx=5, pady=5)
        self.entry_x.insert(0, "174") 

        tk.Label(self.coord_frame, text="Y:").grid(row=1, column=0, padx=5, pady=5)
        self.entry_y = tk.Entry(self.coord_frame, width=10)
        self.entry_y.grid(row=1, column=1, padx=5, pady=5)
        self.entry_y.insert(0, "93") 

        tk.Label(self.coord_frame, text="Z:").grid(row=2, column=0, padx=5, pady=5)
        self.entry_z = tk.Entry(self.coord_frame, width=10)
        self.entry_z.grid(row=2, column=1, padx=5, pady=5)
        self.entry_z.insert(0, "60") 

        # --- Tracking Checkbox ---
        self.track_var = tk.BooleanVar(value=True)
        self.chk_track = tk.Checkbutton(self.main_frame, text="Live Track 3D Plot during Auto-Move", variable=self.track_var)
        self.chk_track.pack(pady=2)

        # --- Action Buttons ---
        self.btn_move = tk.Button(self.main_frame, text="Move to Target", bg="lightblue", font=("Arial", 10, "bold"), command=self.move_arm)
        self.btn_move.pack(pady=5, fill="x")

        self.btn_home = tk.Button(self.main_frame, text="Home Arm (Z-lift first)", bg="#FFFACD", font=("Arial", 10, "bold"), command=self.home_arm)
        self.btn_home.pack(pady=5, fill="x")

        # Divider
        tk.Frame(self.main_frame, height=2, bd=1, relief="sunken").pack(fill="x", pady=5)

        # --- Plotting & Free Move Frame ---
        tk.Label(self.main_frame, text="Plotting & Free Move", font=("Arial", 12, "bold")).pack(pady=(0, 5))
        
        self.btn_static = tk.Button(self.main_frame, text="Show Static Plot Only", command=self.show_static_plot)
        self.btn_static.pack(pady=2, fill="x")

        self.btn_free_track = tk.Button(self.main_frame, text="Start Free-Move Tracking", bg="#e6e6fa", font=("Arial", 10, "bold"), command=self.toggle_free_tracking)
        self.btn_free_track.pack(pady=5, fill="x")

        # Divider
        tk.Frame(self.main_frame, height=2, bd=1, relief="sunken").pack(fill="x", pady=5)

        # --- Gripper Control Frame ---
        tk.Label(self.main_frame, text="Gripper Controls", font=("Arial", 12, "bold")).pack(pady=(0, 5))
        
        self.grip_frame = tk.Frame(self.main_frame)
        self.grip_frame.pack(pady=2)

        self.btn_open = tk.Button(self.grip_frame, text="Open Gripper", bg="#90EE90", width=12, command=lambda: self._start_thread(self._grip_thread, "open"))
        self.btn_open.grid(row=0, column=0, padx=10)

        self.btn_close = tk.Button(self.grip_frame, text="Close Gripper", bg="#FFB6C1", width=12, command=lambda: self._start_thread(self._grip_thread, "close"))
        self.btn_close.grid(row=0, column=1, padx=10)

        # Divider
        tk.Frame(self.main_frame, height=2, bd=1, relief="sunken").pack(fill="x", pady=5)

        # --- Torque Control Frame ---
        tk.Label(self.main_frame, text="Motor Power (Torque)", font=("Arial", 12, "bold")).pack(pady=(0, 5))
        
        self.torque_frame = tk.Frame(self.main_frame)
        self.torque_frame.pack(pady=2)

        self.btn_en_torque = tk.Button(self.torque_frame, text="Enable All", bg="#d3e0dc", width=12, command=lambda: self.toggle_torque(True))
        self.btn_en_torque.grid(row=0, column=0, padx=10)

        self.btn_dis_torque = tk.Button(self.torque_frame, text="Disable All", bg="#f8d5d5", width=12, command=lambda: self.toggle_torque(False))
        self.btn_dis_torque.grid(row=0, column=1, padx=10)

        # --- Status Label ---
        self.status_label = tk.Label(self.main_frame, text="Status: Ready", fg="gray")
        self.status_label.pack(side="bottom", pady=5)
        
        # Start the Queue processor loop
        self.root.after(100, self.process_queue)


    # --- GUI Main Thread Loop ---

    def process_queue(self):
        """ Checks for messages from background threads safely """
        while not self.gui_queue.empty():
            msg = self.gui_queue.get()
            
            if msg[0] == "STATUS":
                self.status_label.config(text=msg[1], fg=msg[2])
                
            elif msg[0] == "START_TRACKING":
                self.start_tracking(msg[1], msg[2])
                
        self.root.after(100, self.process_queue)

    def _start_thread(self, target_func, *args):
        """ Helper to launch threads safely """
        threading.Thread(target=target_func, args=args, daemon=True).start()


    # --- Arm Movement Logic ---

    def move_arm(self):
        try:
            x = float(self.entry_x.get())
            y = float(self.entry_y.get())
            z = float(self.entry_z.get())
            target_position = [x, y, z]
            
            self.status_label.config(text=f"Status: Moving to {target_position}...", fg="blue")
            self._start_thread(self._move_thread, target_position)
        except ValueError:
            messagebox.showerror("Input Error", "Please enter valid numerical values for X, Y, and Z.")

    def _move_thread(self, target_position):
        try:
            # Get initial angles
            initial_joint_angles = get_joint_angles()
            
            # --- FIX FOR "x0 is infeasible" ---
            try:
                joint_angles_degrees, joint_angles_radians, arm_angles = calculate_joint_angles(
                    target_position=target_position, 
                    joint_angles=initial_joint_angles
                )
            except Exception as ik_error:
                if "infeasible" in str(ik_error).lower() or "bounds" in str(ik_error).lower():
                    print("IK Error with actual position. Falling back to neutral starting guess...")
                    # If arm is physically twisted out of math bounds, force a safe starting guess
                    safe_initial_angles = (0.0, 90.0, 90.0, 0.0, 0.0, 0.0, 0.0, 0.0)
                    joint_angles_degrees, joint_angles_radians, arm_angles = calculate_joint_angles(
                        target_position=target_position, 
                        joint_angles=safe_initial_angles
                    )
                else:
                    raise ik_error # If it's a different error, raise it normally
            
            # Message main thread to start plotting
            if self.track_var.get() and not self.free_tracking:
                self.gui_queue.put(("START_TRACKING", target_position, joint_angles_degrees))
                time.sleep(0.5) 
            
            # Move physically
            moveArm(angles=arm_angles, speed=300)
            
            if not self.track_var.get():
                self.gui_queue.put(("STATUS", "Status: Move Complete", "green"))
            
        except Exception as e:
            self.gui_queue.put(("STATUS", "Status: Error during move (Check console)", "red"))
            print(f"Move Error: {e}")


    # --- Homing Logic ---

    def home_arm(self):
        try:
            x = float(self.entry_x.get())
            y = float(self.entry_y.get())
            self.status_label.config(text="Status: Homing Arm...", fg="blue")
            self._start_thread(self._home_thread, [x, y])
        except ValueError:
            messagebox.showerror("Input Error", "Please ensure X and Y are valid numbers.")

    def _home_thread(self, target_position):
        try:
            initial_joint_angles = get_joint_angles()
            z = 200
            safe_target = [target_position[0], target_position[1], z]
            
            self.gui_queue.put(("STATUS", "Status: Homing (Lifting Z)...", "blue"))
            
            # Use same fallback logic here for safety
            try:
                _, _, arm_angles = calculate_joint_angles(target_position=safe_target, joint_angles=initial_joint_angles)
            except:
                safe_initial_angles = (0.0, 90.0, 90.0, 0.0, 0.0, 0.0, 0.0, 0.0)
                _, _, arm_angles = calculate_joint_angles(target_position=safe_target, joint_angles=safe_initial_angles)
                
            moveArm(angles=arm_angles, speed=300)

            time.sleep(2)
            self.gui_queue.put(("STATUS", "Status: Homing (Moving to Zero)...", "blue"))
            moveArm(angles=[0.0, 156.3, 9.53, 9.71, 0], speed=300) 
            
            self.gui_queue.put(("STATUS", "Status: Arm Homed Successfully", "green"))
        except Exception as e:
            print(f"Error during homing: {e}")
            self.gui_queue.put(("STATUS", "Status: Error during homing", "red"))


    # --- Background Wi-Fi Polling ---

    def _fetch_angles_loop(self):
        """ Runs in background thread to constantly pull data over Wi-Fi """
        while self.is_fetching:
            try:
                self.latest_angles = get_joint_angles()
            except:
                pass
            time.sleep(0.05) 


    # --- Standard Live Tracking (Auto-Move) ---
    
    def start_tracking(self, target_position, joint_angles_degrees):
        self.tracking = True
        self.start_time = time.time()
        self.target_position = target_position
        self.joint_angles_degrees = joint_angles_degrees
        
        if not self.is_fetching:
            self.is_fetching = True
            self._start_thread(self._fetch_angles_loop)
            
        self.update_plot_loop()

    def update_plot_loop(self):
        """ STRICTLY RUNS ON MAIN THREAD ONLY """
        if not self.tracking:
            return
            
        try:
            if self.latest_angles:
                plot_Arm(self.latest_angles, target_position=self.target_position)
            
            if time.time() - self.start_time > 10:
                self.tracking = False
                flg = verify(joint_angles=self.joint_angles_degrees, target_position=self.target_position)
                if flg:
                    print("Arm is in the correct position.")
                self.status_label.config(text="Status: Move & Tracking Complete", fg="green")
                
                # Turn off background Wi-Fi fetcher if free tracking isn't using it
                if not self.free_tracking:
                    self.is_fetching = False
                return
        except Exception as e:
            print(f"Plotting error: {e}")
            self.tracking = False
            
        self.root.after(100, self.update_plot_loop)


    # --- Free Move Tracking (Torque Disabled) ---

    def toggle_free_tracking(self):
        if not self.free_tracking:
            self.free_tracking = True
            self.btn_free_track.config(text="Stop Free-Move Tracking", bg="#f8d5d5")
            self.status_label.config(text="Status: Free-Move Tracking Active...", fg="blue")
            
            try:
                x = float(self.entry_x.get())
                y = float(self.entry_y.get())
                z = float(self.entry_z.get())
                self.free_target = [x, y, z]
            except:
                self.free_target = [174, 93, 60]

            if not self.is_fetching:
                self.is_fetching = True
                self._start_thread(self._fetch_angles_loop)
                
            self.root.after(100, self._render_free_plot_loop)
        else:
            self.free_tracking = False
            self.btn_free_track.config(text="Start Free-Move Tracking", bg="#e6e6fa")
            self.status_label.config(text="Status: Free-Move Tracking Stopped", fg="green")
            
            if not self.tracking:
                self.is_fetching = False

    def _render_free_plot_loop(self):
        """ STRICTLY RUNS ON MAIN THREAD ONLY """
        if not self.free_tracking:
            return
            
        try:
            if self.latest_angles:
                plot_Arm(self.latest_angles, target_position=self.free_target)
        except Exception as e:
            print(f"Plot render error: {e}")
            
        self.root.after(100, self._render_free_plot_loop)

    def show_static_plot(self):
        try:
            x = float(self.entry_x.get())
            y = float(self.entry_y.get())
            z = float(self.entry_z.get())
            self.status_label.config(text="Status: Generating Static Plot...", fg="blue")
            
            static_plot_Arm(joint_angles_degrees=get_joint_angles(), target_position=[x, y, z])
            self.status_label.config(text="Status: Static Plot Generated", fg="green")
        except Exception as e:
            messagebox.showerror("Plot Error", f"Could not generate plot: {e}")


    # --- Gripper Logic ---

    def _grip_thread(self, action):
        try:
            self.gui_queue.put(("STATUS", f"Status: {action.title()}ing Gripper...", "blue"))
            if action == "open":
                open_gripper()
                self.gui_queue.put(("STATUS", "Status: Gripper Opened", "green"))
            else:
                close_gripper()
                self.gui_queue.put(("STATUS", "Status: Gripper Closed", "green"))
        except Exception as e:
            self.gui_queue.put(("STATUS", "Status: Gripper Error", "red"))


    # --- Torque Logic ---

    def toggle_torque(self, enable):
        state = "Enabling" if enable else "Disabling"
        self.status_label.config(text=f"Status: {state} Torque...", fg="blue")
        self._start_thread(self._torque_thread, enable)

    def _torque_thread(self, enable):
        try:
            motor_ids = [0, 1, 3, 4, 5]
            for motor_id in motor_ids:
                set_torque(motor_id, enable)
            
            state = "Enabled" if enable else "Disabled"
            self.gui_queue.put(("STATUS", f"Status: Torque {state}", "green"))
        except Exception as e:
            self.gui_queue.put(("STATUS", "Status: Torque Error", "red"))
            print(f"Torque Error: {e}")


if __name__ == "__main__":
    # Start the GUI
    root = tk.Tk()
    app = RobotArmGUI(root)
    root.mainloop()