import numpy as np


def freq_to_midi(freq):
    """Convert frequency to MIDI note number"""
    return 69 + 12 * np.log2(freq / 440.0)

def midi_to_freq(midi):
    """Convert MIDI note number to frequency"""
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


class AudioParams:
    """Constants and default values"""
    SAMPLE_RATE = 96000
    BUFFER_SIZE = 2048
    DEFAULT_FREQUENCY = 440.0
    MIN_FREQUENCY = 20
    MAX_FREQUENCY = 20000
