import numpy as np
from .effects import LowPassFilter, HighPassFilter, BandPassFilter, Distortion, Echo, SimpleReverb, LFO


class AudioEngine:
    def __init__(self, sample_rate, buffer_size):
        self.sample_rate = sample_rate
        self.buffer_size = buffer_size
        
        # Parametri base
        self.frequency = 440.0
        self.amplitude = 0.5
        self.phase = 0.0
        
        # Inizializzazione effetti
        self.low_pass = LowPassFilter(sample_rate)
        self.high_pass = HighPassFilter(sample_rate)
        self.band_pass = BandPassFilter(sample_rate)
        self.distortion = Distortion()
        self.echo = Echo(sample_rate)
        self.reverb = SimpleReverb(sample_rate)
        self.lfo = LFO(sample_rate)
        
        # Stati degli effetti
        self.effects_state = {
            'filter': 'off',  # off, low_pass, high_pass, band_pass
            'distortion': False,
            'echo': False,
            'reverb': False,
            'lfo': False
        }
        
        # Parametri degli effetti
        self.effect_params = {
            'filter': {
                'frequency': 1000.0,
                'q': 1.0
            },
            'distortion': {
                'drive': 1.0,
                'gain': 1.0
            },
            'echo': {
                'delay_time': 0.3,
                'feedback': 0.5,
                'buffer_size': 1.0,
                'mix': 0.5
            },
            'lfo': {
                'frequency': 1.0,
                'amount': 0.5,  # ora può arrivare fino a 2.0
                'wave_type': 'sine'
            }
        }

        # ... altri parametri esistenti ...
        self.is_playing = False  # Nuovo parametro per lo stato di riproduzione
        self.wave_type = "sine"
        self.wave_type = "sine"  # Singola forma d'onda attiva
        self.pulse_width = 0.5  # Duty cycle per pulse/square
        self.phase_acc = 0.0  # Fase continua per oscillatore principale
        self.lfo_phase_acc = 0.0  # Fase continua per LFO

        # Parametri ADSR
        self.attack_time = 0.01
        self.decay_time = 0.5
        self.sustain_level = 0.7
        self.release_time = 1.0
        self.envelope_stage = "idle"
        self.envelope_level = 0.0
        self.time_in_stage = 0.0
        self.last_buffer = np.zeros(buffer_size)

    def toggle_playback(self):
        if self.envelope_stage in ["idle", "release"]:
            self.envelope_stage = "attack"
            self.time_in_stage = 0.0
            self.envelope_level = 0.0  # Azzera l'inviluppo per evitare click
            self.is_playing = True
        else:
            self.envelope_stage = "release"
            self.time_in_stage = 0.0
        return self.is_playing
        
    def set_wave_type(self, wave_type):
        """Imposta la forma d'onda attiva"""
        self.wave_type = wave_type

    def generate_wave(self, num_samples):
        if not self.is_playing and self.envelope_stage != "release":
            return np.zeros(num_samples)

        output = np.zeros(num_samples)
        phase = self.phase_acc

        # --- LFO FM modulation stabile ---
        freq = self.frequency
        lfo_active = self.effects_state.get('lfo', False)
        lfo_freq = self.effect_params['lfo']['frequency'] if lfo_active else 0.0
        lfo_amount = self.effect_params['lfo']['amount'] if lfo_active else 0.0
        lfo_wave_type = self.effect_params['lfo']['wave_type'] if lfo_active else 'sine'
        lfo_phase = self.lfo_phase_acc

        # Pre-calculate LFO phase increment
        lfo_phase_increment = lfo_freq / self.sample_rate if lfo_freq != 0 else 0

        phase_arr = np.zeros(num_samples)
        for i in range(num_samples):
            # Calcola valore LFO per questo campione
            if lfo_active:
                if lfo_wave_type == 'sine':
                    lfo_val = np.sin(2 * np.pi * lfo_phase)
                elif lfo_wave_type == 'square':
                    lfo_val = np.sign(np.sin(2 * np.pi * lfo_phase))
                elif lfo_wave_type == 'triangle':
                    lfo_val = 2 * np.abs(2 * (lfo_phase) - 1) - 1
                elif lfo_wave_type == 'sawtooth':
                    lfo_val = 2 * lfo_phase - 1
                elif lfo_wave_type == 'ramp':
                    lfo_val = 1 - 2 * lfo_phase
                else:
                    lfo_val = np.sin(2 * np.pi * lfo_phase)
            else:
                lfo_val = 0.0
            # Modula la frequenza base
            inst_freq = freq + lfo_val * freq * lfo_amount
            phase_arr[i] = phase
            phase += inst_freq / self.sample_rate
            phase = np.mod(phase, 1.0)
            lfo_phase += lfo_phase_increment  # Use pre-calculated increment
            lfo_phase = np.mod(lfo_phase, 1.0)
        self.phase_acc = phase
        self.lfo_phase_acc = lfo_phase

        # --- Generazione forma d'onda singola ---
        wave_name = self.wave_type
        if wave_name == "sine":
            output = np.sin(2 * np.pi * phase_arr)
        elif wave_name == "square":
            output = np.where(np.sin(2 * np.pi * phase_arr) >= 0, 1.0, -1.0)
        elif wave_name == "pulse":
            output = np.where(phase_arr < self.pulse_width, 1.0, -1.0)
        elif wave_name == "sawtooth":
            output = 2 * phase_arr - 1
        elif wave_name == "ramp":
            output = 1 - phase_arr * 2
        elif wave_name == "triangle":
            output = 2 * np.abs(2 * phase_arr - 1) - 1
        
        else:
            output = np.sin(2 * np.pi * phase_arr)
        output *= self.amplitude

        # --- ADSR Envelope ---
        envelope = np.zeros(num_samples)
        for i in range(num_samples):
            if self.envelope_stage == "attack":
                if self.attack_time > 0:
                    self.envelope_level += 1.0 / (self.attack_time * self.sample_rate)
                else:
                    self.envelope_level = 1.0
                if self.envelope_level >= 1.0:
                    self.envelope_level = 1.0
                    self.envelope_stage = "decay"
                    self.time_in_stage = 0.0
            elif self.envelope_stage == "decay":
                if self.decay_time > 0:
                    self.envelope_level -= (1.0 - self.sustain_level) / (self.decay_time * self.sample_rate)
                else:
                    self.envelope_level = self.sustain_level
                if self.envelope_level <= self.sustain_level:
                    self.envelope_level = self.sustain_level
                    self.envelope_stage = "sustain"
                    self.time_in_stage = 0.0
            elif self.envelope_stage == "sustain":
                self.envelope_level = self.sustain_level
            elif self.envelope_stage == "release":
                if self.release_time > 0:
                    self.envelope_level = max(0.0, self.envelope_level - self.envelope_level / (self.release_time * self.sample_rate))
                else:
                    self.envelope_level = 0.0
                if self.envelope_level <= 0.0:
                    self.envelope_level = 0.0
                    self.envelope_stage = "idle"
                    self.is_playing = False
            envelope[i] = self.envelope_level
            self.time_in_stage += 1.0 / self.sample_rate
        output *= envelope

        # Applica tutti gli effetti PRIMA dell'eco
        processed_wave = self.process_effects(output)

        # Applica l'eco come ultimo step (sempre attivo, mix può essere 0)
        self.echo.set_mix(self.effect_params['echo']['mix'])
        processed_wave = self.echo.process(processed_wave)

        self.last_buffer = processed_wave.copy()
        return np.clip(processed_wave, -1.0, 1.0)

    def process_effects(self, wave):
        """Applica SOLO gli effetti pre-echo (filtro, distorsione, lfo)"""
        processed = wave.copy()
        
        filter_type = self.effects_state.get('filter', 'off')
        if self.effects_state.get('distortion', False):
            distortion_params = self.effect_params['distortion']
            self.distortion.drive = distortion_params['drive']
            self.distortion.gain = distortion_params['gain']
            processed = self.distortion.process(processed)

        if filter_type != 'off':
            filter_params = self.effect_params['filter']
            if filter_type == 'low_pass':
                self.low_pass.center_freq = filter_params['frequency']
                self.low_pass.q = filter_params['q']
                processed = self.low_pass.process(processed)
            elif filter_type == 'high_pass':
                self.high_pass.center_freq = filter_params['frequency']
                self.high_pass.q = filter_params['q']
                processed = self.high_pass.process(processed)
            elif filter_type == 'band_pass':
                self.band_pass.center_freq = filter_params['frequency']
                self.band_pass.q = filter_params['q']
                processed = self.band_pass.process(processed)

        # Riverbero opzionale: se vuoi che sia post-eco, spostalo dopo l'eco in generate_wave
        if self.effects_state['reverb']:
            processed = self.reverb.process(processed)
        
        return np.clip(processed, -1.0, 1.0)  # Previene il clipping

    def set_effect_param(self, effect, param, value):
        """Imposta un parametro di un effetto"""
        if effect in self.effect_params and param in self.effect_params[effect]:
            self.effect_params[effect][param] = value
            # Aggiorna anche l'istanza Echo se necessario
            if effect == 'echo':
                if param == 'delay_time':
                    self.echo.delay_samples = int(float(value) * self.sample_rate)
                if param == 'feedback':
                    self.echo.feedback = float(value)
                if param == 'buffer_size':
                    self.echo.set_buffer_size(float(value))
                
                if param == 'mix':
                    self.echo.set_mix(float(value))

    def toggle_effect(self, effect, state=None):
        """Attiva/disattiva un effetto"""
        if effect == 'echo':
            # Invece di attivare/disattivare, porta il mix a 0 o al valore impostato con fade
            if state is None:
                # Toggle: se mix > 0, fade out; se mix == 0, fade in
                if self.effect_params['echo']['mix'] > 0:
                    self.echo.start_fade_out()
                    self.effect_params['echo']['mix'] = 0.0
                else:
                    target = self.effect_params['echo'].get('mix_target', 0.5)
                    self.echo.start_fade_in(target)
                    self.effect_params['echo']['mix'] = target
            else:
                if state:
                    target = self.effect_params['echo'].get('mix_target', 0.5)
                    self.echo.start_fade_in(target)
                    self.effect_params['echo']['mix'] = target
                else:
                    self.echo.start_fade_out()
                    self.effect_params['echo']['mix'] = 0.0
        elif effect in self.effects_state:
            if state is None:
                self.effects_state[effect] = not self.effects_state[effect]
            else:
                self.effects_state[effect] = bool(state)

    def get_last_buffer(self):
        return self.last_buffer