import tkinter as tk
import sounddevice as sd
import numpy as np
from .gui import SynthesizerGUI


class SynthesizerApp:
    def __init__(self, root, audio_engine, controller_manager):
        self.root = root
        self.root.title("Sintetizzatore")
        self.audio_engine = audio_engine
        self.controller_manager = controller_manager

        self.gui = SynthesizerGUI(root, audio_engine, controller_manager)
        self.setup_audio()
        self.start_controller_polling()

    def setup_audio(self):
        self.stream = sd.OutputStream(
            channels=1,
            samplerate=self.audio_engine.sample_rate,
            blocksize=self.audio_engine.buffer_size,
            callback=self.audio_callback,
            latency="high",
            dtype=np.float32,
        )
        self.stream.start()

    def audio_callback(self, outdata, frames, time, status):
        if status:
            print(status)
        try:
            data = self.audio_engine.generate_wave(frames)
            outdata[:] = data.reshape(-1, 1)
        except Exception as e:
            print(f"Error in audio callback: {e}")
            outdata.fill(0)

    def start_controller_polling(self):
        def update_from_controller(controls):
            # Frequenza e LFO
            new_freq = 440 * (2 ** (controls["frequency"] * 2))
            self.audio_engine.frequency = new_freq
            self.gui.freq_slider.set(new_freq)
            self.audio_engine.set_effect_param('lfo', 'frequency', controls['lfo_rate'])
            self.gui.lfo_freq_slider.set(controls['lfo_rate'])
            self.audio_engine.set_effect_param('lfo', 'amount', controls['lfo_depth'])
            self.gui.lfo_amount_slider.set(controls['lfo_depth'])

            # Toggle effetti con D-Pad
            if controls.get('dpad_up_toggle'):
                self.gui.filter_type_var.set('low_pass' if self.gui.filter_type_var.get() != 'low_pass' else 'off')
                self.gui._on_filter_type_change(self.gui.filter_type_var.get())
            if controls.get('dpad_down_toggle'):
                self.gui.distortion_var.set(not self.gui.distortion_var.get())
                self.gui._toggle_distortion()
            if controls.get('dpad_left_toggle'):
                self.gui.echo_var.set(not self.gui.echo_var.get())
                self.gui._toggle_echo()
            if controls.get('dpad_right_toggle'):
                self.gui.lfo_var.set(not self.gui.lfo_var.get())
                self.gui._toggle_lfo()

            # Toggle suono con X
            if controls.get('x_toggle'):
                self.gui._toggle_play()

        def poll():
            self.controller_manager.poll(update_from_controller)
            self.root.after(10, poll)

        poll()
