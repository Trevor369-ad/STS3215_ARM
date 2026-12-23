import time
import cv2
from sts3215_driver import move_angle, torque_all, set_torque, move, get_position
from inverse_kinematics import get_target_arm_angles
from aruco_tracker import get_object_positions, print_relative_positions #, MARKER_SIZE_METERS, CAMERA_MATRIX, DIST_COEFFS, ARUCO_DICT, ArUcoLocalization

def open_gripper():
    """
    Opens the gripper to its maximum position.
    """
    move_angle(5, 0, speed=800, acc=50)  # Assuming servo ID 5 controls the gripper
    print("[OK] Gripper opened.")

def get_current_joint_angles(servo_ids=[0, 1, 2, 3, 4, 5]):
    """
    Returns a dictionary of current raw positions for all specified servos.
    """
    positions = {}
    for sid in servo_ids:
        pos = get_position(sid)
        if pos is not None:
            positions[sid] = pos
        else:
            print(f"[WARN] Could not retrieve position for Servo ID:{sid}")

    servo_angles_degrees = {sid: (180 - (pos / 4095.0) * 360.0) for sid, pos in positions.items()}
    return [0, 0, 0, 0, servo_angles_degrees[1], 0, servo_angles_degrees[2], servo_angles_degrees[3], 0, 0]

def close_gripper():
    """
    Closes the gripper to its minimum position.
    """
    move_angle(5, 80, speed=800, acc=50)  # Assuming servo ID 5 controls the gripper
    print("[OK] Gripper closed.")

def move_arm_angles(angles, speed=800, acc=40, servo_ids=[0, 1, 2, 3]):
    """
    Move multiple joints simultaneously using raw encoder positions.
    """
    torque_all(True, servo_ids)
    for sid, angle_deg in zip(servo_ids, angles):
        move_angle(sid, angle_deg, speed, acc)

def home_arm():
    # move(id=0, pos=3085, speed=500)
    # move(id=1, pos=840, speed=500)
    # move(id=2, pos=3091, speed=500)
    # move(id=3, pos=2939, speed=500)
    # move(id=4, pos=2043, speed=500)
    # move(id=5, pos=984, speed=500)
    move(id=0, pos=3085, speed=500)
    move(id=1, pos=2009, speed=500)
    move(id=2, pos=1120, speed=500)
    move(id=3, pos=2017, speed=500)
    move(id=4, pos=2157, speed=500)
    move(id=5, pos=2048, speed=500)

def ready():
    move_angle(0, 0, speed=500)
    move_angle(1, 0, speed=500)
    move_angle(2, 0, speed=500)
    move_angle(3, 0, speed=500)
    move_angle(4, 0, speed=500)

def pause():
    """
    Pauses the program until the user presses Enter.
    """
    input("Press Enter to continue...")

def get_target_arm_angles_(target_position = [100, 150, 310], initial_joint_angles = get_current_joint_angles()):
    print(f"[INFO] Current Joint Angles: {initial_joint_angles}")
    return get_target_arm_angles(target_position, initial_joint_angles=initial_joint_angles)

cap = cv2.VideoCapture(0)
    
if not cap.isOpened():
    print("[ERR] Could not open video stream.")
    exit()

print("[INFO] Starting ArUco Tracker. Press 'q' to quit.")  

while True:
    # close_gripper()
    home_arm()
    open_gripper()

    # target_position = [80.0, 100.0, 150.0]

    object1_pos, object2_pos = get_object_positions(cap)
    if object1_pos is not None:


        if 1:
            ######Object 1 Pick and Place Sequence######
            target_position = [object1_pos[0], object1_pos[1], 30.0]  # Example Z height
            servo_angles, eef_within_limits = get_target_arm_angles_(target_position)
            print("[OK] Target position is within workspace limits.")
            
            # ready()  # Move to ready position before moving to target
            time.sleep(2)  # Wait for the arm to reach the ready position
            move_arm_angles(servo_angles, speed=800, acc=40)
            time.sleep(2)  # Wait for the arm to reach the position
            close_gripper()  # Close the gripper after reaching the position
            # pause()  # Wait for user input before proceeding
            time.sleep(2)  # Wait for the gripper to close

            target_position = [object1_pos[0], object1_pos[1], 400.0]  # Example Z height
            servo_angles, eef_within_limits = get_target_arm_angles_(target_position)
            move_arm_angles(servo_angles, speed=800, acc=40)
            time.sleep(2)  # Wait for the arm to reach the position

            target_position = [100, 250, 30.0]  
            servo_angles, eef_within_limits = get_target_arm_angles_(target_position)
            move_arm_angles(servo_angles, speed=800, acc=40)
            time.sleep(2)

            open_gripper()  # Open the gripper after reaching the position
            time.sleep(2)

            ready() 
            time.sleep(2)  # Wait for the arm to reach the home position

            ######Object 2 Pick and Place Sequence######
            target_position = [object2_pos[0], object2_pos[1], 30.0]  # Example Z height
            servo_angles, eef_within_limits = get_target_arm_angles_(target_position)
            print("[OK] Target position is within workspace limits.")
            
            # ready()  # Move to ready position before moving to target
            time.sleep(2)  # Wait for the arm to reach the ready position
            move_arm_angles(servo_angles, speed=800, acc=40)
            time.sleep(2)  # Wait for the arm to reach the position
            close_gripper()  # Close the gripper after reaching the position
            # pause()  # Wait for user input before proceeding
            time.sleep(2)  # Wait for the gripper to close

            target_position = [object2_pos[0], object2_pos[1], 400.0]  # Example Z height
            servo_angles, eef_within_limits = get_target_arm_angles_(target_position)
            move_arm_angles(servo_angles, speed=800, acc=40)
            time.sleep(2)  # Wait for the arm to reach the position

            target_position = [-100, 250, 30.0] 
            servo_angles, eef_within_limits = get_target_arm_angles_(target_position)
            move_arm_angles(servo_angles, speed=800, acc=40)
            time.sleep(2)

            open_gripper()  # Open the gripper after reaching the position
            time.sleep(2)

            home_arm()  # Move back to home position
            time.sleep(2)  # Wait for the arm to reach the home position
        else:
            print("[WARN] Target position is outside the workspace limits.")

        while True:
            time.sleep(1)

###############################################################
        # ret, frame = cap.read()
        # processed_frame, base, object1_pose, object1_relative_to_base, object2_pose, object2_relative_to_base = tracker.process_frame(frame)

        # if base is not None:
        #     cv2.putText(processed_frame, "Base Marker Found", (30, 30), 
        #                 cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
        # if object1_relative_to_base is not None:
        #     text = f"Object 1 (Base-Rel) X:{object1_relative_to_base[0]:.1f} Y:{object1_relative_to_base[1]:.1f} Z:{object1_relative_to_base[2]:.1f} mm"
        #     cv2.putText(processed_frame, text, (30, 70), 
        #                 cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        #     object1_pos = [object1_relative_to_base[0], object1_relative_to_base[1]]

        # if object2_relative_to_base is not None:
        #     text = f"Object 2 (Base-Rel) X:{object2_relative_to_base[0]:.1f} Y:{object2_relative_to_base[1]:.1f} Z:{object2_relative_to_base[2]:.1f} mm"
        #     cv2.putText(processed_frame, text, (30, 110), 
        #                 cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        #     object2_pos = [object2_relative_to_base[0], object2_relative_to_base[1]]

        # cv2.imshow("Robot ArUco Localization", processed_frame)

        # if cv2.waitKey(1) & 0xFF == ord('q'):
        #     break
#####################################################################

    else:
        print("[WARN] Could not determine object positions. Arm movement aborted.")

    # cap.release()
    # cv2.destroyAllWindows()