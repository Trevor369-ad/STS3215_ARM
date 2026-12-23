import ikpy.chain
import numpy as np
import matplotlib.pyplot as plt


# Initialize the figure globally
plt.ion() # Turn on interactive mode
fig = plt.figure()
ax = fig.add_subplot(111, projection='3d')

#base = 85, L1 = 127, L2 = 110, L3 = 65, L4 = 35, L5 = 135
L1, L2, L3, L4, L5, L6 = 85, 127, 110, 65, 35, 135 #(98.50+4.23), 147.50, 116.25 

base_pan_limits_deg = (-290, 290) #***************To be validated
shoulder_pitch_limits_deg = (15, 165)
elbow_pitch_limits_deg = (9.5, 174)
wrist_pitch_limits_deg = (3, 174)
wrist_twist_limits_deg = (-70, 70) #***************To be validated

base_pan_limits_rad = (np.deg2rad(base_pan_limits_deg[0]), np.deg2rad(base_pan_limits_deg[1]))
shoulder_pitch_limits_rad = (np.deg2rad(shoulder_pitch_limits_deg[0]), np.deg2rad(shoulder_pitch_limits_deg[1]))
elbow_pitch_limits_rad = (np.deg2rad(elbow_pitch_limits_deg[0]), np.deg2rad(elbow_pitch_limits_deg[1]))
wrist_pitch_limits_rad = (np.deg2rad(wrist_pitch_limits_deg[0]), np.deg2rad(wrist_pitch_limits_deg[1]))
wrist_twist_limits_rad = (np.deg2rad(wrist_twist_limits_deg[0]), np.deg2rad(wrist_twist_limits_deg[1]))


arm_chain = ikpy.chain.Chain(name='3_dof_arm', links=[
    ikpy.link.URDFLink(
      name="world_fixed",
      origin_translation=[0, 0, 0],
      origin_orientation=[0, 0, 0],
      rotation=[0, 0, 0], 
    ),

    ikpy.link.URDFLink(
      name='base_pan_joint',
      origin_translation=[0, 0, 0], 
      origin_orientation=[0, 0, 0],
      rotation=[0, 0, 1],             
      bounds=base_pan_limits_rad,
    ),
    
    ikpy.link.URDFLink(
      name='shoulder_pitch_joint',
      origin_translation=[0, 0, L1],   
      origin_orientation=[0, 0, 0],
      rotation=[0, -1, 0],             
      bounds=shoulder_pitch_limits_rad,
    ),

    ikpy.link.URDFLink(
      name='elbow_pitch_joint',
      origin_translation=[L2, 0, 0],  
      origin_orientation=[0, (np.pi/2), 0],
      rotation=[0, -1, 0],             
      bounds=elbow_pitch_limits_rad,
    ),

    ikpy.link.URDFLink(
      name='wrist_pitch_joint',
      origin_translation=[L3, 0, 0], 
      origin_orientation=[0, (np.pi/2), 0],
      rotation=[0, -1, 0],             
      bounds=wrist_pitch_limits_rad,
    ),

    ikpy.link.URDFLink(
      name='wrist_pitch_offset',
      origin_translation=[L4, 0, 0], 
      origin_orientation=[0, 0, 0],
      rotation=[0, 0, 0],             
    ),

    ikpy.link.URDFLink(
      name='wrist_twist_joint',
      origin_translation=[0, 0, L5], 
      origin_orientation=[0, 0, 0],
      rotation=[1, 0, 0],  #rotation=[1, 0, 0],             
      #bounds=wrist_twist_limits_rad,
    ),

    ikpy.link.URDFLink(
      name='gripper_end_joint',
      origin_translation=[L6, 0, 0], 
      origin_orientation=[0, 0, 0],
      rotation=[0, 0, 0], #rotation=[0, 1, 0],             
    )],

    # This mask tells IKPY exactly which links are allowed to move.
    # Length must match the number of links in your chain (8 in your case).
    active_links_mask=[False, True, True, True, True, False, False, False]
)


x = 100.0
y = 150.0
z = 310.0

target_position = [x, y, z]

initial_joint_angles = [0,0,30,30,30,0,0,0]
joint_angles_degrees = initial_joint_angles
joint_angles_radians = [0,0,0,0,0,0,0,0]

###Inverse Kinematics Calculation

def calculate_joint_angles(target_position = target_position, joint_angles = initial_joint_angles):
    initial_position = np.deg2rad(joint_angles)
    joint_angles = arm_chain.inverse_kinematics(
      target_position,
      initial_position=initial_position,
      #tolerance=0.0001,      # Forces higher precision
      max_iter=100          # Gives it more time to think
     )
    # Convert angles from radians to degrees for readability
    joint_angles_radians = joint_angles
    joint_angles_degrees = np.rad2deg(joint_angles)
    arm_angles = [joint_angles_degrees[1], joint_angles_degrees[2], joint_angles_degrees[3], joint_angles_degrees[4], joint_angles_degrees[6]]
    #initial_joint_angles = joint_angles
    print(f"Calculated Joint Angles (degrees):")
    # Note: The indices correspond to the active joints we defined
    print(f"  Joint 1 (Base):         {joint_angles_degrees[1]:.2f}")
    print(f"  Joint 2 (Shoulder):     {joint_angles_degrees[2]:.2f}")
    print(f"  Joint 3 (Elbow):        {joint_angles_degrees[3]:.2f}")
    print(f"  Joint 4 (Wrist Pitch):  {joint_angles_degrees[4]:.2f}")
    print(f"  Joint 5 (Wrist Twist):  {joint_angles_degrees[6]:.2f}")
    return joint_angles_degrees, joint_angles_radians, arm_angles


###Inverse Kinematics Calculation

#print(f"Joint Angles (degrees):")
#print(f"  Joint 1 (Base):         {joint_angles_degrees[0]}")
#print(f"  Joint 2 (Shoulder):     {joint_angles_degrees[1]}")
#print(f"  Joint 3 (Elbow):        {joint_angles_degrees[2]}")

def verify(joint_angles = joint_angles_degrees, target_position = target_position):
  joint_angles = np.deg2rad(joint_angles)
  real_position_matrix = arm_chain.forward_kinematics(joint_angles)
  # The position is in the first 3 rows of the 4th column of the 4x4 matrix
  real_position = real_position_matrix[:3, 3]
  # print(f'position : {real_position_matrix}')
  #real_position[1] = -real_position[1] # Invert Y-axis to match our coordinate system
  distance_error = np.linalg.norm(target_position - real_position)

  print(f"The arm's calculated end position is: {real_position}")
  print(f"Distance error from target: {distance_error:.4f} mm")

  if distance_error > 2:
    #print("\nCONCLUSION: The Inverse K calculation is wrong.")
    return False
  else:
    #print("CONCLUSION: Success!")
    return True


#joint_angles_radians = calculate_joint_angles(target_position,initial_joint_angles)
#verify(joint_angles_radians)

# Visualize the arm

joint_angles_degrees = [0,45,0,0,0,0,0,0]
#joint_angles_radians = np.deg2rad(joint_angles_degrees)
   
def static_plot_Arm(joint_angles_degrees = joint_angles_degrees, target_position = target_position):
    plt.ioff()
    joint_angles_radians = np.deg2rad(joint_angles_degrees)
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d') 
    arm_chain.plot(joint_angles_radians, ax, target=target_position)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    workspace_limit = sum([L1, L2, L3, L5, L6])
    ax.set_xlim(-workspace_limit, workspace_limit)
    ax.set_ylim(-workspace_limit, workspace_limit)
    ax.set_zlim(0, workspace_limit)
    plt.show()


def plot_Arm(joint_angles_degrees, target_position=None):
    """Updates the existing 3D plot with new joint angles."""
    joint_angles_radians = np.deg2rad(joint_angles_degrees)
    
    ax.cla() # Clear the current axes
    
    # Plot using ikpy's built-in method
    arm_chain.plot(joint_angles_radians, ax, target=target_position)
    
    # Re-apply styling (clearing the axis removes labels/limits)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    workspace_limit = 450 # Adjusted based on your L1-L6 lengths
    ax.set_xlim(-workspace_limit, workspace_limit)
    ax.set_ylim(-workspace_limit, workspace_limit)
    ax.set_zlim(0, workspace_limit)
    
    plt.draw()
    plt.pause(0.01) # Small pause to allow the GUI to refresh


if __name__ == '__main__' :
  joint_angles_degrees, _, _ = calculate_joint_angles(target_position = target_position, joint_angles = initial_joint_angles)
  verify(joint_angles = joint_angles_degrees, target_position = target_position)
  plot_Arm(joint_angles_degrees = joint_angles_degrees, target_position = target_position)
