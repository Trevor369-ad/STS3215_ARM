import requests
import time
import json

# === CONFIGURATION ===
# Default IP when ESP32 acts as an Access Point (AP)
ESP_IP = "http://192.168.137.133"

# === MOTOR FUNCTIONS ===

def move(id, pos, speed=800, acc=50, type='angle'):
    """
    Moves the servo.
    pos: 0-4095
    speed: steps per second
    acc: acceleration (0-254)
    """


    if(type == 'angle'):

        if pos > 360:
            pos = 360


        if (id == 3):
            if pos > 174:
                pos = 174
            if pos < 10:
                pos = 10
            pos = 180-pos

        
        if (id == 4):
            if pos > 174:
                pos = 174
            if pos < 3:
                pos = 3
            pos = 180 - pos

        if (id == 7):
                    # if pos > 174:
                    #     pos = 174
                    # if pos < 3:
                    #     pos = 3
                    pos = 180 - pos

        if (id == 5):
            if pos > 164:
                pos = 164
            if pos < 0:
                pos = 0
            pos = 360 - pos
        
        if (id == 1):
            if pos > 164:
                pos = 164
            if pos < 15:
                pos = 15

        if (id == 0):

            pos = -pos
            pos = pos*3.7647
            speed = speed*3.7647
            if(speed > 800):
                speed = 800

        pos = ((4095*pos)/360)

        try:
            url = f"{ESP_IP}/move?id={id}&pos={pos}&spd={speed}&acc={acc}"
            resp = requests.get(url, timeout=0.5)
            if resp.status_code == 200:
                print(f"[OK] Move ID:{id} -> {pos}")
            else:
                print(f"[ERR] Move failed: {resp.status_code}")
        except Exception as e:
            print(f"[ERR] Connection issue: {e}")


    elif(type == 'position'):
        try:
            url = f"{ESP_IP}/move?id={id}&pos={pos}&spd={speed}&acc={acc}"
            resp = requests.get(url, timeout=0.5)
            if resp.status_code == 200:
                print(f"[OK] Move ID:{id} -> {pos}")
            else:
                print(f"[ERR] Move failed: {resp.status_code}")
        except Exception as e:
            print(f"[ERR] Connection issue: {e}")

def set_torque(id, enable):
    """
    Enable (True) or Disable (False) torque.
    """
    val = 1 if enable else 0
    try:
        url = f"{ESP_IP}/torque?id={id}&en={val}"
        requests.get(url, timeout=0.5)
        print(f"[OK] Torque ID:{id} -> {enable}")
    except Exception as e:
        print(f"[ERR] Connection issue: {e}")

def set_multiturn(id, enable=True):
    """Disable software limits so we can go beyond 4095"""
    resp = requests.get(f"{ESP_IP}/multiturn?id={id}&en={1 if enable else 0}")
    print(resp.text)

def set_mode(id, mode):
    """
    mode 0 = Servo Mode (Position Control)
    mode 3 = Motor Mode (Continuous Spin)
    """
    try:
        print(f"Setting ID {id} to Mode {mode}...")
        requests.get(f"{ESP_IP}/mode?id={id}&val={mode}", timeout=1)
        print("Done. Please power cycle the servo if behavior doesn't change immediately.")
    except Exception as e:
        print(f"Error: {e}")

#For ESPNOW
# def set_gripper(angle): 
#     """
#     Control the SG90 Gripper on the secondary ESP32 via ESP-NOW.
#     angle: 0 to 180 degrees
#     """
#     try:
#         url = f"{ESP_IP}/gripper?pos={angle}"
#         resp = requests.get(url, timeout=0.5)
#         if resp.status_code == 200:
#             print(f"[OK] Gripper set to {angle}°")
#         else:
#             print(f"[ERR] Gripper failed: {resp.status_code}")
#     except Exception as e:
#         print(f"[ERR] Connection issue: {e}")

def set_gripper(angle):
    """
    Control the SG90 Gripper soldered to GPIO 13.
    angle: 0 to 180 degrees
    """
    try:
        requests.get(f"{ESP_IP}/gripper?pos={angle}", timeout=1.0)
        print(f"Gripper set to {angle}°")
    except:
        print("Failed to communicate with gripper")

def moveArm(angles = [0,0,0,0,0], speed = 800):
    set_torque(0, True)
    set_torque(1, True)
    set_torque(5, True)
    set_torque(3, True)
    set_torque(4, True)
    set_torque(7, True)

    move(0, angles[0], speed = speed)
    move(1, angles[1], speed = speed)
    move(5, angles[1], speed = speed)
    move(3, angles[2], speed = speed)
    move(4, angles[3], speed = speed)
    move(7, angles[4], speed = speed)


def get_status(id):
    """
    Returns a dictionary of servo status: pos, volt, temp, etc.
    """
    try:
        url = f"{ESP_IP}/feedback?id={id}"
        resp = requests.get(url, timeout=1.0)
        if resp.status_code == 200:
            data = resp.json()
            return data
        else:
            print(f"[ERR] Feedback failed: {resp.status_code}")
            return None
    except Exception as e:
        print(f"[ERR] Connection issue: {e}")
        return None

# === MAIN DEMO ===

def get_joint_angles():
    try:
        status0 = -((get_status(0).get('pos'))/(4095 * 3.7647)) * 360  # Convert back to degrees and account for gear ratio
        print(f"stat0 {-((get_status(0).get('pos')) * 360) / (4095 * 3.7647)}")
        status1 = ((get_status(1).get('pos'))/4095)*360
        status2 = 0 #((get_status(2))/4095)*360
        status3 = 180-(((get_status(3).get('pos'))/4095)*360)
        status4 = 180-((get_status(4).get('pos'))/4095)*360
        status7 = 180-((get_status(7).get('pos'))/4095)*360

        return 0, status0, status1, status3, status4, 0, status7, 0
    
    except Exception as e:
        print(f"[ERR] Could not get joint angles: {e}. Program paused.")
        while True:
            time.sleep(1)
            # if input("Type 'retry' to attempt fetching joint angles again: ").strip().lower() == 'retry':
            #     return get_joint_angles()
            return get_joint_angles()
        #return 0, 0, 0, 0, 0, 0, 0, 0

def get_individual_motor_statuses():
    status0 = get_status(0)
    if status0:
        print("\n--- SERVO 0 STATUS ---")
        print(f"Position: {status0.get('pos')}")
        print(f"Voltage:  {status0.get('volt')} V")
        print(f"Temp:     {status0.get('temp')} degC")
        print(f"Load:     {status0.get('load')}")
        print("--------------------\n")

    status1 = get_status(1)
    if status1:
        print("\n--- SERVO 1 STATUS ---")
        print(f"Position: {status1.get('pos')}")
        print(f"Voltage:  {status1.get('volt')} V")
        print(f"Temp:     {status1.get('temp')} degC")
        print(f"Load:     {status1.get('load')}")
        print("--------------------\n")

    status7 = get_status(7)
    if status7:
        print("\n--- SERVO 7 STATUS ---")
        print(f"Position: {status7.get('pos')}")
        print(f"Voltage:  {status7.get('volt')} V")
        print(f"Temp:     {status7.get('temp')} degC")
        print(f"Load:     {status7.get('load')}")
        print("--------------------\n")

    status3 = get_status(3)
    if status3:
        print("\n--- SERVO 3 STATUS ---")
        print(f"Position: {status3.get('pos')}")
        print(f"Voltage:  {status3.get('volt')} V")
        print(f"Temp:     {status3.get('temp')} degC")
        print(f"Load:     {status3.get('load')}")
        print("--------------------\n")

    status4 = get_status(4)
    if status4:
        print("\n--- SERVO 4 STATUS ---")
        print(f"Position: {status4.get('pos')}")
        print(f"Voltage:  {status4.get('volt')} V")
        print(f"Temp:     {status4.get('temp')} degC")
        print(f"Load:     {status4.get('load')}")
        print("--------------------\n")

    status5 = get_status(5)
    if status5:
        print("\n--- SERVO 5 STATUS ---")
        print(f"Position: {status5.get('pos')}")
        print(f"Voltage:  {status5.get('volt')} V")
        print(f"Temp:     {status5.get('temp')} degC")
        print(f"Load:     {status5.get('load')}")
        print("--------------------\n")

#SERVO_ID = 1
#set_mode(SERVO_ID, 0)#mode needs to be set only once

if __name__ == "__main__":
    
   
    print(f"Connecting to ESP32 at {ESP_IP}...")
    
    # 1. Enable Torque
    #set_torque(SERVO_ID, True)
    # set_mode(0, 0)
    # set_multiturn(0, enable = True)
    # time.sleep(3)

    # pos = 8190
    # url = f"{ESP_IP}/move?id={0}&pos={pos}&spd={800}&acc={50}"
    # resp = requests.get(url, timeout=0.5)
    # if resp.status_code == 200:
    #     print(f"[OK] Move ID:{id} -> {pos}")
    # else:
    #     print(f"[ERR] Move failed: {resp.status_code}")
    
    move(3, 0)  
    #time.sleep(2)
    #move(0, 90, speed=1500)
    #time.sleep(2)
    #move(0, 0)  
    #time.sleep(2)
    #move(0, 90, speed=1500)
    
    #joint_angles_degrees = get_joint_angles()
    #print(f"Current joint angles: {joint_angles_degrees}")
    #move(SERVO_ID, 40, speed=1500)

    #set_torque(1, True)
    #move(1, 90, speed=1500)

    # 2. Move Servo
    #move(SERVO_ID, 0, speed=1500)
    #time.sleep(3)
    #move(SERVO_ID, 90, speed=3400)
    #time.sleep(3)

    #move(SERVO_ID, 180, speed=1500)
    #time.sleep(3)
    #move(SERVO_ID, 270, speed=3400)
    #time.sleep(3)

    #move(SERVO_ID, 360, speed=3400)
    #time.sleep(3)

    #move(SERVO_ID, 0, speed=1500)
    #time.sleep(3)
    #move(SERVO_ID, 90, speed=3400)
    #time.sleep(3)

    #move(SERVO_ID, 180, speed=1500)
    #time.sleep(3)
    #move(SERVO_ID, 270, speed=3400)
    #time.sleep(3)

    #move(SERVO_ID, 360, speed=3400)
    #time.sleep(3)

    #move(SERVO_ID, -2000, speed=500)
    #time.sleep(2)
    #move(SERVO_ID, 4095, speed=3400)
    #time.sleep(2)

    #move(SERVO_ID, -2000, speed=1500)
    #time.sleep(2)
    #move(SERVO_ID, 4095, speed=3400)
    #time.sleep(2)
    

    ## 4. Move to 0
    #move(SERVO_ID, 0, speed=1500)
    #time.sleep(2)
    
    ## 5. Move to 4095
    #move(SERVO_ID, 4095, speed=1500)
    #time.sleep(2)

    #print("Done.")


def multiturn_preset():
    print("Setting presets")
    set_multiturn(0, enable = 1)
    set_multiturn(1, enable = 0)
    set_multiturn(3, enable = 0)
    set_multiturn(4, enable = 0)
    set_multiturn(5, enable = 0)
    set_multiturn(7, enable = 0)


#print(get_joint_angles())
#multiturn_preset()

#move(3, 40, speed = 800)
#move(5, 40, speed = 1000)
