import tkinter as tk
from tkinter import ttk
from tkinter import filedialog, messagebox
import json


class SynthesizerGUI:
    def __init__(self, root, audio_engine, controller_manager):
        self.root = root
        self.audio_engine = audio_engine
        self.controller_manager = controller_manager

        self.root.title("NYABINGHI DUB SIREN")
        self.root.configure(bg="#222831")  # Sfondo scuro

        # Main frame con padding
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.main_frame.configure(style="Dark.TFrame")

        # Configura il ridimensionamento per la finestra principale
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        # Configura il ridimensionamento per il main_frame
        self.main_frame.grid_columnconfigure(0, weight=1)
        # Diamo peso alla riga dell'oscilloscopio per farlo espandere verticalmente
        self.main_frame.grid_rowconfigure(6, weight=1)

        # Titolo colorato personalizzato
        self.title_frame = tk.Frame(self.main_frame, bg="#222831")
        self.title_frame.grid(row=0, column=0, pady=(0, 10), columnspan=2)
        tk.Label(self.title_frame, text="NYABINGHI", fg="#D32F2F", bg="#222831", font=("Arial", 18, "bold")).pack(side=tk.LEFT)
        tk.Label(self.title_frame, text=" DUB ", fg="#FFD700", bg="#222831", font=("Arial", 18, "bold")).pack(side=tk.LEFT)
        tk.Label(self.title_frame, text="SIREN", fg="#228B22", bg="#222831", font=("Arial", 18, "bold")).pack(side=tk.LEFT)

        # Sezioni
        self._create_widgets()
        self._add_preset_buttons()
        self._setup_events()

    def _add_preset_buttons(self):
        self.preset_frame = ttk.Frame(self.main_frame)
        self.preset_frame.grid(row=10, column=0, pady=(10, 0), sticky=(tk.W, tk.E))
        self.save_preset_btn = ttk.Button(self.preset_frame, text="Salva preset", command=self._save_preset)
        self.save_preset_btn.pack(side=tk.LEFT, padx=5)
        self.load_preset_btn = ttk.Button(self.preset_frame, text="Carica preset", command=self._load_preset)
        self.load_preset_btn.pack(side=tk.LEFT, padx=5)

    def _create_widgets(self):
        # --- Sezione: Oscillatore ---
        self.osc_frame = ttk.LabelFrame(self.main_frame, text="Oscillator", padding="10")
        self.osc_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=5, pady=5)

        # Titolo colorato
        self.osc_frame.configure(style="Red.TLabelframe")

        ttk.Label(self.osc_frame, text="Volume:").grid(row=0, column=0, sticky=tk.W)
        self.volume_scale = ttk.Scale(self.osc_frame, from_=0, to=1, orient=tk.HORIZONTAL, command=self._on_volume, length=400)
        self.volume_scale.grid(row=0, column=1, sticky=tk.EW)
        self.volume_value = ttk.Label(self.osc_frame, text=f"{self.audio_engine.amplitude:.2f}")
        self.volume_value.grid(row=0, column=2, sticky=tk.W)
        self.volume_scale.set(self.audio_engine.amplitude)

        ttk.Label(self.osc_frame, text="Frequency (Hz):").grid(row=1, column=0, sticky=tk.W)
        self.freq_slider = ttk.Scale(self.osc_frame, from_=20, to=2000, orient=tk.HORIZONTAL, command=self._on_freq, length=400)
        self.freq_slider.grid(row=1, column=1, sticky=tk.EW)
        self.freq_value = ttk.Label(self.osc_frame, text=f"{self.audio_engine.frequency:.1f}")
        self.freq_value.grid(row=1, column=2, sticky=tk.W)
        self.freq_slider.set(self.audio_engine.frequency)

        # --- Sezione: Waveform ---
        self.wave_frame = ttk.LabelFrame(self.main_frame, text="Waveform", padding="10")
        self.wave_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), padx=5, pady=5)
        self.wave_frame.configure(style="Gold.TLabelframe")

        ttk.Label(self.wave_frame, text="Wave Types:").grid(row=0, column=0, sticky=tk.W)
        self.wave_types = ["sine", "square", "pulse", "sawtooth", "ramp", "triangle"]
        self.wave_type_var = tk.StringVar(value=self.audio_engine.wave_type)
        for idx, w in enumerate(self.wave_types):
            rb = ttk.Radiobutton(
                self.wave_frame, text=w.capitalize(),
                variable=self.wave_type_var,
                value=w,
                command=self._on_wave_type_change
            )
            rb.grid(row=0, column=1+idx, sticky=tk.W, padx=5)
        # Pulse width slider
        self.pulse_width_label = ttk.Label(self.wave_frame, text="Pulse Width:")
        self.pulse_width_slider = ttk.Scale(self.wave_frame, from_=0.05, to=0.95, orient=tk.HORIZONTAL, command=self._on_pulse_width, length=400)
        self.pulse_width_slider.set(getattr(self.audio_engine, "pulse_width", 0.5))
        self.pulse_width_label.grid(row=1, column=0, sticky=tk.W)
        self.pulse_width_slider.grid(row=1, column=1, sticky=tk.EW)
        self._update_pulse_width_visibility()

        # --- Sezione: Effetti ---
        self.effects_frame = ttk.LabelFrame(self.main_frame, text="Effects", padding="10")
        self.effects_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), padx=5, pady=5)
        self.effects_frame.configure(style="Green.TLabelframe")

        # Effetti toggles
        self.filter_type_var = tk.StringVar(value=self.audio_engine.effects_state['filter'])
        self.echo_var = tk.BooleanVar(value=self.audio_engine.effects_state['echo'])
        self.reverb_var = tk.BooleanVar(value=self.audio_engine.effects_state['reverb'])
        self.lfo_var = tk.BooleanVar(value=self.audio_engine.effects_state['lfo'])
        self.distortion_var = tk.BooleanVar(value=self.audio_engine.effects_state['distortion'])

        ttk.Label(self.effects_frame, text="Filter Type:").grid(row=0, column=0, sticky=tk.W)
        self.filter_menu = ttk.OptionMenu(self.effects_frame, self.filter_type_var, 'off', 'off', 'low_pass', 'high_pass', 'band_pass', command=self._on_filter_type_change)
        self.filter_menu.grid(row=0, column=1, sticky=tk.W)
        ttk.Checkbutton(self.effects_frame, text="Echo", variable=self.echo_var, command=self._toggle_echo).grid(row=0, column=2, sticky=tk.W)
        ttk.Checkbutton(self.effects_frame, text="Reverb", variable=self.reverb_var, command=self._toggle_reverb).grid(row=0, column=3, sticky=tk.W)
        ttk.Checkbutton(self.effects_frame, text="LFO", variable=self.lfo_var, command=self._toggle_lfo).grid(row=0, column=4, sticky=tk.W)
        ttk.Checkbutton(self.effects_frame, text="Distortion", variable=self.distortion_var, command=self._toggle_distortion).grid(row=0, column=5, sticky=tk.W)

        # Filter Params
        self.bp_freq_label = ttk.Label(self.effects_frame, text="Filter Freq:")
        self.bp_freq_slider = ttk.Scale(self.effects_frame, from_=100, to=5000, orient=tk.HORIZONTAL, command=self._on_filter_freq, length=400)
        self.bp_freq_value = ttk.Label(self.effects_frame, text=f"{self.audio_engine.effect_params['filter']['frequency']:.1f}")
        self.bp_q_label = ttk.Label(self.effects_frame, text="Filter Q:")
        self.bp_q_slider = ttk.Scale(self.effects_frame, from_=0.1, to=10, orient=tk.HORIZONTAL, command=self._on_filter_q, length=400)
        self.bp_q_value = ttk.Label(self.effects_frame, text=f"{self.audio_engine.effect_params['filter']['q']:.2f}")
        self.bp_freq_label.grid(row=1, column=0, sticky=tk.W)
        self.bp_freq_slider.grid(row=1, column=1, sticky=tk.EW)
        self.bp_freq_value.grid(row=1, column=2, sticky=tk.W)
        self.bp_q_label.grid(row=2, column=0, sticky=tk.W)
        self.bp_q_slider.grid(row=2, column=1, sticky=tk.EW)
        self.bp_q_value.grid(row=2, column=2, sticky=tk.W)

        # Echo Params
        self.echo_delay_label = ttk.Label(self.effects_frame, text="Echo Delay:")
        self.echo_delay_slider = ttk.Scale(self.effects_frame, from_=0.05, to=1.0, orient=tk.HORIZONTAL, command=self._on_echo_delay, length=400)
        self.echo_delay_value = ttk.Label(self.effects_frame, text=f"{self.audio_engine.effect_params['echo']['delay_time']:.2f}")
        self.echo_feedback_label = ttk.Label(self.effects_frame, text="Echo Feedback:")
        self.echo_feedback_slider = ttk.Scale(self.effects_frame, from_=0.0, to=0.95, orient=tk.HORIZONTAL, command=self._on_echo_feedback, length=400)
        self.echo_feedback_value = ttk.Label(self.effects_frame, text=f"{self.audio_engine.effect_params['echo']['feedback']:.2f}")
        self.echo_buffer_label = ttk.Label(self.effects_frame, text="Echo Buffer (s):")
        self.echo_buffer_slider = ttk.Scale(self.effects_frame, from_=0.1, to=5.0, orient=tk.HORIZONTAL, command=self._on_echo_buffer, length=400)
        self.echo_buffer_value = ttk.Label(self.effects_frame, text=f"{self.audio_engine.effect_params['echo']['buffer_size']:.1f}")
        self.echo_delay_label.grid(row=3, column=0, sticky=tk.W)
        self.echo_delay_slider.grid(row=3, column=1, sticky=tk.EW)
        self.echo_delay_value.grid(row=3, column=2, sticky=tk.W)
        self.echo_feedback_label.grid(row=4, column=0, sticky=tk.W)
        self.echo_feedback_slider.grid(row=4, column=1, sticky=tk.EW)
        self.echo_feedback_value.grid(row=4, column=2, sticky=tk.W)
        self.echo_buffer_label.grid(row=5, column=0, sticky=tk.W)
        self.echo_buffer_slider.grid(row=5, column=1, sticky=tk.EW)
        self.echo_buffer_value.grid(row=5, column=2, sticky=tk.W)
        

        self.echo_mix_label = ttk.Label(self.effects_frame, text="Echo Mix:")
        self.echo_mix_slider = ttk.Scale(self.effects_frame, from_=0.0, to=1.0, orient=tk.HORIZONTAL, command=self._on_echo_mix, length=400)
        self.echo_mix_value = ttk.Label(self.effects_frame, text=f"{self.audio_engine.effect_params['echo']['mix']:.2f}")
        self.echo_mix_label.grid(row=6, column=0, sticky=tk.W)
        self.echo_mix_slider.grid(row=6, column=1, sticky=tk.EW)
        self.echo_mix_value.grid(row=6, column=2, sticky=tk.W)

        # LFO Params
        self.lfo_freq_label = ttk.Label(self.effects_frame, text="LFO Freq:")
        self.lfo_freq_slider = ttk.Scale(self.effects_frame, from_=0.1, to=20, orient=tk.HORIZONTAL, command=self._on_lfo_freq, length=400)
        self.lfo_freq_value = ttk.Label(self.effects_frame, text=f"{self.audio_engine.effect_params['lfo']['frequency']:.2f}")
        self.lfo_amount_label = ttk.Label(self.effects_frame, text="LFO Amount:")
        self.lfo_amount_slider = ttk.Scale(self.effects_frame, from_=0.0, to=1.0, orient=tk.HORIZONTAL, command=self._on_lfo_amount, length=400)
        self.lfo_amount_value = ttk.Label(self.effects_frame, text=f"{self.audio_engine.effect_params['lfo']['amount']:.2f}")
        self.lfo_wave_label = ttk.Label(self.effects_frame, text="LFO Wave:")
        self.lfo_wave_var = tk.StringVar(value="sine")
        self.lfo_wave_menu = ttk.OptionMenu(self.effects_frame, self.lfo_wave_var, "sine", "sine", "square", "triangle", "sawtooth", "ramp", command=self._on_lfo_wave_change)
        self.lfo_freq_label.grid(row=7, column=0, sticky=tk.W)
        self.lfo_freq_slider.grid(row=7, column=1, sticky=tk.EW)
        self.lfo_freq_value.grid(row=7, column=2, sticky=tk.W)
        self.lfo_amount_label.grid(row=8, column=0, sticky=tk.W)
        self.lfo_amount_slider.grid(row=8, column=1, sticky=tk.EW)
        self.lfo_amount_value.grid(row=8, column=2, sticky=tk.W)
        self.lfo_wave_label.grid(row=9, column=0, sticky=tk.W)
        self.lfo_wave_menu.grid(row=9, column=1, sticky=tk.W)

        # Distortion Params
        self.dist_drive_label = ttk.Label(self.effects_frame, text="Drive:")
        self.dist_drive_slider = ttk.Scale(self.effects_frame, from_=1, to=100, orient=tk.HORIZONTAL, command=self._on_dist_drive, length=400)
        self.dist_drive_value = ttk.Label(self.effects_frame, text=f"{self.audio_engine.effect_params['distortion']['drive']:.1f}")
        self.dist_gain_label = ttk.Label(self.effects_frame, text="Gain:")
        self.dist_gain_slider = ttk.Scale(self.effects_frame, from_=0, to=1, orient=tk.HORIZONTAL, command=self._on_dist_gain, length=400)
        self.dist_gain_value = ttk.Label(self.effects_frame, text=f"{self.audio_engine.effect_params['distortion']['gain']:.2f}")
        self.dist_drive_label.grid(row=10, column=0, sticky=tk.W)
        self.dist_drive_slider.grid(row=10, column=1, sticky=tk.EW)
        self.dist_drive_value.grid(row=10, column=2, sticky=tk.W)
        self.dist_gain_label.grid(row=11, column=0, sticky=tk.W)
        self.dist_gain_slider.grid(row=11, column=1, sticky=tk.EW)
        self.dist_gain_value.grid(row=11, column=2, sticky=tk.W)

        # Set initial values
        self.bp_freq_slider.set(self.audio_engine.effect_params['filter']['frequency'])
        self.bp_q_slider.set(self.audio_engine.effect_params['filter']['q'])
        self.echo_delay_slider.set(self.audio_engine.effect_params['echo']['delay_time'])
        self.echo_feedback_slider.set(self.audio_engine.effect_params['echo']['feedback'])
        self.echo_buffer_slider.set(self.audio_engine.effect_params['echo']['buffer_size'])
        self.echo_mix_slider.set(self.audio_engine.effect_params['echo']['mix'])
        self.lfo_freq_slider.set(self.audio_engine.effect_params['lfo']['frequency'])
        self.lfo_amount_slider.set(self.audio_engine.effect_params['lfo']['amount'])
        self.dist_drive_slider.set(self.audio_engine.effect_params['distortion']['drive'])
        self.dist_gain_slider.set(self.audio_engine.effect_params['distortion']['gain'])

        # --- Sezione: ADSR Envelope ---
        self.adsr_frame = ttk.LabelFrame(self.main_frame, text="ADSR Envelope", padding="10")
        self.adsr_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), padx=5, pady=5)
        self.adsr_frame.configure(style="Gold.TLabelframe")

        # Attack
        self.attack_label = ttk.Label(self.adsr_frame, text="Attack (s):", font=("Arial", 12))
        self.attack_slider = ttk.Scale(self.adsr_frame, from_=0.01, to=2.0, orient=tk.HORIZONTAL, command=self._on_attack, length=400)
        self.attack_value = ttk.Label(self.adsr_frame, text="0.01", font=("Arial", 12))
        self.attack_label.grid(row=0, column=0, sticky=tk.W, padx=10, pady=8)
        self.attack_slider.grid(row=0, column=1, sticky=tk.EW, padx=10, pady=8)
        self.attack_value.grid(row=0, column=2, sticky=tk.W, padx=10)
        self.attack_slider.set(0.01)

        # Decay
        self.decay_label = ttk.Label(self.adsr_frame, text="Decay (s):", font=("Arial", 12))
        self.decay_slider = ttk.Scale(self.adsr_frame, from_=0.01, to=2.0, orient=tk.HORIZONTAL, command=self._on_decay, length=400)
        self.decay_value = ttk.Label(self.adsr_frame, text="0.5", font=("Arial", 12))
        self.decay_label.grid(row=1, column=0, sticky=tk.W, padx=10, pady=8)
        self.decay_slider.grid(row=1, column=1, sticky=tk.EW, padx=10, pady=8)
        self.decay_value.grid(row=1, column=2, sticky=tk.W, padx=10)
        self.decay_slider.set(0.5)

        # Sustain
        self.sustain_label = ttk.Label(self.adsr_frame, text="Sustain Level:", font=("Arial", 12))
        self.sustain_slider = ttk.Scale(self.adsr_frame, from_=0.0, to=1.0, orient=tk.HORIZONTAL, command=self._on_sustain, length=400)
        self.sustain_value = ttk.Label(self.adsr_frame, text="0.7", font=("Arial", 12))
        self.sustain_label.grid(row=2, column=0, sticky=tk.W, padx=10, pady=8)
        self.sustain_slider.grid(row=2, column=1, sticky=tk.EW, padx=10, pady=8)
        self.sustain_value.grid(row=2, column=2, sticky=tk.W, padx=10)
        self.sustain_slider.set(0.7)

        # Release
        self.release_label = ttk.Label(self.adsr_frame, text="Release (s):", font=("Arial", 12))
        self.release_slider = ttk.Scale(self.adsr_frame, from_=0.01, to=5.0, orient=tk.HORIZONTAL, command=self._on_release, length=400)
        self.release_value = ttk.Label(self.adsr_frame, text="1.0", font=("Arial", 12))
        self.release_label.grid(row=3, column=0, sticky=tk.W, padx=10, pady=8)
        self.release_slider.grid(row=3, column=1, sticky=tk.EW, padx=10, pady=8)
        self.release_value.grid(row=3, column=2, sticky=tk.W, padx=10)
        self.release_slider.set(1.0)

        # --- Sezione: Play/Stop ---
        self.play_frame = ttk.Frame(self.main_frame, padding="10")
        self.play_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), padx=5, pady=5)
        self.play_button = ttk.Button(self.play_frame, text="Play", command=self._toggle_play)
        self.play_button.grid(row=0, column=0, sticky=tk.EW, ipadx=20, ipady=5)
        self.play_button.configure(style="Green.TButton")

        

        # --- Sezione: Istruzioni Tastiera ---
        keyboard_instructions = (
            "Scorciatoie Tastiera:\n"
            "- P: Play/Stop\n"
            "- E: Attiva/Disattiva Echo\n"
            "- R: Attiva/Disattiva Reverb\n"
            "- D: Attiva/Disattiva Distortion\n"
            "- F: Attiva/Disattiva Filtro (Low Pass)\n"
            "- L: Attiva/Disattiva LFO\n"
            "- Freccia Su: Carica Preset\n"
            "- Freccia Giù: Salva Preset\n"
        )
        self.keyboard_instructions_frame = ttk.LabelFrame(self.main_frame, text="Keyboard Shortcuts", padding="10")
        self.keyboard_instructions_frame.grid(row=5, column=0, sticky=(tk.W, tk.E), padx=5, pady=(10,0))
        self.keyboard_instructions_frame.configure(style="Gold.TLabelframe")
        self.keyboard_instructions_label = ttk.Label(self.keyboard_instructions_frame, text=keyboard_instructions, justify=tk.LEFT, font=("Arial", 10))
        self.keyboard_instructions_label.grid(row=0, column=0, sticky=(tk.W, tk.E))

        # --- Sezione: Oscilloscopio ---
        self.scope_frame = ttk.LabelFrame(self.main_frame, text="Oscilloscope", padding="5")
        self.scope_frame.grid(row=6, column=0, sticky=(tk.W, tk.E), padx=5, pady=5)
        self.scope_canvas = tk.Canvas(self.scope_frame, width=300, height=150, bg="black")
        self.scope_canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        # Espansione
        self.scope_frame.rowconfigure(0, weight=1)
        self.scope_frame.columnconfigure(0, weight=1)

        # --- Styles reggae per titoli e pulsanti ---
        style = ttk.Style()
        style.configure("Dark.TFrame", background="#222831")
        style.configure("Red.TLabelframe.Label", foreground="#D32F2F", font=("Arial", 12, "bold"))
        style.configure("Gold.TLabelframe.Label", foreground="#FFBF00", font=("Arial", 12, "bold"))
        style.configure("Green.TLabelframe.Label", foreground="#228B22", font=("Arial", 12, "bold"))
        style.configure("Green.TButton", background="#228B22", foreground="white", font=("Arial", 12, "bold"))

    def _setup_events(self):
        self._update_oscilloscope()
        # Scorciatoie tastiera
        self.root.bind_all('<KeyPress-p>', self._on_play_key)
        self.root.bind_all('<KeyPress-P>', self._on_play_key)
        self.root.bind_all('<KeyPress-e>', lambda e: self._toggle_echo_key())
        self.root.bind_all('<KeyPress-E>', lambda e: self._toggle_echo_key())
        self.root.bind_all('<KeyPress-r>', lambda e: self._toggle_reverb_key())
        self.root.bind_all('<KeyPress-R>', lambda e: self._toggle_reverb_key())
        self.root.bind_all('<KeyPress-d>', lambda e: self._toggle_distortion_key())
        self.root.bind_all('<KeyPress-D>', lambda e: self._toggle_distortion_key())
        self.root.bind_all('<KeyPress-f>', lambda e: self._toggle_filter_key())
        self.root.bind_all('<KeyPress-F>', lambda e: self._toggle_filter_key())
        self.root.bind_all('<KeyPress-l>', lambda e: self._toggle_lfo_key())
        self.root.bind_all('<KeyPress-L>', lambda e: self._toggle_lfo_key())
        self.root.bind_all('<Up>', lambda e: self._load_preset())
        self.root.bind_all('<Down>', lambda e: self._save_preset())

    def _on_play_key(self, event):
        self._toggle_play()
        return "break"

    def _toggle_echo_key(self):
        self.echo_var.set(not self.echo_var.get())
        self._toggle_echo()

    def _toggle_reverb_key(self):
        self.reverb_var.set(not self.reverb_var.get())
        self._toggle_reverb()

    def _toggle_distortion_key(self):
        self.distortion_var.set(not self.distortion_var.get())
        self._toggle_distortion()

    def _toggle_lfo_key(self):
        self.lfo_var.set(not self.lfo_var.get())
        self._toggle_lfo()

    def _toggle_filter_key(self):
        # Alterna tra off e low_pass
        new_val = 'low_pass' if self.filter_type_var.get() == 'off' else 'off'
        self.filter_type_var.set(new_val)
        self._on_filter_type_change(new_val)

    def _get_preset_data(self):
        return {
            "frequency": self.freq_slider.get(),
            "volume": self.volume_scale.get(),
            "wave_type": self.wave_type_var.get(),
            "pulse_width": self.pulse_width_slider.get(),
            "effects": {
                "filter": {
                    "type": self.filter_type_var.get(),
                    "frequency": self.bp_freq_slider.get(),
                    "q": self.bp_q_slider.get()
                },
                "echo": {
                    "enabled": self.echo_var.get(),
                    "delay_time": self.echo_delay_slider.get(),
                    "feedback": self.echo_feedback_slider.get(),
                    "buffer_size": self.echo_buffer_slider.get(),
                    
                    "mix": self.echo_mix_slider.get()
                },
                "reverb": {
                    "enabled": self.reverb_var.get()
                },
                "lfo": {
                    "enabled": self.lfo_var.get(),
                    "frequency": self.lfo_freq_slider.get(),
                    "amount": self.lfo_amount_slider.get(),
                    "wave_type": self.lfo_wave_var.get()
                },
                "distortion": {
                    "enabled": self.distortion_var.get(),
                    "drive": self.dist_drive_slider.get(),
                    "gain": self.dist_gain_slider.get()
                }
            },
            "attack": self.attack_slider.get(),
            "decay": self.decay_slider.get(),
            "sustain": self.sustain_slider.get(),
            "release": self.release_slider.get()
        }

    def _apply_preset_data(self, data):
        try:
            self.freq_slider.set(data.get("frequency", 440))
            self.volume_scale.set(data.get("volume", 1.0))
            self.wave_type_var.set(data.get("wave_type", "sine"))
            self._on_wave_type_change()
            self.pulse_width_slider.set(data.get("pulse_width", 0.5))
            eff = data.get("effects", {})
            filter_data = eff.get("filter", {})
            self.filter_type_var.set(filter_data.get("type", "off"))
            self.bp_freq_slider.set(filter_data.get("frequency", 1000))
            self.bp_q_slider.set(filter_data.get("q", 1.0))
            self._on_filter_type_change(self.filter_type_var.get())
            echo = eff.get("echo", {})
            self.echo_var.set(echo.get("enabled", False))
            self.echo_delay_slider.set(echo.get("delay_time", 0.2))
            self.echo_feedback_slider.set(echo.get("feedback", 0.5))
            self.echo_buffer_slider.set(echo.get("buffer_size", 1.0))
            
            self.echo_mix_slider.set(echo.get("mix", 0.5))
            self._on_echo_buffer(self.echo_buffer_slider.get())
            reverb = eff.get("reverb", {})
            self.reverb_var.set(reverb.get("enabled", False))
            lfo = eff.get("lfo", {})
            self.lfo_var.set(lfo.get("enabled", False))
            self.lfo_freq_slider.set(lfo.get("frequency", 5.0))
            self.lfo_amount_slider.set(lfo.get("amount", 0.5))
            self.lfo_wave_var.set(lfo.get("wave_type", "sine"))
            self._on_lfo_wave_change(self.lfo_wave_var.get())
            distortion = eff.get("distortion", {})
            self.distortion_var.set(distortion.get("enabled", False))
            self.dist_drive_slider.set(distortion.get("drive", 1.0))
            self.dist_gain_slider.set(distortion.get("gain", 1.0))
            self.attack_slider.set(data.get("attack", 0.01))
            self.decay_slider.set(data.get("decay", 0.5))
            self.sustain_slider.set(data.get("sustain", 0.7))
            self.release_slider.set(data.get("release", 1.0))
        except Exception as e:
            messagebox.showerror("Errore preset", f"Errore nel caricamento del preset: {e}")

    def _save_preset(self):
        import os
        data = self._get_preset_data()
        # Assicurati che la cartella preset esista
        os.makedirs("preset", exist_ok=True)
        file_path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("Preset JSON", "*.json")], initialdir="preset")
        if file_path:
            # Se l'utente non ha scelto la cartella preset, forzala
            if not os.path.abspath(file_path).startswith(os.path.abspath("preset")):
                file_path = os.path.join("preset", os.path.basename(file_path))
            try:
                with open(file_path, "w") as f:
                    json.dump(data, f, indent=2)
            except Exception as e:
                messagebox.showerror("Errore salvataggio", f"Impossibile salvare il preset: {e}")

    def _load_preset(self):
        import os
        # Assicurati che la cartella preset esista
        os.makedirs("preset", exist_ok=True)
        file_path = filedialog.askopenfilename(filetypes=[("Preset JSON", "*.json")], initialdir="preset")
        if file_path:
            try:
                with open(file_path, "r") as f:
                    data = json.load(f)
                self._apply_preset_data(data)
            except Exception as e:
                messagebox.showerror("Errore caricamento", f"Impossibile caricare il preset: {e}")

    def _on_volume(self, value):
        self.audio_engine.amplitude = float(value)

    def _on_freq(self, value):
        self.audio_engine.frequency = float(value)
        self.freq_value.config(text=f"{float(value):.1f}")

    def _toggle_play(self):
        playing = self.audio_engine.toggle_playback()
        self.play_button.config(text="Stop" if playing else "Play")

    def _on_filter_type_change(self, filter_type):
        self.audio_engine.effects_state['filter'] = filter_type

    def _toggle_band_pass(self):
        self.audio_engine.toggle_effect('band_pass', self.band_pass_var.get())

    def _toggle_echo(self):
        self.audio_engine.toggle_effect('echo', self.echo_var.get())

    def _toggle_reverb(self):
        self.audio_engine.toggle_effect('reverb', self.reverb_var.get())

    def _toggle_lfo(self):
        self.audio_engine.toggle_effect('lfo', self.lfo_var.get())

    def _toggle_distortion(self):
        self.audio_engine.toggle_effect('distortion', self.distortion_var.get())

    def _on_wave_type_change(self):
        wave_type = self.wave_type_var.get()
        self.audio_engine.set_wave_type(wave_type)
        self._update_pulse_width_visibility()

    # --- Effect parameter handlers ---
    def _on_filter_freq(self, value):
        self.audio_engine.set_effect_param('filter', 'frequency', float(value))
        self.bp_freq_value.config(text=f"{float(value):.1f}")

    def _on_filter_q(self, value):
        self.audio_engine.set_effect_param('filter', 'q', float(value))
        self.bp_q_value.config(text=f"{float(value):.2f}")

    def _on_echo_delay(self, value):
        self.audio_engine.set_effect_param('echo', 'delay_time', float(value))
        self.audio_engine.echo.delay_samples = int(float(value) * self.audio_engine.sample_rate)
        self.echo_delay_value.config(text=f"{float(value):.2f}")

    def _on_echo_feedback(self, value):
        self.audio_engine.set_effect_param('echo', 'feedback', float(value))
        self.audio_engine.echo.feedback = float(value)
        self.echo_feedback_value.config(text=f"{float(value):.2f}")

    def _on_echo_buffer(self, value):
        buffer_size = float(value)
        self.audio_engine.set_effect_param('echo', 'buffer_size', buffer_size)
        self.echo_buffer_value.config(text=f"{buffer_size:.1f}")
        # Aggiorna il limite massimo dello slider del delay
        self.echo_delay_slider.config(to=buffer_size)
        if self.echo_delay_slider.get() > buffer_size:
            self.echo_delay_slider.set(buffer_size)

    

    def _on_echo_mix(self, value):
        self.audio_engine.set_effect_param('echo', 'mix', float(value))
        self.echo_mix_value.config(text=f"{float(value):.2f}")

    def _on_lfo_freq(self, value):
        self.audio_engine.set_effect_param('lfo', 'frequency', float(value))
        self.lfo_freq_value.config(text=f"{float(value):.2f}")

    def _on_lfo_amount(self, value):
        self.audio_engine.set_effect_param('lfo', 'amount', float(value))
        self.lfo_amount_value.config(text=f"{float(value):.2f}")

    def _on_lfo_wave_change(self, wave_type):
        self.audio_engine.set_effect_param('lfo', 'wave_type', wave_type)

    def _on_dist_drive(self, value):
        self.audio_engine.set_effect_param('distortion', 'drive', float(value))
        self.dist_drive_value.config(text=f"{float(value):.1f}")

    def _on_dist_gain(self, value):
        self.audio_engine.set_effect_param('distortion', 'gain', float(value))
        self.dist_gain_value.config(text=f"{float(value):.2f}")

    def _on_pulse_width(self, value):
        self.audio_engine.pulse_width = float(value)

    def _on_attack(self, value):
        self.audio_engine.attack_time = float(value)
        self.attack_value.config(text=f"{float(value):.2f}")

    def _on_decay(self, value):
        self.audio_engine.decay_time = float(value)
        self.decay_value.config(text=f"{float(value):.2f}")

    def _on_sustain(self, value):
        self.audio_engine.sustain_level = float(value)
        self.sustain_value.config(text=f"{float(value):.2f}")

    def _on_release(self, value):
        self.audio_engine.release_time = float(value)
        self.release_value.config(text=f"{float(value):.2f}")

    def _update_pulse_width_visibility(self):
        if self.wave_type_var.get() == "pulse":
            self.pulse_width_label.grid()
            self.pulse_width_slider.grid()
        else:
            self.pulse_width_label.grid_remove()
            self.pulse_width_slider.grid_remove()

    def _update_oscilloscope(self):
        buffer = self.audio_engine.get_last_buffer()
        width = self.scope_canvas.winfo_width()
        height = self.scope_canvas.winfo_height()
        self.scope_canvas.delete("all")

        if height <= 1 or width <= 1:  # Canvas non ancora visibile
            self.root.after(50, self._update_oscilloscope)
            return

        # Linea centrale
        self.scope_canvas.create_line(0, height / 2, width, height / 2, fill="gray50")

        if buffer is not None and len(buffer) > 0:
            points = []
            for i, sample in enumerate(buffer):
                x = (i / len(buffer)) * width
                y = (height / 2) - (sample * height / 2)
                points.extend([x, y])
            if len(points) > 2:
                self.scope_canvas.create_line(points, fill="#00FF00")  # Verde brillante

        self.root.after(50, self._update_oscilloscope)  # Aggiorna ogni 50ms
