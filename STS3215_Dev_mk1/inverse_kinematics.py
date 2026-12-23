import ikpy.chain
import numpy as np
import matplotlib.pyplot as plt
import threading
import queue
import time

# ==========================================
# === CONFIGURATION & FACTORY FUNCTIONS  ===
# ==========================================

def get_default_arm_params():
    """Returns default lengths and joint limits for easy reconfiguration."""
    return {
        # "L1": 47.0, "L2": 48.0, "L3": 35.0, "L4": 63.0, "L5": 115.0,
        "L1": 48.0, "L2": 54.0, "L3": 35.0, "L4": 65.0, "L5": 112.0,
        "L6": 29.0, "L7": 135.0, "L8": 60.0, "L9": 95.0,
        "limits": {
            "base_pan": (-124, 106),
            "shoulder_pitch": (-102, 106),
            "elbow_pitch": (-93, 102),
            "wrist_pitch": (-101, 104),
        }
    }

def create_arm_chain(params=None):
    if params is None:
        params = get_default_arm_params()
        
    L1, L2, L3, L4, L5, L6, L7, L8, L9 = params["L1"], params["L2"], params["L3"], params["L4"], params["L5"], params["L6"], params["L7"], params["L8"], params["L9"]
    lim = params["limits"]

    bounds = {key: (np.deg2rad(val[0]), np.deg2rad(val[1])) for key, val in lim.items()}

    chain = ikpy.chain.Chain(name='configurable_arm', links=[
        ikpy.link.URDFLink(name="world_fixed", origin_translation=[0, 0, 0], origin_orientation=[0, 0, 0], rotation=[0, 0, 0]),
        ikpy.link.URDFLink(name='z_offset_joint', origin_translation=[0, 0, L1], origin_orientation=[0, 0, 0], rotation=[0, 0, 0]),
        ikpy.link.URDFLink(name='base_pan_joint', origin_translation=[0, L2, 0], origin_orientation=[0, 0, 0], rotation=[0, 0, 1], bounds=bounds["base_pan"]),
        ikpy.link.URDFLink(name='Y_offset_joint', origin_translation=[0, L3, 0], origin_orientation=[0, 0, 0], rotation=[0, 0, 0]),
        ikpy.link.URDFLink(name='shoulder_pitch_joint', origin_translation=[0, 0, L4], origin_orientation=[np.pi/2, 0, 0], rotation=[1, 0, 0], bounds=bounds["shoulder_pitch"]),
        ikpy.link.URDFLink(name='elbow_pitch_offset_joint', origin_translation=[0, L5, 0], origin_orientation=[-np.pi/2, 0, 0], rotation=[0, 0, 0]),
        ikpy.link.URDFLink(name='elbow_pitch_joint', origin_translation=[0, L6, 0], origin_orientation=[0, 0, 0], rotation=[1, 0, 0], bounds=bounds["elbow_pitch"]),
        ikpy.link.URDFLink(name='wrist_pitch_joint', origin_translation=[0, L7, 0], origin_orientation=[0, 0, 0], rotation=[1, 0, 0], bounds=bounds["wrist_pitch"]),
        ikpy.link.URDFLink(name='wrist_twist_joint', origin_translation=[0, L8, 0], origin_orientation=[0, 0, 0], rotation=[0, 1, 0]),
        ikpy.link.URDFLink(name='gripper_end_joint', origin_translation=[0, L9, 0], origin_orientation=[0, 0, 0], rotation=[0, 0, 0])
    ],
    active_links_mask=[False, False, True, False, True, False, True, True, False, False]
    )
    return chain


# ==========================================
# === KINEMATICS SOLVER & VERIFIER         ===
# ==========================================

def calculate_joint_angles(chain, target_position, initial_joint_angles=[0, 0, 30, 0, 30, 0, 30, 30, 0, 0], max_iter=100):
    initial_position_rad = np.deg2rad(initial_joint_angles)
    
    joint_angles_rad = chain.inverse_kinematics(
        target_position,
        initial_position=initial_position_rad,
        max_iter=max_iter
    )
    
    joint_angles_deg = np.rad2deg(joint_angles_rad)
    
    arm_servo_angles = [
        joint_angles_deg[2],  # Base Pan
        joint_angles_deg[4],  # Shoulder Pitch
        joint_angles_deg[6],  # Elbow Pitch
        joint_angles_deg[7],  # Wrist Pitch
    ]
    
    return joint_angles_deg, joint_angles_rad, arm_servo_angles

def verify_kinematics(chain, joint_angles_deg, target_position, tolerance=2.0):
    joint_angles_rad = np.deg2rad(joint_angles_deg)
    real_position_matrix = chain.forward_kinematics(joint_angles_rad)
    real_position = real_position_matrix[:3, 3]
    
    distance_error = np.linalg.norm(np.array(target_position) - real_position)
    if distance_error > tolerance:
        print(f"[WARN] IK distance error: {distance_error:.4f} mm")
        return False
    return True


# ==========================================
# === THREADED VISUALIZATION TOOLS         ===
# ==========================================

class ThreadedArmVisualizer:
    """Manages the 3D Matplotlib plot running completely inside its own background thread."""
    def __init__(self, chain, workspace_limit=450):
        self.chain = chain
        self.workspace_limit = workspace_limit
        self.queue = queue.olojik = queue.Queue() # Queue to pass updates safely
        self.thread = threading.Thread(target=self._run_plot_loop, daemon=True)
        self.thread.start()

    def _run_plot_loop(self):
        """Runs the blocking plt GUI loop inside the dedicated thread."""
        plt.ion()
        self.fig = plt.figure()
        self.ax = self.fig.add_subplot(111, projection='3d')
        
        current_angles = [0] * len(self.chain.links)
        current_target = None

        while plt.fignum_exists(self.fig.number):
            # Check if there's a new update waiting in the queue without blocking
            try:
                while True:
                    current_angles, current_target = self.queue.get_nowait()
            except queue.Empty:
                pass

            self.ax.cla()
            self.chain.plot(current_angles, self.ax, target=current_target)
            
            # Configure Axis
            self.ax.set_xlabel("X (mm)")
            self.ax.set_ylabel("Y (mm)")
            self.ax.set_zlabel("Z (mm)")
            self.ax.set_xlim(-self.workspace_limit, self.workspace_limit)
            self.ax.set_ylim(-self.workspace_limit, self.workspace_limit)
            self.ax.set_zlim(0, self.workspace_limit)

            plt.draw()
            plt.pause(0.05)
            time.sleep(0.01)

    def update_plot(self, joint_angles_deg, target_position=None):
        """Non-blocking call to send new coordinates to the visualizer thread."""
        joint_angles_rad = np.deg2rad(joint_angles_deg)
        self.queue.put((joint_angles_rad, target_position))


# ==========================================
# === MAIN EXECUTION & CONTROL             ===
# ==========================================

# Global chain and visualizer instances initialized once
arm_params = get_default_arm_params()
my_arm_chain = create_arm_chain(arm_params)
visualizer = ThreadedArmVisualizer(my_arm_chain, workspace_limit=450)

def get_target_arm_angles(target_position, initial_joint_angles=[0, 0, 30, 0, 30, 0, 30, 30, 0, 0]):
    """
    Computes IK and updates the threaded 3D plot asynchronously 
    without blocking the calling script or loop.
    """


    # 1. Calculate IK
    angles_deg, angles_rad, servo_subset, = calculate_joint_angles(
        chain=my_arm_chain, 
        target_position=target_position, 
        initial_joint_angles=initial_joint_angles
    )

    # 2. Verify Accuracy
    eef_within_limits = verify_kinematics(my_arm_chain, angles_deg, target_position)

    # 3. Non-blocking update to the visualizer thread
    visualizer.update_plot(angles_deg, target_position=target_position)
    
    return servo_subset, eef_within_limits


if __name__ == '__main__':
    print("[INFO] Starting asynchronous IK & Plotting test...")
    
    # Example targets to cycle through to demonstrate non-blocking performance
    test_targets = [
        [100.0, 150.0, 310.0],
        [120.0, 50.0, 200.0],
        [80.0, -100.0, 250.0]
    ]

    for t in test_targets:
        print(f"\nMoving to target: {t}")
        get_target_arm_angles(t)

        # Main thread stays completely free to do other tasks (like OpenCV processing or ESP32 requests)
        for i in range(5):
            print(f"Main thread is free... doing other work step {i+1}/5")
            time.sleep(1)

    print("\n[INFO] Test finished. Keeping script alive...")
    while True:
        time.sleep(1)