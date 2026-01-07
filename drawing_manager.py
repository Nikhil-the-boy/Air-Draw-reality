import cv2
import numpy as np

class DrawingManager:
    def __init__(self):
        self.current_stroke = []
        self.permanent_strokes = []
        self.color = (0, 255, 255)  # Default yellow
        self.thickness = 8
        self.drawing_mode = False
        self.current_color_index = 2  # Start with blue
        
        # Color palette options (BGR format) - no eraser
        self.colors = [
            (0, 0, 255),    # Red
            (0, 255, 0),    # Green
            (255, 0, 0),    # Blue
            (0, 255, 255),  # Yellow
            (255, 0, 255),  # Magenta
            (255, 255, 0)   # Cyan
        ]
        self.palette_x = 20
        self.palette_y = 20
        self.box_size = 40
        self.spacing = 10
        
    def set_color(self, index):
        """Set color from palette"""
        if 0 <= index < len(self.colors):
            self.current_color_index = index
            self.color = self.colors[index]

    def move_color_up(self):
        """Select color above current one"""
        new_index = max(0, self.current_color_index - 1)
        self.set_color(new_index)

    def move_color_down(self):
        """Select color below current one"""
        new_index = min(len(self.colors) - 1, self.current_color_index + 1)
        self.set_color(new_index)

    def update(self, point):
        if point and self.drawing_mode:
            x, y = int(point[0]), int(point[1])
            # Don't draw if point is in palette area
            if not (self.palette_x < x < self.palette_x + self.box_size and
                    self.palette_y < y < self.palette_y + len(self.colors)*(self.box_size + self.spacing)):
                self.current_stroke.append((x, y))

    def finalize_stroke(self):
        if self.current_stroke:
            self.permanent_strokes.append({
                'points': self.current_stroke.copy(),
                'color': self.color,
                'thickness': self.thickness
            })
            self.current_stroke = []

    def clear(self):
        self.current_stroke = []
        self.permanent_strokes = []

    def draw_all(self, frame):
        # Draw permanent strokes
        for stroke in self.permanent_strokes:
            pts = np.array(stroke['points'], np.int32)
            cv2.polylines(frame, [pts], False, stroke['color'], stroke['thickness'])
        
        # Draw current stroke
        if len(self.current_stroke) > 1:
            cv2.polylines(frame, [np.array(self.current_stroke, np.int32)], 
                         False, self.color, self.thickness)

    def draw_palette(self, frame):
        """Draw interactive color palette"""
        for i, color in enumerate(self.colors):
            # Draw color box
            y_start = self.palette_y + i*(self.box_size + self.spacing)
            y_end = y_start + self.box_size
            cv2.rectangle(frame, 
                         (self.palette_x, y_start),
                         (self.palette_x + self.box_size, y_end),
                         color, -1)
            
            # Add border to current selected color
            if i == self.current_color_index:
                cv2.rectangle(frame, 
                             (self.palette_x-2, y_start-2),
                             (self.palette_x + self.box_size+2, y_end+2),
                             (255,255,255), 2)