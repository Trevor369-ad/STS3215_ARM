import cv2
import cv2.aruco as aruco
import numpy as np

import socket
import json

# Network Config for WSL
import socket

# Network Config - Send to localhost since ROS 2 node is also in WSL
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
DEST_IP = "127.0.0.1" 
UDP_PORT = 5005

# ==========================================
# === CONFIGURATION                        ===
# ==========================================
ARUCO_DICT = aruco.DICT_4X4_50

BASE_MARKER_ID = 0      # Marker placed at the robot base origin
OBJECT1_MARKER_ID = 1
OBJECT2_MARKER_ID = 3    # Marker placed on target object 2

MARKER_SIZE_METERS = 0.0275  # 2.75 cm

# Camera Calibration Parameters
CAMERA_MATRIX = np.array([
    [800.0, 0.0, 320.0],  # [fx, 0, cx]
    [0.0, 800.0, 240.0],  # [0, fy, cy]
    [0.0,   0.0,   1.0]
], dtype=np.float32)

DIST_COEFFS = np.zeros((5, 1), dtype=np.float32)


class ArUcoLocalization:
    def __init__(self, marker_size, camera_matrix, dist_coeffs, aruco_dict_type):
        self.marker_size = marker_size
        self.camera_matrix = camera_matrix
        self.dist_coeffs = dist_coeffs
        
        self.aruco_dict = aruco.getPredefinedDictionary(aruco_dict_type)
        self.aruco_params = aruco.DetectorParameters()
        self.detector = aruco.ArucoDetector(self.aruco_dict, self.aruco_params)

        half_size = marker_size / 2.0
        self.obj_points = np.array([
            [-half_size,  half_size, 0.0],  # Top-left
            [ half_size,  half_size, 0.0],  # Top-right
            [ half_size, -half_size, 0.0],  # Bottom-right
            [-half_size, -half_size, 0.0]   # Bottom-left
        ], dtype=np.float32)

    def process_frame(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        corners, ids, rejected = self.detector.detectMarkers(gray)

        base_pose = None
        object1_pose = None
        object2_pose = None
        object1_relative_to_base = None
        object2_relative_to_base = None

        if ids is not None and len(ids) > 0:
            aruco.drawDetectedMarkers(frame, corners, ids)

            poses = {}
            for i, marker_id in enumerate(ids.flatten()):
                marker_corners = corners[i][0]

                success, rvec, tvec = cv2.solvePnP(
                    self.obj_points, 
                    marker_corners, 
                    self.camera_matrix, 
                    self.dist_coeffs, 
                    flags=cv2.SOLVEPNP_ITERATIVE
                )

                if success:
                    cv2.drawFrameAxes(frame, self.camera_matrix, self.dist_coeffs, rvec, tvec, self.marker_size * 0.5)
                    poses[marker_id] = {"rvec": rvec, "tvec": tvec}

            # 1. Check if Base Marker is visible
            if BASE_MARKER_ID in poses:
                base_pose = (poses[BASE_MARKER_ID]["tvec"], poses[BASE_MARKER_ID]["rvec"])

            # 2. Check if Object Markers are visible & compute relative to base independently
            if base_pose:
                if OBJECT1_MARKER_ID in poses:
                    object1_pose = (poses[OBJECT1_MARKER_ID]["tvec"], poses[OBJECT1_MARKER_ID]["rvec"])
                    object1_relative_to_base = self.transform_to_base_frame(
                        poses[BASE_MARKER_ID], poses[OBJECT1_MARKER_ID]
                    )

                if OBJECT2_MARKER_ID in poses:
                    object2_pose = (poses[OBJECT2_MARKER_ID]["tvec"], poses[OBJECT2_MARKER_ID]["rvec"])
                    object2_relative_to_base = self.transform_to_base_frame(
                        poses[BASE_MARKER_ID], poses[OBJECT2_MARKER_ID]
                    )

        return frame, base_pose, object1_pose, object1_relative_to_base, object2_pose, object2_relative_to_base

    def transform_to_base_frame(self, base_pose, obj_pose):
        """
        Transforms a single object's 3D position from the Camera coordinate frame 
        into the Robot Base coordinate frame.
        """
        R_cam_base, _ = cv2.Rodrigues(base_pose["rvec"])
        T_cam_base = base_pose["tvec"]

        R_cam_obj, _ = cv2.Rodrigues(obj_pose["rvec"])
        T_cam_obj = obj_pose["tvec"]

        # Invert camera-to-base transformation to get base-to-camera matrix
        T_cam_to_base_rot = R_cam_base.T
        T_cam_to_base_trans = -T_cam_to_base_rot @ T_cam_base

        # Calculate object position relative to the base frame
        obj_pos_in_base = T_cam_to_base_rot @ T_cam_obj + T_cam_to_base_trans
        
        # Convert to a 1D standard numpy array and convert from meters to millimeters
        obj_pos_mm = obj_pos_in_base.flatten() * 1000.0
        
        return obj_pos_mm


def get_object_positions(cap):
      
    tracker = ArUcoLocalization(
        marker_size=MARKER_SIZE_METERS,
        camera_matrix=CAMERA_MATRIX,
        dist_coeffs=DIST_COEFFS,
        aruco_dict_type=ARUCO_DICT
    )

    ret, frame = cap.read()
    if not ret:
        print("[ERR] Failed to grab frame.")
        # while True:
        #     time.sleep(1)
        #     print("[ERR] Waiting for camera to be available...")

    processed_frame, base, object1_pose, object1_relative_to_base, object2_pose, object2_relative_to_base = tracker.process_frame(frame)

    if base is not None:
        cv2.putText(processed_frame, "Base Marker Found", (30, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
    if object1_relative_to_base is not None:
        text = f"Object 1 (Base-Rel) X:{object1_relative_to_base[0]:.1f} Y:{object1_relative_to_base[1]:.1f} Z:{object1_relative_to_base[2]:.1f} mm"
        cv2.putText(processed_frame, text, (30, 70), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        object1_pos = [object1_relative_to_base[0], object1_relative_to_base[1]]
    else:
        print("[WARN] Object 1 not detected relative to base.")
        object1_pos = None

    if object2_relative_to_base is not None:
        text = f"Object 2 (Base-Rel) X:{object2_relative_to_base[0]:.1f} Y:{object2_relative_to_base[1]:.1f} Z:{object2_relative_to_base[2]:.1f} mm"
        cv2.putText(processed_frame, text, (30, 110), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        object2_pos = [object2_relative_to_base[0], object2_relative_to_base[1]]
    else:
        print("[WARN] Object 2 not detected relative to base.")
        object2_pos = None

    # === NEW UDP BROADCAST CODE ===
    # payload = []
    
    # # We divide by 1000 to convert mm into meters for ROS 2
    # if object1_pos:
    #     x = object1_pos[0]/1000.0
    #     y = object1_pos[1]/1000.0
    #     payload.append(f"obj1:{x:.4f},{y:.4f},0.025")
        
    # if object2_pos:
    #     x = object2_pos[0]/1000.0
    #     y = object2_pos[1]/1000.0
    #     payload.append(f"obj2:{x:.4f},{y:.4f},0.025")
        
    # if payload:
    #     try:
    #         msg = "|".join(payload)
    #         # Send to the broadcast address
    #         sock.sendto(msg.encode('utf-8'), ("<broadcast>", UDP_PORT))
            
    #         # Optional: Print on Windows to prove it is sending
    #         # print(f"Sent: {msg}") 
    #     except Exception as e:
    #         print(f"UDP Send Error: {e}")
    # ==============================


    if object1_relative_to_base is not None and object2_relative_to_base is not None:
        return object1_pos, object2_pos
    else:
        print("[WARN] Could not determine object positions. Returning None.")
        return None, None


def print_relative_positions(object1_pos, object2_pos):
    if object1_pos is not None:
        print(f"Object 1 Position (Base-Rel): X: {object1_pos[0]:.1f} mm, Y: {object1_pos[1]:.1f} mm")
    else:
        print("Object 1 Position (Base-Rel): Not detected")

    if object2_pos is not None:
        print(f"Object 2 Position (Base-Rel): X: {object2_pos[0]:.1f} mm, Y: {object2_pos[1]:.1f} mm")
    else:
        print("Object 2 Position (Base-Rel): Not detected")

# ==========================================
# === MAIN EXECUTION LOOP                  ===
# ==========================================


if __name__ == "__main__":
    # Ensure port proxy is active if camera is on 192.168.1.3
    ip_address = "127.0.0.1" 
    stream_url = f"http://{ip_address}:4747/video"
    cap = cv2.VideoCapture(stream_url)
    
    if not cap.isOpened():
        print("[ERR] Could not open video stream.")
        exit()

    tracker = ArUcoLocalization(
        marker_size=MARKER_SIZE_METERS,
        camera_matrix=CAMERA_MATRIX,
        dist_coeffs=DIST_COEFFS,
        aruco_dict_type=ARUCO_DICT
    )

    print(f"[INFO] Starting ArUco Tracker. Streaming UDP to {DEST_IP}:{UDP_PORT}")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[ERR] Failed to grab frame.")
            break

        processed_frame, base, object1_pose, object1_relative_to_base, object2_pose, object2_relative_to_base = tracker.process_frame(frame)

        object1_pos = None
        object2_pos = None

        if base is not None:
            cv2.putText(processed_frame, "Base Marker Found", (30, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
        if object1_relative_to_base is not None:
            text = f"Object 1 (Base-Rel) X:{object1_relative_to_base[0]:.1f} Y:{object1_relative_to_base[1]:.1f} Z:{object1_relative_to_base[2]:.1f} mm"
            cv2.putText(processed_frame, text, (30, 70), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
            object1_pos = [object1_relative_to_base[0], object1_relative_to_base[1]]

        if object2_relative_to_base is not None:
            text = f"Object 2 (Base-Rel) X:{object2_relative_to_base[0]:.1f} Y:{object2_relative_to_base[1]:.1f} Z:{object2_relative_to_base[2]:.1f} mm"
            cv2.putText(processed_frame, text, (30, 110), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            object2_pos = [object2_relative_to_base[0], object2_relative_to_base[1]]

        # ==========================================
        # === SEND UDP DATA TO ROS 2 NODE        ===
        # ==========================================
        payload = []
        
        # Divide by 1000 to convert mm into meters for ROS 2 / MoveIt
        if object1_pos:
            x = object1_pos[0]/1000.0
            y = object1_pos[1]/1000.0
            payload.append(f"obj1:{x:.4f},{y:.4f},0.025")
            
        if object2_pos:
            x = object2_pos[0]/1000.0
            y = object2_pos[1]/1000.0
            payload.append(f"obj2:{x:.4f},{y:.4f},0.025")
            
        if payload:
            try:
                msg = "|".join(payload)
                sock.sendto(msg.encode('utf-8'), (DEST_IP, UDP_PORT))
            except Exception as e:
                print(f"UDP Send Error: {e}")
        # ==========================================

        cv2.imshow("Robot ArUco Localization", processed_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()


# if __name__ == "__main__":
#     # cap = cv2.VideoCapture(0)
#     # Replace with your phone's IP address shown in the DroidCam app
#     ip_address = "192.168.1.3" 
#     stream_url = f"http://{ip_address}:4747/video"
#     cap = cv2.VideoCapture(stream_url)
    
#     if not cap.isOpened():
#         print("[ERR] Could not open video stream.")
#         exit()

#     tracker = ArUcoLocalization(
#         marker_size=MARKER_SIZE_METERS,
#         camera_matrix=CAMERA_MATRIX,
#         dist_coeffs=DIST_COEFFS,
#         aruco_dict_type=ARUCO_DICT
#     )

#     print("[INFO] Starting ArUco Tracker. Press 'q' to quit.")

#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             print("[ERR] Failed to grab frame.")
#             break

#         processed_frame, base, object1_pose, object1_relative_to_base, object2_pose, object2_relative_to_base = tracker.process_frame(frame)

#         if base is not None:
#             cv2.putText(processed_frame, "Base Marker Found", (30, 30), 
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
#         if object1_relative_to_base is not None:
#             text = f"Object 1 (Base-Rel) X:{object1_relative_to_base[0]:.1f} Y:{object1_relative_to_base[1]:.1f} Z:{object1_relative_to_base[2]:.1f} mm"
#             cv2.putText(processed_frame, text, (30, 70), 
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
#             object1_pos = [object1_relative_to_base[0], object1_relative_to_base[1]]
#             # print(f"Object 1 Position (Base-Rel): X: {object1_pos[0]:.1f} mm, Y: {object1_pos[1]:.1f} mm")

#         if object2_relative_to_base is not None:
#             text = f"Object 2 (Base-Rel) X:{object2_relative_to_base[0]:.1f} Y:{object2_relative_to_base[1]:.1f} Z:{object2_relative_to_base[2]:.1f} mm"
#             cv2.putText(processed_frame, text, (30, 110), 
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
#             object2_pos = [object2_relative_to_base[0], object2_relative_to_base[1]]
#             print(f"Object 2 Position (Base-Rel): X: {object2_pos[0]:.1f} mm, Y: {object2_pos[1]:.1f} mm Object 1 Position (Base-Rel): X: {object1_pos[0]:.1f} mm, Y: {object1_pos[1]:.1f} mm")

#         cv2.imshow("Robot ArUco Localization", processed_frame)

#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     cap.release()
#     cv2.destroyAllWindows()





# import cv2
# import cv2.aruco as aruco
# import numpy as np
# from collections import deque

# # ==========================================
# # === CONFIGURATION                        ===
# # ==========================================
# ARUCO_DICT = aruco.DICT_4X4_50

# BASE_MARKER_ID = 0      # Marker placed at the robot base origin
# OBJECT1_MARKER_ID = 1
# OBJECT2_MARKER_ID = 3    # Marker placed on target object 2

# MARKER_SIZE_METERS = 0.0275  # 2.75 cm

# # Camera Calibration Parameters
# CAMERA_MATRIX = np.array([
#     [800.0, 0.0, 320.0],  # [fx, 0, cx]
#     [0.0, 800.0, 240.0],  # [0, fy, cy]
#     [0.0,   0.0,   1.0]
# ], dtype=np.float32)

# DIST_COEFFS = np.zeros((5, 1), dtype=np.float32)


# class ArUcoLocalization:
#     def __init__(self, marker_size, camera_matrix, dist_coeffs, aruco_dict_type, frames_to_average=2):
#         self.marker_size = marker_size
#         self.camera_matrix = camera_matrix
#         self.dist_coeffs = dist_coeffs
#         self.frames_to_average = frames_to_average
        
#         self.aruco_dict = aruco.getPredefinedDictionary(aruco_dict_type)
#         self.aruco_params = aruco.DetectorParameters()
#         self.detector = aruco.ArucoDetector(self.aruco_dict, self.aruco_params)

#         half_size = marker_size / 2.0
#         self.obj_points = np.array([
#             [-half_size,  half_size, 0.0],  # Top-left
#             [ half_size,  half_size, 0.0],  # Top-right
#             [ half_size, -half_size, 0.0],  # Bottom-right
#             [-half_size, -half_size, 0.0]   # Bottom-left
#         ], dtype=np.float32)

#         # Buffers for averaging
#         self.pose_history = {}     # Format: { id: {'tvec': [], 'rvec': []} }
#         self.missed_frames = {}    # Format: { id: missed_count }

#     def process_frame(self, frame):
#         gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
#         corners, ids, rejected = self.detector.detectMarkers(gray)

#         current_detected_ids = set()

#         if ids is not None and len(ids) > 0:
#             aruco.drawDetectedMarkers(frame, corners, ids)

#             # 1. Collect raw data into buffers
#             for i, marker_id in enumerate(ids.flatten()):
#                 current_detected_ids.add(marker_id)
#                 marker_corners = corners[i][0]

#                 success, rvec, tvec = cv2.solvePnP(
#                     self.obj_points, 
#                     marker_corners, 
#                     self.camera_matrix, 
#                     self.dist_coeffs, 
#                     flags=cv2.SOLVEPNP_ITERATIVE
#                 )

#                 if success:
#                     # Initialize buffer for new markers
#                     if marker_id not in self.pose_history:
#                         self.pose_history[marker_id] = {'tvec': [], 'rvec': []}
                    
#                     # Append new data
#                     self.pose_history[marker_id]['tvec'].append(tvec)
#                     self.pose_history[marker_id]['rvec'].append(rvec)

#                     # Keep list length to the specified frame limit (30)
#                     if len(self.pose_history[marker_id]['tvec']) > self.frames_to_average:
#                         self.pose_history[marker_id]['tvec'].pop(0)
#                         self.pose_history[marker_id]['rvec'].pop(0)

#                     # Reset missed frame counter
#                     self.missed_frames[marker_id] = 0

#         # 2. Handle missing markers (Remove if missed for 5 consecutive frames to prevent ghosting)
#         for m_id in list(self.pose_history.keys()):
#             if m_id not in current_detected_ids:
#                 self.missed_frames[m_id] = self.missed_frames.get(m_id, 0) + 1
#                 if self.missed_frames[m_id] > 5:
#                     del self.pose_history[m_id]
#                     del self.missed_frames[m_id]

#         # 3. Calculate Averages for all tracking markers
#         avg_poses = {}
#         for m_id, buffers in self.pose_history.items():
#             if len(buffers['tvec']) > 0:
#                 # Average the coordinates (tvec) and rotation (rvec) over the last 30 frames
#                 avg_tvec = np.mean(buffers['tvec'], axis=0)
#                 avg_rvec = np.mean(buffers['rvec'], axis=0)
#                 avg_poses[m_id] = {"tvec": avg_tvec, "rvec": avg_rvec}
                
#                 # Draw axes using the smoothed, averaged positions
#                 cv2.drawFrameAxes(frame, self.camera_matrix, self.dist_coeffs, avg_rvec, avg_tvec, self.marker_size * 0.5)

#         base_pose = None
#         object1_pose = None
#         object2_pose = None
#         object1_relative_to_base = None
#         object2_relative_to_base = None

#         # 4. Check if Base Marker is in our averaged history
#         if BASE_MARKER_ID in avg_poses:
#             base_pose = (avg_poses[BASE_MARKER_ID]["tvec"], avg_poses[BASE_MARKER_ID]["rvec"])

#         # 5. Check if Object Markers are in history & compute relative to base using AVERAGED data
#         if base_pose:
#             if OBJECT1_MARKER_ID in avg_poses:
#                 object1_pose = (avg_poses[OBJECT1_MARKER_ID]["tvec"], avg_poses[OBJECT1_MARKER_ID]["rvec"])
#                 object1_relative_to_base = self.transform_to_base_frame(
#                     avg_poses[BASE_MARKER_ID], avg_poses[OBJECT1_MARKER_ID]
#                 )

#             if OBJECT2_MARKER_ID in avg_poses:
#                 object2_pose = (avg_poses[OBJECT2_MARKER_ID]["tvec"], avg_poses[OBJECT2_MARKER_ID]["rvec"])
#                 object2_relative_to_base = self.transform_to_base_frame(
#                     avg_poses[BASE_MARKER_ID], avg_poses[OBJECT2_MARKER_ID]
#                 )

#         return frame, base_pose, object1_pose, object1_relative_to_base, object2_pose, object2_relative_to_base

#     def transform_to_base_frame(self, base_pose, obj_pose):
#         """
#         Transforms a single object's 3D position from the Camera coordinate frame 
#         into the Robot Base coordinate frame.
#         """
#         R_cam_base, _ = cv2.Rodrigues(base_pose["rvec"])
#         T_cam_base = base_pose["tvec"]

#         R_cam_obj, _ = cv2.Rodrigues(obj_pose["rvec"])
#         T_cam_obj = obj_pose["tvec"]

#         # Invert camera-to-base transformation to get base-to-camera matrix
#         T_cam_to_base_rot = R_cam_base.T
#         T_cam_to_base_trans = -T_cam_to_base_rot @ T_cam_base

#         # Calculate object position relative to the base frame
#         obj_pos_in_base = T_cam_to_base_rot @ T_cam_obj + T_cam_to_base_trans
        
#         # Convert to a 1D standard numpy array and convert from meters to millimeters
#         obj_pos_mm = obj_pos_in_base.flatten() * 1000.0
        
#         return obj_pos_mm


# def get_object_positions(cap, num_frames=2):
#     """
#     Loops for a specified number of frames to build up the average buffer,
#     then returns the final, highly-accurate averaged positions.
#     """
#     tracker = ArUcoLocalization(
#         marker_size=MARKER_SIZE_METERS,
#         camera_matrix=CAMERA_MATRIX,
#         dist_coeffs=DIST_COEFFS,
#         aruco_dict_type=ARUCO_DICT,
#         frames_to_average=num_frames
#     )

#     # Burn through (num_frames - 1) to build up the mathematical average
#     for _ in range(num_frames - 1):
#         ret, frame = cap.read()
#         if ret:
#             tracker.process_frame(frame)

#     # Grab the final frame which will now output fully averaged positions
#     ret, frame = cap.read()
#     if not ret:
#         print("[ERR] Failed to grab frame.")
#         return None, None
        
#     processed_frame, base, object1_pose, object1_relative_to_base, object2_pose, object2_relative_to_base = tracker.process_frame(frame)

#     object1_pos = None
#     object2_pos = None

#     if base is not None:
#         cv2.putText(processed_frame, "Base Marker Found", (30, 30), 
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
#     if object1_relative_to_base is not None:
#         text = f"Object 1 (Base-Rel) X:{object1_relative_to_base[0]:.1f} Y:{object1_relative_to_base[1]:.1f} Z:{object1_relative_to_base[2]:.1f} mm"
#         cv2.putText(processed_frame, text, (30, 70), 
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
#         object1_pos = [object1_relative_to_base[0], object1_relative_to_base[1]]
#     else:
#         print("[WARN] Object 1 not detected relative to base.")

#     if object2_relative_to_base is not None:
#         text = f"Object 2 (Base-Rel) X:{object2_relative_to_base[0]:.1f} Y:{object2_relative_to_base[1]:.1f} Z:{object2_relative_to_base[2]:.1f} mm"
#         cv2.putText(processed_frame, text, (30, 110), 
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
#         object2_pos = [object2_relative_to_base[0], object2_relative_to_base[1]]
#     else:
#         print("[WARN] Object 2 not detected relative to base.")

#     if object1_relative_to_base is not None and object2_relative_to_base is not None:
#         return object1_pos, object2_pos
#     else:
#         print("[WARN] Could not determine both object positions.")
#         return object1_pos, object2_pos


# def print_relative_positions(object1_pos, object2_pos):
#     if object1_pos is not None:
#         print(f"Object 1 Position (Base-Rel): X: {object1_pos[0]:.1f} mm, Y: {object1_pos[1]:.1f} mm")
#     else:
#         print("Object 1 Position (Base-Rel): Not detected")

#     if object2_pos is not None:
#         print(f"Object 2 Position (Base-Rel): X: {object2_pos[0]:.1f} mm, Y: {object2_pos[1]:.1f} mm")
#     else:
#         print("Object 2 Position (Base-Rel): Not detected")

# # ==========================================
# # === MAIN EXECUTION LOOP                  ===
# # ==========================================

# if __name__ == "__main__":
#     cap = cv2.VideoCapture(0)
    
#     if not cap.isOpened():
#         print("[ERR] Could not open video stream.")
#         exit()

#     tracker = ArUcoLocalization(
#         marker_size=MARKER_SIZE_METERS,
#         camera_matrix=CAMERA_MATRIX,
#         dist_coeffs=DIST_COEFFS,
#         aruco_dict_type=ARUCO_DICT,
#         frames_to_average=30 # Set how many frames to average here
#     )

#     print("[INFO] Starting ArUco Tracker (30-Frame Smoothing). Press 'q' to quit.")

#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             print("[ERR] Failed to grab frame.")
#             break

#         # Process frame (this automatically tracks the 30 frame rolling average)
#         processed_frame, base, object1_pose, object1_relative_to_base, object2_pose, object2_relative_to_base = tracker.process_frame(frame)

#         if base is not None:
#             cv2.putText(processed_frame, "Base Marker Found", (30, 30), 
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
#         if object1_relative_to_base is not None:
#             text = f"Object 1 (Base-Rel) X:{object1_relative_to_base[0]:.1f} Y:{object1_relative_to_base[1]:.1f} Z:{object1_relative_to_base[2]:.1f} mm"
#             cv2.putText(processed_frame, text, (30, 70), 
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
#             object1_pos = [object1_relative_to_base[0], object1_relative_to_base[1]]

#         if object2_relative_to_base is not None:
#             text = f"Object 2 (Base-Rel) X:{object2_relative_to_base[0]:.1f} Y:{object2_relative_to_base[1]:.1f} Z:{object2_relative_to_base[2]:.1f} mm"
#             cv2.putText(processed_frame, text, (30, 110), 
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
#             object2_pos = [object2_relative_to_base[0], object2_relative_to_base[1]]

#             print(f"Object 1 Position (Base-Rel): X: {object1_pos[0]:.1f} mm, Y: {object1_pos[1]:.1f} mm  Object 2 Position (Base-Rel): X: {object2_pos[0]:.1f} mm, Y: {object2_pos[1]:.1f} mm")

#         cv2.imshow("Robot ArUco Localization", processed_frame)

#         if cv2.waitKey(1) & 0xFF == ord('q'):
#             break

#     cap.release()
#     cv2.destroyAllWindows()