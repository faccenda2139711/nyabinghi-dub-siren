import pygame
import json


class ControllerManager:
    def __init__(self, mapping_file="config/default_mapping.json"):
        pygame.init()
        pygame.joystick.init()
        self.controller = None
        if pygame.joystick.get_count() > 0:
            self.controller = pygame.joystick.Joystick(0)
            self.controller.init()
        self.last_dpad = (0, 0)
        self.last_x_press = False
        self.mapping = self._load_mapping(mapping_file)

    def _load_mapping(self, mapping_file):
        try:
            with open(mapping_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Mapping file {mapping_file} not found. Using default mapping.")
            return self._get_default_mapping()
        except json.JSONDecodeError:
            print(f"Error decoding JSON from {mapping_file}. Using default mapping.")
            return self._get_default_mapping()

    def _get_default_mapping(self):
        return {
            "frequency_axis": 0,
            "lfo_rate_axis": 3,
            "lfo_depth_axis": 4,
            "lt_axis": 2,
            "rt_axis": 5,
            "press_right_stick_button": 10,
            "press_left_stick_button": 9,
            "x_button": 0,
            "o_button": 1,
            "triangle_button": 2,
            "square_button": 3,
            "start_button": 7,
            "select_button": 6,
            "lb_button": 4,
            "rb_button": 5,
            "dpad_hat": 0
        }

    def poll(self, callback):
        if self.controller:
            pygame.event.pump()

            def expo_curve(val, factor=2):
                return val * (abs(val) ** factor)

            freq_axis = -self.controller.get_axis(self.mapping.get("frequency_axis", 0))
            lfo_rate_axis = self.controller.get_axis(self.mapping.get("lfo_rate_axis", 3))

            dpad = self.controller.get_hat(self.mapping.get("dpad_hat", 0))

            controls = {
                # Analogico sinistro con curva esponenziale
                'frequency': expo_curve(freq_axis, factor=2),
                'freq_horizontal': self.controller.get_axis(self.mapping.get("freq_horizontal_axis", 1)),

                # Analogico destro con curva esponenziale
                'lfo_rate': (expo_curve(lfo_rate_axis, factor=2) + 1) * 10,
                'lfo_depth': (self.controller.get_axis(self.mapping.get("lfo_depth_axis", 4)) + 1) / 2,

                # Trigger analogici
                'lt': self.controller.get_axis(self.mapping.get("lt_axis", 2)),
                'rt': self.controller.get_axis(self.mapping.get("rt_axis", 5)),

                # Pressione analogici
                'press_right_stick': self.controller.get_button(self.mapping.get("press_right_stick_button", 10)),
                'press_left_stick': self.controller.get_button(self.mapping.get("press_left_stick_button", 9)),

                # Tasti frontali
                'x_press': self.controller.get_button(self.mapping.get("x_button", 0)),
                'o': self.controller.get_button(self.mapping.get("o_button", 1)),
                'triangle': self.controller.get_button(self.mapping.get("triangle_button", 2)),
                'square': self.controller.get_button(self.mapping.get("square_button", 3)),

                # Start/select
                'start': self.controller.get_button(self.mapping.get("start_button", 7)),
                'select': self.controller.get_button(self.mapping.get("select_button", 6)),

                # LB/RB
                'lb': self.controller.get_button(self.mapping.get("lb_button", 4)),
                'rb': self.controller.get_button(self.mapping.get("rb_button", 5)),
            }

            # Edge detection per D-Pad e X
            if dpad != self.last_dpad:
                if dpad == (0, 1): controls['dpad_up_toggle'] = True
                if dpad == (0, -1): controls['dpad_down_toggle'] = True
                if dpad == (-1, 0): controls['dpad_left_toggle'] = True
                if dpad == (1, 0): controls['dpad_right_toggle'] = True
            self.last_dpad = dpad

            if controls['x_press'] and not self.last_x_press:
                controls['x_toggle'] = True
            self.last_x_press = controls['x_press']

            # Chiama il callback con i controlli
            callback(controls)
