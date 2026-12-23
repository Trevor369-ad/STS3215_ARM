
# import cv2 # OpenCV Library
# import numpy as np # Needed for defining color ranges
# import imutils # Used for resizing the image

# # Image to detect shapes on
# image = cv2.imread("target_image.jpeg")
# c_image = image #imutils.resize(image, width=300, height=300)
# w_ratio = image.shape[1] / float(c_image.shape[1])
# h_ratio = image.shape[0] / float(c_image.shape[0])

# # 1. Convert BGR to HSV (Hue Saturation Value)
# # HSV is much better for color filtering than BGR or Grayscale
# # We blur slightly to blend the pixelated edges of the sticker together
# #blurred = cv2.GaussianBlur(image, (5, 5), 0)
# hsv_image = cv2.cvtColor(c_image, cv2.COLOR_BGR2HSV)

# # 2. Define the range of the color Red
# # Red is tricky in OpenCV because it is at the start (0-10) and end (170-180) of the spectrum.
# # We need two ranges to catch all shades of red.

# # Lower red range (0-10)
# lower_red1 = np.array([0, 150, 100])
# upper_red1 = np.array([10, 255, 255])

# # Upper red range (170-180)
# lower_red2 = np.array([170, 150, 100])
# upper_red2 = np.array([180, 255, 255])

# # 3. Create a Mask
# # Check for pixels in the first red range
# mask1 = cv2.inRange(hsv_image, lower_red1, upper_red1)
# # Check for pixels in the second red range
# mask2 = cv2.inRange(hsv_image, lower_red2, upper_red2)

# # Combine the two masks (basically: is it in range 1 OR range 2?)
# red_mask = cv2.bitwise_or(mask1, mask2)

# cv2.imshow("Red Mask (Black/White)", red_mask)
# cv2.waitKey(0)

# # 1. Define a "kernel" (a small matrix, essentially the brush size)
# # A 5x5 square is standard. Increase to 7x7 or 9x9 for a stronger effect.


# # OPTIONAL: Apply "Opening" (Erode -> Dilate)
# # This removes random white noise dots from the background OUTSIDE the object
# kernel_close = np.ones((1, 1), "uint8")
# red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel_close)

# cv2.imshow("eroded 1", red_mask)
# cv2.waitKey(0)

# # 2. Apply the "Closing" operation (Dilate -> Erode)

# # This fills holes INSIDE the red object
# # kernel_open = np.ones((9, 9), "uint8")
# # red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, kernel_open)
# # cv2.imshow("dilated", red_mask)
# # cv2.waitKey(0)

# # kernel_close = np.ones((3, 3), "uint8")
# # red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel_close)

# # cv2.imshow("eroded 2", red_mask)
# # cv2.waitKey(0)

# # # Setting threshold value to get new image (In simpler terms: this function checks every pixel, and depending on how
# # # dark the pixel is, the threshold value will convert the pixel to either black or white (0 or 1)).
# # _, thresh_image = cv2.threshold(red_mask, 220, 255, cv2.THRESH_BINARY)

# # cv2.imshow("threshold image", thresh_image)
# # cv2.waitKey(0)


# # red_mask = imutils.resize(red_mask, width=int(300*w_ratio), height=int(300*h_ratio))
# # cv2.imshow("corrected_size", red_mask)
# # cv2.waitKey(0)

# # Retrieving outer-edge coordinates in the new threshold image
# contours, hierarchy = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

# # Iterating through each contour to retrieve coordinates of each shape
# for i, contour in enumerate(contours):
#     if i == 0:
#         continue

#     # Filter out very small noise (optional, but recommended)
#     if cv2.contourArea(contour) < 500:
#         continue

#     # The 2 lines below this comment will approximate the shape we want. The reason being that in certain cases the
#     # shape we want might have flaws or might be imperfect, and so, for example, if we have a rectangle with a
#     # small piece missing, the program will still count it as a rectangle. The epsilon value will specify the
#     # precision in which we approximate our shape.
#     epsilon = 0.06*cv2.arcLength(contour, True)
#     approx = cv2.approxPolyDP(contour, epsilon, True)

#     # Drawing the outer-edges onto the image
#     #cv2.drawContours(image, contour, 0, (0, 0, 0), 8)


#     # Retrieving coordinates of the contour so that we can put text over the shape.
#     x, y, w, h = cv2.boundingRect(approx)
#     x_mid = int(x + (w/3)) # This is an estimation of where the middle of the shape is in terms of the x-axis.
#     y_mid = int(y + (h/1.5)) # This is an estimation of where the middle of the shape is in terms of the y-axis.

#     print(f"x: {x}, y: {y}, w: {w}, h: {h}")

#     # Setting some variables which will be used to display text on the final image
#     coords = (x_mid, y_mid)
#     colour = (0, 0, 0)
#     font = cv2.FONT_HERSHEY_DUPLEX

#     # This is the part where we actually guess which shape we have detected. The program will look at the amount of edges
#     # the contour/shape has, and then based on that result the program will guess the shape (for example, if it has 3 edges
#     # then the chances that the shape is a triangle are very good.)
#     #
#     # You can add more shapes if you want by checking more lenghts, but for the simplicity of this tutorial program I
#     # have decided to only detect 5 shapes.
#     if len(approx) == 3:
#         print(f"triangle approx: {approx}")
#         approx = approx.reshape((-1, 1, 2))
#         cv2.polylines(image, [approx], True, (255, 0, 0), 2)
#         cv2.putText(image, "Triangle", coords, font, 1, colour, 1) # Text on the image
#         print(f"x: {x}, y: {y}, w: {w}, h: {h}")
#     elif len(approx) == 4:
#         approx = approx.reshape((-1, 1, 2))
#         cv2.polylines(image, [approx], True, (255, 0, 0), 2)
#         cv2.putText(image, "Quadrilateral", coords, font, 1, colour, 1)
#     # elif len(approx) == 5:
#     #     cv2.putText(image, "Pentagon", coords, font, 1, colour, 1)
#     # elif len(approx) == 6:
#     #     cv2.putText(image, "Hexagon", coords, font, 1, colour, 1)
#     # else:
#     #     # If the length is not any of the above, we will guess the shape/contour to be a circle.
#     #     cv2.putText(image, "Circle", coords, font, 1, colour, 1)
    
# # Displaying the image with the detected shapes onto the screen
# cv2.imshow("shapes_detected", image)
# cv2.waitKey(0)










#############################################################################
#modified by gemini
import cv2 
import numpy as np 
import imutils 

# --- VIDEO SETUP ---
# Method 1: DroidCam Client or plugged-in Webcam (Try 0, 1, or 2)
cap = cv2.VideoCapture(0) # Use CAP_DSHOW to avoid warning on Windows

# Method 2: IP Webcam App (Uncomment and put your IP below)
# cap = cv2.VideoCapture("http://192.168.1.5:8080/video")

while __name__ == "__main__":
    # 1. READ FRAME FROM CAMERA
    ret, image = cap.read()

    if not cap.isOpened():
        print("Error: Could not open video source.")
        exit()
    
    # Safety check: if camera disconnects, stop
    if not ret:
        print("Failed to grab frame")
        break

    # Optional: Resize for faster processing (and to match your previous logic)
    # image = imutils.resize(image, width=600)

    # 2. PRE-PROCESSING
    # Blur is CRITICAL for video to reduce sparkling noise
    blurred = cv2.GaussianBlur(image, (5, 5), 0)
    
    # Convert to HSV
    hsv_image = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

    # 3. COLOR RANGES
    # I lowered the Saturation/Value slightly (150 -> 100) 
    # to account for lighting changes in video
    lower_red1 = np.array([0, 100, 100])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([170, 100, 100])
    upper_red2 = np.array([180, 255, 255])

    mask1 = cv2.inRange(hsv_image, lower_red1, upper_red1)
    mask2 = cv2.inRange(hsv_image, lower_red2, upper_red2)
    red_mask = cv2.bitwise_or(mask1, mask2)

    # 4. MORPHOLOGY (The Wire Cutter)
    # Your previous kernel was (1,1) which does nothing. 
    # We need (5,5) to erode away the thin wires.
    kernel = np.ones((5, 5), "uint8")

    # Step A: OPEN (Erosion -> Dilation) removes thin wires/noise
    red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_OPEN, kernel)
    
    # Step B: CLOSE (Dilation -> Erosion) fills holes from glare
    red_mask = cv2.morphologyEx(red_mask, cv2.MORPH_CLOSE, kernel)

    # 5. FIND CONTOURS
    contours, hierarchy = cv2.findContours(red_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    triangle_midpoints = []
    triangles = []

    # for i, contour in enumerate(contours):
    #     # NOTE: I removed 'if i == 0: continue'. 
    #     # With RETR_EXTERNAL, index 0 is a real object. If you skip it, you might skip the triangle.

    #     # Filter out small noise
    #     if cv2.contourArea(contour) < 50:
    #         continue

    #     # 6. APPROXIMATE SHAPE
    #     # 0.04 is usually better than 0.06 for triangles, but 0.06 forces sharp edges strongly.
    #     epsilon = 0.14 * cv2.arcLength(contour, True)
    #     approx = cv2.approxPolyDP(contour, epsilon, True)

    #     # Get coordinates
    #     x, y, w, h = cv2.boundingRect(approx)
    #     x_mid = int(x + (w/2)) 
    #     y_mid = int(y + (h/2)) 
        
    #     coords = (x_mid, y_mid)
    #     colour = (0, 0, 0) # Black text
    #     font = cv2.FONT_HERSHEY_DUPLEX

    #     # 7. IDENTIFY SHAPE
    #     if len(approx) == 3:
    #         # Reshape for polylines
    #         approx_reshaped = approx.reshape((-1, 1, 2))

    #         pts = approx.reshape(3, 2)

    #         # 2. Define the pairs for the 3 sides
    #         sides = [(pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[0])]

    #         # 3. Find the shortest side based on Euclidean distance
    #         shortest_side = min(sides, key=lambda s: np.linalg.norm(s[0] - s[1]))

    #         # 4. Calculate the midpoint of the shortest side
    #         # (Point A + Point B) / 2
    #         midpoint = (shortest_side[0] + shortest_side[1]) / 2

    #         # 5. Convert to integers for OpenCV drawing
    #         mid_x, mid_y = int(midpoint[0]), int(midpoint[1])

    #         #print(f"Triangle shortest side midpoint found at: {mid_x}, {mid_y}") # Optional print

    #         cv2.polylines(image, [approx_reshaped], True, (0, 255, 0), 4) # Draw Green
    #         cv2.putText(image, "Triangle", coords, font, 1, colour, 1)
    #         # print(f"Triangle found at: {x}, {y}") # Optional print
            
    #     elif len(approx) == 4:
    #         cv2.drawContours(image, [approx], -1, (255, 0, 0), 3)
    #         cv2.putText(image, "Quadrilateral", coords, font, 1, colour, 1)
    #         print(f"Quadrilateral found at: {x}, {y}") 


    for i, contour in enumerate(contours):
        if cv2.contourArea(contour) < 50:
            continue  

        epsilon = 0.137 * cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, epsilon, True)

        # Get bounding box for text placement
        x, y, w, h = cv2.boundingRect(approx)
        coords = (int(x + w/2), int(y + h/2))
        colour = (0, 0, 0) # Black text
        font = cv2.FONT_HERSHEY_DUPLEX

        if len(approx) == 3:
            pts = approx.reshape(3, 2)
            sides = [(pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[0])]
            
            # Find shortest side and its midpoint
            shortest_side = min(sides, key=lambda s: np.linalg.norm(s[0] - s[1]))
            midpoint = (shortest_side[0] + shortest_side[1]) / 2
            
            # Store this midpoint for later
            triangle_midpoints.append(midpoint)
            triangles.append(shortest_side)

            # Draw the triangle
            cv2.polylines(image, [approx.reshape((-1, 1, 2))], True, (0, 255, 0), 4)
            cv2.putText(image, "Triangle", coords, cv2.FONT_HERSHEY_DUPLEX, 1, (0,0,0), 1)
            # Draw a small dot on the shortest side's center
            cv2.circle(image, (int(midpoint[0]), int(midpoint[1])), 5, (0, 0, 255), -1)

        elif len(approx) == 4:
            cv2.drawContours(image, [approx], -1, (255, 0, 0), 3)
            #cv2.putText(image, "Quadrilateral", coords, font, 1, colour, 1)
            #print(f"Quadrilateral found at: {x}, {y}") 

    # --- AFTER THE LOOP: Calculate the center point between 2 triangles ---
    # if len(triangle_midpoints) == 2:
    #     m1 = triangle_midpoints[0]
    #     m2 = triangle_midpoints[1]

    #     print(f"triangles {triangles}")
        
    #     # This point is right between the two triangles and collinear with their midpoints
    #     center_between = (m1 + m2) / 2
        
    #     cX, cY = int(center_between[0]), int(center_between[1])
        
    #     # Draw the target point in Magenta
    #     cv2.circle(image, (cX, cY), 10, (255, 0, 255), -1)
    #     # Draw a line connecting the two midpoints to show collinearity
    #     cv2.line(image, (int(m1[0]), int(m1[1])), (int(m2[0]), int(m2[1])), (255, 255, 255), 2)
        
    #     cv2.putText(image, "ORIGIN", (cX + 10, cY), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 255), 2)

    #     relative_x = x - cX
    #     relative_y = -(y - cY)
    #     rel_label = f"Rel: ({relative_x}, {relative_y})"
    #     cv2.putText(image, rel_label, coords, font, 1, colour, 1)


    # --- AFTER THE LOOP: Calculate origins and distances between the 2 triangles ---
    if len(triangle_midpoints) == 2 and len(triangles) == 2:
        m1 = triangle_midpoints[0]
        m2 = triangle_midpoints[1]
        
        # 1. FIND THE CLOSEST VERTICES ON THE SHORTEST SIDES
        # triangles[0] holds the 2 points of the first triangle's shortest side
        # triangles[1] holds the 2 points of the second triangle's shortest side
        pt1_a, pt1_b = triangles[0][0], triangles[0][1]
        pt2_a, pt2_b = triangles[1][0], triangles[1][1]

        # Calculate the 4 possible distances between these vertices
        dist_aa = np.linalg.norm(pt1_a - pt2_a)
        dist_ab = np.linalg.norm(pt1_a - pt2_b)
        dist_ba = np.linalg.norm(pt1_b - pt2_a)
        dist_bb = np.linalg.norm(pt1_b - pt2_b)

        # Store them in a list with their corresponding points so we can find the minimum
        distances = [
            (dist_aa, pt1_a, pt2_a),
            (dist_ab, pt1_a, pt2_b),
            (dist_ba, pt1_b, pt2_a),
            (dist_bb, pt1_b, pt2_b)
        ]
        
        # Sort the list based on the distance (the 0th item in each tuple)
        distances.sort(key=lambda x: x[0])
        
        # The first item is now the shortest distance and the two inner vertices!
        min_dist = distances[0][0]
        inner_pt1 = distances[0][1]
        inner_pt2 = distances[0][2]

        # Draw a bright Yellow line connecting the two closest vertices
        cv2.line(image, (int(inner_pt1[0]), int(inner_pt1[1])), 
                        (int(inner_pt2[0]), int(inner_pt2[1])), 
                        (0, 255, 255), 2)
        
        # Put the distance text slightly above the line
        text_x = int((inner_pt1[0] + inner_pt2[0]) / 2)
        text_y = int((inner_pt1[1] + inner_pt2[1]) / 2) - 15
        cv2.putText(image, f"{int(min_dist)} px", (text_x, text_y), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

        # 2. DRAW THE ORIGIN AND COLLINEAR MIDPOINT LINE
        center_between = (m1 + m2) / 2
        cX, cY = int(center_between[0]), int(center_between[1])
        
        # Draw the target point (Origin) in Magenta
        cv2.circle(image, (cX, cY), 8, (255, 0, 255), -1)
        # Draw a line connecting the two midpoints
        cv2.line(image, (int(m1[0]), int(m1[1])), (int(m2[0]), int(m2[1])), (255, 255, 255), 1)
        
        cv2.putText(image, "ORIGIN", (cX + 10, cY + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 255), 2)

        # (Optional) Calculate relative coordinates for a specific shape 'x, y' if it exists in scope
        # Note: Depending on your indentation, 'x' and 'y' here will just be the last contour evaluated
        relative_x = x - cX
        relative_y = -(y - cY)
        rel_label = f"Rel: ({relative_x}, {relative_y})"
        cv2.putText(image, rel_label, coords, font, 0.6, colour, 1)


    # 8. DISPLAY
    cv2.imshow("Red Mask (Debug)", red_mask) # Useful to see if wires are gone
    cv2.imshow("Video Feed", image)

    # Press 'q' to quit the video
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
