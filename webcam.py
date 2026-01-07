import cv2
import numpy as np
from hand_tracker import HandTracker
from gesture_utils import GestureDetector
from drawing_manager import DrawingManager

def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open camera.")
        return

    tracker = HandTracker()
    gesture_detector = GestureDetector()
    drawing_manager = DrawingManager()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to capture frame.")
            break

        # Mirror the frame
        frame = cv2.flip(frame, 1)
        height, width = frame.shape[:2]

        # Draw color palette
        drawing_manager.draw_palette(frame)

        # Detect hands and gestures
        hands_data, frame = tracker.detect_hands(frame)
        gesture = gesture_detector.detect_gesture(hands_data) if hands_data else None

        # Check color palette selection with right hand
        if hands_data:
            right_hand = next((h for h in hands_data if h['type'] == 'Right'), None)
            if right_hand:
                color_index = gesture_detector.check_palette_selection(
                    right_hand['landmarks'],
                    drawing_manager
                )
                if color_index is not None:
                    drawing_manager.set_color(color_index)

        # Handle gestures
        if gesture == "draw_on":
            drawing_manager.drawing_mode = True
            cv2.putText(frame, "Drawing: ON", (width - 200, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        elif gesture == "color_up":
            drawing_manager.move_color_up()
            cv2.putText(frame, "Color Up", (width - 200, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        elif gesture == "color_down":
            drawing_manager.move_color_down()
            cv2.putText(frame, "Color Down", (width - 200, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        elif gesture == "erase_all":
            drawing_manager.clear()
            cv2.putText(frame, "Erased All", (width - 200, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        else:
            drawing_manager.finalize_stroke()
            drawing_manager.drawing_mode = False
            cv2.putText(frame, "Drawing: OFF", (width - 200, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

        # Drawing logic
        if drawing_manager.drawing_mode and hands_data:
            right_hand = next((h for h in hands_data if h['type'] == 'Right'), None)
            if right_hand and not gesture_detector.check_palette_selection(right_hand['landmarks'], drawing_manager):
                drawing_manager.update(right_hand['landmarks'][8])

        # Draw all strokes
        drawing_manager.draw_all(frame)

        # Display current color
        color_name = ["Red", "Green", "Blue", "Yellow", "Magenta", "Cyan"][drawing_manager.current_color_index]
        cv2.putText(frame, f"Color: {color_name}", (20, height - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, 
                   (255, 255, 255), 2)

        # Display
        cv2.imshow("AirDraw Professional", frame)
        key = cv2.waitKey(1)
        
        if key == ord('q'):
            break

    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    tracker.release()

if __name__ == "__main__":
    main()