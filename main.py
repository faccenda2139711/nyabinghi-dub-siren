import tkinter as tk
from src.__init__ import SynthesizerApp
from src.audio_engine import AudioEngine
from src.controller import ControllerManager
from src.utils import AudioParams


def main():
    root = tk.Tk()

    # Inizializza i componenti
    audio_engine = AudioEngine(
        sample_rate=AudioParams.SAMPLE_RATE,
        buffer_size=AudioParams.BUFFER_SIZE
    )
    controller_manager = ControllerManager()

    # Crea l'interfaccia grafica
    app = SynthesizerApp(root, audio_engine, controller_manager)

    # Sincronizza lo stato del toggle eco con il mix effettivo
    if hasattr(app, 'gui'):
        gui = app.gui
    else:
        gui = app  # Se SynthesizerApp è direttamente la GUI

    if not gui.echo_var.get():
        audio_engine.set_effect_param('echo', 'mix', 0.0)
    else:
        audio_engine.set_effect_param('echo', 'mix', gui.echo_mix_slider.get())

    # Avvia l'applicazione
    root.mainloop()


if __name__ == "__main__":
    main()
