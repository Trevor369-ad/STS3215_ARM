import tkinter as tk
from tkinter import ttk, messagebox
import requests

# === CONFIGURATION ===
ESP_IP = "http://192.168.137.110"
TIMEOUT = 0.5

# ==========================================
# === NETWORK API HELPER FUNCTIONS         ===
# ==========================================

def send_request(endpoint, params={}):
    try:
        url = f"{ESP_IP}/{endpoint}"
        resp = requests.get(url, params=params, timeout=TIMEOUT)
        if resp.status_code == 200:
            return resp.json() if resp.headers.get('content-type', '').startswith('application/json') else resp.text
        else:
            print(f"[ERR] /{endpoint} failed with status {resp.status_code}")
            return None
    except Exception as e:
        print(f"[ERR] Connection issue on /{endpoint}: {e}")
        return None

def move_servo(servo_id, pos, speed=800, acc=50):
    send_request("move", {"id": servo_id, "pos": int(pos), "spd": speed, "acc": acc})

def set_torque(servo_id, enable):
    val = 1 if enable else 0
    send_request("torque", {"id": servo_id, "en": val})

def calibrate_zero(servo_id):
    res = send_request("calibrate", {"id": servo_id})
    return res is not None

def get_feedback(servo_id):
    return send_request("feedback", {"id": servo_id})


# ==========================================
# === TKINTER USER INTERFACE               ===
# ==========================================

class ArmSetupApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SO-ARM101 Motor Setup & Calibration")
        self.root.geometry("450x650")
        self.root.resizable(False, False)

        self.selected_id = tk.IntVar(value=1)
        self.torque_state = tk.BooleanVar(value=True)
        self.is_dragging_slider = False  # Track if user is manually moving the slider

        self.create_widgets()
        
        # Start telemetry loop
        self.update_telemetry()

    def create_widgets(self):
        title_lbl = tk.Label(self.root, text="SO-ARM101 Servo Manager", font=("Arial", 16, "bold"))
        title_lbl.pack(pady=10)

        # --- SELECTION FRAME ---
        sel_frame = ttk.LabelFrame(self.root, text="Target Servo Selection", padding=10)
        sel_frame.pack(fill="x", padx=15, pady=5)

        tk.Label(sel_frame, text="Servo ID:", font=("Arial", 11)).grid(row=0, column=0, padx=5, sticky="w")
        
        self.id_spinbox = ttk.Spinbox(sel_frame, from_=0, to=10, textvariable=self.selected_id, width=5, font=("Arial", 11))
        self.id_spinbox.grid(row=0, column=1, padx=5, sticky="w")

        self.torque_btn = tk.Button(sel_frame, text="Torque: ON", bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), command=self.toggle_torque)
        self.torque_btn.grid(row=0, column=2, padx=15)

        # --- TELEMETRY FRAME ---
        tel_frame = ttk.LabelFrame(self.root, text="Live Telemetry", padding=10)
        tel_frame.pack(fill="x", padx=15, pady=10)

        self.lbl_pos = tk.Label(tel_frame, text="Position: ---", font=("Arial", 11), anchor="w")
        self.lbl_pos.pack(fill="x", pady=2)
        
        self.lbl_volt = tk.Label(tel_frame, text="Voltage: --- V", font=("Arial", 11), anchor="w")
        self.lbl_volt.pack(fill="x", pady=2)
        
        self.lbl_temp = tk.Label(tel_frame, text="Temperature: --- °C", font=("Arial", 11), anchor="w")
        self.lbl_temp.pack(fill="x", pady=2)
        
        self.lbl_load = tk.Label(tel_frame, text="Load: ---", font=("Arial", 11), anchor="w")
        self.lbl_load.pack(fill="x", pady=2)

        # --- POSITION CONTROL FRAME ---
        ctrl_frame = ttk.LabelFrame(self.root, text="Position Control (0 - 4095)", padding=10)
        ctrl_frame.pack(fill="x", padx=15, pady=10)

        self.pos_slider = ttk.Scale(ctrl_frame, from_=0, to=4095, orient="horizontal")
        self.pos_slider.set(2047)
        self.pos_slider.pack(fill="x", pady=5)

        # Track when user clicks/drags the slider
        self.pos_slider.bind("<ButtonPress-1>", lambda e: setattr(self, 'is_dragging_slider', True))
        self.pos_slider.bind("<ButtonRelease-1>", self.on_slider_release)

        btn_box = tk.Frame(ctrl_frame)
        btn_box.pack(fill="x", pady=5)

        tk.Button(btn_box, text="Min (0)", width=10, command=lambda: self.set_slider(0)).pack(side="left", padx=5)
        tk.Button(btn_box, text="Middle (2047)", width=12, command=lambda: self.set_slider(2047)).pack(side="left", padx=5)
        tk.Button(btn_box, text="Max (4095)", width=10, command=lambda: self.set_slider(4095)).pack(side="right", padx=5)

        # --- CALIBRATION FRAME ---
        cal_frame = ttk.LabelFrame(self.root, text="EEPROM Calibration", padding=10)
        cal_frame.pack(fill="x", padx=15, pady=10)

        cal_btn = tk.Button(cal_frame, text="Set Current Position as Zero (EEPROM)", bg="#FF9800", fg="white", font=("Arial", 10, "bold"), command=self.on_calibrate)
        cal_btn.pack(fill="x", pady=5)

        self.status_lbl = tk.Label(self.root, text="Status: Ready", fg="gray", font=("Arial", 9))
        self.status_lbl.pack(side="bottom", pady=5)

    def on_slider_release(self, event):
        self.is_dragging_slider = False
        val = self.pos_slider.get()
        sid = self.selected_id.get()
        move_servo(sid, int(val))
        self.status_lbl.config(text=f"Status: Moved Servo {sid} to {int(val)}", fg="blue")

    def set_slider(self, val):
        self.pos_slider.set(val)
        sid = self.selected_id.get()
        move_servo(sid, val)

    def toggle_torque(self):
        current = self.torque_state.get()
        new_state = not current
        self.torque_state.set(new_state)
        
        sid = self.selected_id.get()
        set_torque(sid, new_state)

        if new_state:
            self.torque_btn.config(text="Torque: ON", bg="#4CAF50")
        else:
            self.torque_btn.config(text="Torque: OFF", bg="#f44336")

    def on_calibrate(self):
        sid = self.selected_id.get()
        if messagebox.askyesno("Confirm Calibration", f"Are you sure you want to write the current physical position of Servo {sid} as its new Zero/Middle offset into EEPROM?"):
            success = calibrate_zero(sid)
            if success:
                messagebox.showinfo("Success", f"Servo {sid} successfully calibrated!")
                self.status_lbl.config(text=f"Status: Servo {sid} zero position updated.", fg="green")
            else:
                messagebox.showerror("Error", f"Failed to calibrate Servo {sid}.")
                self.status_lbl.config(text=f"Status: Calibration failed for Servo {sid}.", fg="red")

    def update_telemetry(self):
        """Polls the active servo for live telemetry and syncs slider if torque is off."""
        try:
            sid = self.selected_id.get()
            data = get_feedback(sid)
            
            if data and isinstance(data, dict):
                current_pos = data.get('pos', 0)
                
                # Update text labels
                self.lbl_pos.config(text=f"Position: {current_pos}")
                self.lbl_volt.config(text=f"Voltage:  {data.get('volt', '---')} V")
                self.lbl_temp.config(text=f"Temperature: {data.get('temp', '---')} °C")
                self.lbl_load.config(text=f"Load:     {data.get('load', '---')}")
                self.status_lbl.config(text=f"Status: Connected to ESP32 ({ESP_IP})", fg="green")

                # If torque is OFF and user isn't actively grabbing the slider, update the slider to match physical reality
                if not self.torque_state.get() and not self.is_dragging_slider:
                    self.pos_slider.set(current_pos)
            else:
                self.status_lbl.config(text=f"Status: No response from Servo {sid}", fg="orange")
        except Exception as e:
            print(f"Telemetry loop error: {e}")

        # Schedule next poll safely (ensures loop never dies on error)
        self.root.after(400, self.update_telemetry)


if __name__ == "__main__":
    root = tk.Tk()
    app = ArmSetupApp(root)
    root.mainloop()