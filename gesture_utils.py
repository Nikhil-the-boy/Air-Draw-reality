import math
from collections import deque

class GestureDetector:
    def __init__(self):
        self.TOUCH_THRESHOLD = 40  # pixels
        self.rotation_history = deque(maxlen=15)

    @staticmethod
    def distance(p1, p2):
        return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

    def detect_gesture(self, hands_data):
        if not hands_data:
            return None
            
        left_hand = next((h for h in hands_data if h['type'] == 'Left'), None)
        if not left_hand:
            return None

        landmarks = left_hand['landmarks']
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        little_tip = landmarks[20]
        
        # Check thumb-index pinch (drawing mode)
        if self.distance(thumb_tip, index_tip) < self.TOUCH_THRESHOLD:
            return "draw_on"
        # Check thumb-middle (move color up)
        elif self.distance(thumb_tip, middle_tip) < self.TOUCH_THRESHOLD:
            return "color_up"
        # Check thumb-ring (move color down)
        elif self.distance(thumb_tip, ring_tip) < self.TOUCH_THRESHOLD:
            return "color_down"
        # Check thumb-little (erase all)
        elif self.distance(thumb_tip, little_tip) < self.TOUCH_THRESHOLD:
            return "erase_all"
        return "draw_off"

    def check_palette_selection(self, landmarks, drawing_manager):
        if not landmarks:
            return None
        
        index_tip = landmarks[8]  # Index finger tip
        palette_x = drawing_manager.palette_x
        palette_y = drawing_manager.palette_y
        box_size = drawing_manager.box_size
        spacing = drawing_manager.spacing
        
        if palette_x < index_tip[0] < palette_x + box_size:
            for i in range(len(drawing_manager.colors)):
                box_top = palette_y + i*(box_size + spacing)
                box_bottom = box_top + box_size
                
                if box_top < index_tip[1] < box_bottom:
                    return i  # Return color index
        
        return None