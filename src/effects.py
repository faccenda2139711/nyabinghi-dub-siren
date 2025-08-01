import numpy as np


class LowPassFilter:
    def __init__(self, sample_rate):
        self.sample_rate = sample_rate
        self._center_freq = 1000.0
        self._q = 1.0
        self.x1 = self.x2 = 0.0
        self.y1 = self.y2 = 0.0
        self.update_coefficients()

    @property
    def center_freq(self):
        return self._center_freq

    @center_freq.setter
    def center_freq(self, value):
        if self._center_freq != value:
            self._center_freq = value
            self.update_coefficients()

    @property
    def q(self):
        return self._q

    @q.setter
    def q(self, value):
        if self._q != value:
            self._q = value
            self.update_coefficients()

    def update_coefficients(self):
        w0 = 2 * np.pi * self._center_freq / self.sample_rate
        alpha = np.sin(w0) / (2 * self._q)
        cos_w0 = np.cos(w0)

        self.b0 = (1 - cos_w0) / 2
        self.b1 = 1 - cos_w0
        self.b2 = (1 - cos_w0) / 2
        self.a0 = 1 + alpha
        self.a1 = -2 * cos_w0
        self.a2 = 1 - alpha

    def process(self, input_signal):
        output = np.zeros_like(input_signal)
        for i in range(len(input_signal)):
            x0 = input_signal[i]
            y0 = (self.b0 / self.a0) * x0 + \
                 (self.b1 / self.a0) * self.x1 + \
                 (self.b2 / self.a0) * self.x2 - \
                 (self.a1 / self.a0) * self.y1 - \
                 (self.a2 / self.a0) * self.y2
            output[i] = y0
            self.x2 = self.x1
            self.x1 = x0
            self.y2 = self.y1
            self.y1 = y0
        return output

class HighPassFilter:
    def __init__(self, sample_rate):
        self.sample_rate = sample_rate
        self._center_freq = 1000.0
        self._q = 1.0
        self.x1 = self.x2 = 0.0
        self.y1 = self.y2 = 0.0
        self.update_coefficients()

    @property
    def center_freq(self):
        return self._center_freq

    @center_freq.setter
    def center_freq(self, value):
        if self._center_freq != value:
            self._center_freq = value
            self.update_coefficients()

    @property
    def q(self):
        return self._q

    @q.setter
    def q(self, value):
        if self._q != value:
            self._q = value
            self.update_coefficients()

    def update_coefficients(self):
        w0 = 2 * np.pi * self._center_freq / self.sample_rate
        alpha = np.sin(w0) / (2 * self._q)
        cos_w0 = np.cos(w0)

        self.b0 = (1 + cos_w0) / 2
        self.b1 = -(1 + cos_w0)
        self.b2 = (1 + cos_w0) / 2
        self.a0 = 1 + alpha
        self.a1 = -2 * cos_w0
        self.a2 = 1 - alpha

    def process(self, input_signal):
        output = np.zeros_like(input_signal)
        for i in range(len(input_signal)):
            x0 = input_signal[i]
            y0 = (self.b0 / self.a0) * x0 + \
                 (self.b1 / self.a0) * self.x1 + \
                 (self.b2 / self.a0) * self.x2 - \
                 (self.a1 / self.a0) * self.y1 - \
                 (self.a2 / self.a0) * self.y2
            output[i] = y0
            self.x2 = self.x1
            self.x1 = x0
            self.y2 = self.y1
            self.y1 = y0
        return output


class BandPassFilter:
    def __init__(self, sample_rate):
        self.sample_rate = sample_rate
        self._center_freq = 1000.0  # Frequenza centrale predefinita
        self._q = 1.0  # Fattore Q predefinito
        self.x1 = self.x2 = 0.0
        self.y1 = self.y2 = 0.0
        self.update_coefficients()

    @property
    def center_freq(self):
        return self._center_freq

    @center_freq.setter
    def center_freq(self, value):
        if self._center_freq != value:
            self._center_freq = value
            self.update_coefficients()

    @property
    def q(self):
        return self._q

    @q.setter
    def q(self, value):
        if self._q != value:
            self._q = value
            self.update_coefficients()

    def update_coefficients(self):
        w0 = 2 * np.pi * self._center_freq / self.sample_rate
        alpha = np.sin(w0) / (2 * self._q)
        cos_w0 = np.cos(w0)

        self.b0 = alpha
        self.b1 = 0.0
        self.b2 = -alpha
        self.a0 = 1 + alpha
        self.a1 = -2 * cos_w0
        self.a2 = 1 - alpha

    def process(self, input_signal):
        output = np.zeros_like(input_signal)
        for i in range(len(input_signal)):
            x0 = input_signal[i]
            y0 = (self.b0 / self.a0) * x0 + \
                 (self.b1 / self.a0) * self.x1 + \
                 (self.b2 / self.a0) * self.x2 - \
                 (self.a1 / self.a0) * self.y1 - \
                 (self.a2 / self.a0) * self.y2
            output[i] = y0
            # Shift buffer
            self.x2 = self.x1
            self.x1 = x0
            self.y2 = self.y1
            self.y1 = y0
        return output


class Distortion:
    def __init__(self, drive=1.0, gain=1.0):
        self.drive = drive  # Amount of distortion
        self.gain = gain    # Output gain

    def process(self, input_signal):
        # Simple waveshaping distortion
        distorted_signal = np.tanh(self.drive * input_signal)
        return self.gain * distorted_signal

class Echo:
    def __init__(self, sample_rate, delay_time=0.3, feedback=0.5, mix=0.5):
        self.sample_rate = sample_rate
        self.delay_samples = int(delay_time * sample_rate)
        self.feedback = feedback
        self.mix = mix
        self.mix_target = mix
        self.mix_interp_speed = 0.002  # Cambia max 0.002 per frame (~50ms su 48kHz)
        self._wait_zero_cross = False
        self._last_input = 0.0
        self.buffer = np.zeros(sample_rate) # Default a 1 secondo
        self.write_pos = 0

    def set_buffer_size(self, seconds):
        new_size = int(seconds * self.sample_rate)
        if new_size > 0 and new_size != len(self.buffer):
            self.buffer = np.zeros(new_size)
            self.write_pos = 0

    def set_mix(self, mix):
        # Imposta solo il target, l'interpolazione avviene in process
        self.mix_target = np.clip(mix, 0.0, 1.0)
        # Se il mix cambia bruscamente, attiva la modalità zero crossing
        self._wait_zero_cross = True

    def start_fade_in(self, target_mix=None, fill_value=None):
        # Imposta solo il target, l'interpolazione avviene in process
        if target_mix is not None:
            self.mix_target = np.clip(target_mix, 0.0, 1.0)
        self._wait_zero_cross = True

    def start_fade_out(self):
        self.mix_target = 0.0
        self._wait_zero_cross = True

    def process(self, input_signal):
        output = np.zeros_like(input_signal)
        if self.delay_samples <= 0:
            return input_signal.copy()

        for i in range(len(input_signal)):
            # Zero crossing: se richiesto, aspetta che il segnale attraversi lo zero prima di iniziare la transizione
            if self._wait_zero_cross:
                if (self._last_input <= 0.0 and input_signal[i] > 0.0) or (self._last_input >= 0.0 and input_signal[i] < 0.0):
                    self._wait_zero_cross = False
                else:
                    # Durante l'attesa, mantieni il mix attuale
                    read_pos = (self.write_pos - self.delay_samples + len(self.buffer)) % len(self.buffer)
                    delayed_sample = self.buffer[read_pos]
                    wet_signal = delayed_sample
                    output[i] = (1 - self.mix) * input_signal[i] + self.mix * wet_signal
                    self.buffer[self.write_pos] = input_signal[i] + self.feedback * delayed_sample
                    self.write_pos = (self.write_pos + 1) % len(self.buffer)
                    self._last_input = input_signal[i]
                    continue
            # Interpolazione del mix
            if abs(self.mix - self.mix_target) > self.mix_interp_speed:
                if self.mix < self.mix_target:
                    self.mix += self.mix_interp_speed
                    if self.mix > self.mix_target:
                        self.mix = self.mix_target
                else:
                    self.mix -= self.mix_interp_speed
                    if self.mix < self.mix_target:
                        self.mix = self.mix_target
            else:
                self.mix = self.mix_target
            read_pos = (self.write_pos - self.delay_samples + len(self.buffer)) % len(self.buffer)
            delayed_sample = self.buffer[read_pos]
            wet_signal = delayed_sample
            output[i] = (1 - self.mix) * input_signal[i] + self.mix * wet_signal
            self.buffer[self.write_pos] = input_signal[i] + self.feedback * delayed_sample
            self.write_pos = (self.write_pos + 1) % len(self.buffer)
            self._last_input = input_signal[i]
        return output


class SimpleReverb:
    def __init__(self, sample_rate):
        self.echoes = [
            Echo(sample_rate, delay_time=0.03, feedback=0.3),
            Echo(sample_rate, delay_time=0.07, feedback=0.2),
            Echo(sample_rate, delay_time=0.11, feedback=0.1),
        ]

    def process(self, input_signal):
        output = input_signal.copy()
        for echo in self.echoes:
            output += echo.process(input_signal)
        return output / (len(self.echoes) + 1)  # Normalizzazione


class LFO:
    def __init__(self, sample_rate):
        self.sample_rate = sample_rate
        self.frequency = 1.0  # 1 Hz default
        self.phase = 0.0
        self.wave_type = 'sine'  # sine, square, triangle, saw, pulse, ramp

    def process(self, num_samples):
        t = np.arange(num_samples) / self.sample_rate + self.phase
        if self.wave_type == 'sine':
            output = np.sin(2 * np.pi * self.frequency * t)
        elif self.wave_type == 'square':
            # Square ultra-morbida
            output = np.tanh(1.2 * np.sin(2 * np.pi * self.frequency * t))
        elif self.wave_type == 'triangle':
            output = 2 * np.abs(2 * ((t * self.frequency) % 1) - 1) - 1
        elif self.wave_type == 'saw':
            # Saw ultra-morbida
            output = np.tanh(0.7 * ((t * self.frequency % 1) * 2 - 1))
        elif self.wave_type == 'pulse':
            # Pulse ultra-morbida
            s = np.sin(2 * np.pi * self.frequency * t)
            output = np.tanh(1.2 * (s + 0.5)) - np.tanh(1.2 * (s - 0.5))
        elif self.wave_type == 'ramp':
            # Ramp ultra-morbida
            ramp = 1 - ((t * self.frequency) % 1) * 2
            output = np.tanh(0.7 * ramp)
        else:
            output = np.sin(2 * np.pi * self.frequency * t)

        if self.frequency > 0:
            self.phase = (self.phase + num_samples / self.sample_rate) % (1 / self.frequency)
        else:
            # Se la frequenza è zero, non aggiornare la fase per evitare divisione per zero
            self.phase = self.phase
        return output
