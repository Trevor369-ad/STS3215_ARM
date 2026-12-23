import time
from STS_driver import move, set_torque, set_mode, get_status, get_joint_angles, get_individual_motor_statuses, moveArm, set_gripper
from inverse_kinematics import calculate_joint_angles, verify, plot_Arm, static_plot_Arm

initial_joint_angles = get_joint_angles()

def home_m_zero(target_position):

    #move z first
    initial_joint_angles = get_joint_angles()
    z = 200
    target_position = [target_position[0],target_position[1],z]
    _, _, arm_angles = calculate_joint_angles(target_position = target_position, joint_angles = initial_joint_angles)
    moveArm(angles = arm_angles, speed = 300)

    time.sleep(2)
    moveArm(angles = [0.0,156.3,9.53,9.71,0], speed = 300) 
    

    # initial_joint_angles = get_joint_angles()
    # x = 90
    # y = 0
    # z = 120

    # target_position = [x,y,z]
    # _, _, arm_angles = calculate_joint_angles(target_position = target_position, joint_angles = initial_joint_angles)
    # moveArm(angles = arm_angles, speed = 200)
    # time.sleep(4)
    
def open_gripper():
    set_gripper(90)

def close_gripper():
    set_gripper(20)  

x = -29*85/57.5
y = 143*85/57.5 + 12
z = 55

target_position = [x, y, z]
#home_m_zero(target_position)


#verify(joint_angles = joint_angles_degrees, target_position = target_position)


def track_Arm(target_position):
    try:
        c_time = time.time()
        while True:
            # Get current actual positions from the motors
            current_angles = get_joint_angles()
            
            # Update the 3D plot
            plot_Arm(current_angles, target_position=target_position)
            
            # (Optional) Break loop if we are close to the target
            # For now, we just keep it running to see live feedback
            time.sleep(0.02) 
            n_time = time.time()

            if n_time - c_time > 10:  # Run for 10 seconds
                flg = verify(joint_angles = joint_angles_degrees, target_position = target_position)
                if flg:
                    print("Arm is in the correct position.")
                    break
            
    except KeyboardInterrupt:
        print("Stopped by user.") 

if __name__ == "__main__":
    joint_angles_degrees = get_joint_angles()
    print(f"Current joint angles: {joint_angles_degrees}")
    print(get_individual_motor_statuses())

    x = 109+65
    y = 73+20
    z = 60
    target_position = [x, y, z]
    joint_angles_degrees, joint_angles_radians, arm_angles = calculate_joint_angles(target_position = target_position, joint_angles = initial_joint_angles)
    #home_m_zero(target_position)
    moveArm(angles = arm_angles, speed = 300)

    track_Arm(target_position)

    #static_plot_Arm(joint_angles_degrees = joint_angles_degrees, target_position = target_position)


    #flg = verify(joint_angles = joint_angles_degrees, target_position = target_position)
    # if flg:
    #     break

# x = 100
# y = 110
# z = 120
# target_position = [x,y,z]
# joint_angles_degrees, joint_angles_radians, arm_angles = calculate_joint_angles(target_position = target_position, joint_angles = initial_joint_angles)
# #verify(joint_angles = joint_angles_degrees, target_position = target_position)
# moveArm(angles = arm_angles, speed = 200)
# while True:
#     joint_angles_degrees = get_joint_angles()
#     flg = verify(joint_angles = joint_angles_degrees, target_position = target_position)
#     if flg:
#         break

#move(0,0, speed = 200)
# open_gripper()
# moveArm(angles = arm_angles, speed = 200)
# time.sleep(6)

# z = 29
# target_position = [x,y,z]

# joint_angles_degrees, joint_angles_radians, arm_angles = calculate_joint_angles(target_position = target_position, joint_angles = initial_joint_angles)

# verify(joint_angles = joint_angles_degrees, target_position = target_position)

# moveArm(angles = arm_angles, speed = 200)
# close_gripper()
# time.sleep(2)

# z = 70
# target_position = [x,y,z]

# joint_angles_degrees, joint_angles_radians, arm_angles = calculate_joint_angles(target_position = target_position, joint_angles = initial_joint_angles)

# verify(joint_angles = joint_angles_degrees, target_position = target_position)

# moveArm(angles = arm_angles, speed = 200)



#open_gripper()
#close_gripper()

#home_m_zero(target_position)

#print(get_individual_motor_statuses())

#plot_Arm(joint_angles_degrees = joint_angles_degrees, target_position = target_position)

#set_gripper(30)
# while False:
#     set_gripper(0)
#     time.sleep(2)
#     set_gripper(90)
#     time.sleep(2)
#     set_gripper(0)
#     time.sleep(2)
#     set_gripper(90)
#     time.sleep(2)

#move(0, 0, 500)
