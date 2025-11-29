#!/usr/bin/python3
import mido
import sys
import random
import time
import math

# --- CONFIGURATION ---
# IMPORTANT: Use the channel ID you used for the successful test (0 = Channel 1)
MIDI_CHAN = 0 
ROOT_KEY = 60 # C4
BPM = 100 
# ---------------------

# Minilogue XD CC Map (The parameters we control)
XD_CC = {
    'VCO1_PITCH': 34, # Used for detuning/wobble
    'VCO2_PITCH': 38,
    'CUTOFF': 74,     
    'RESONANCE': 71,
    'EG_ATTACK': 73,  
    'AMP_RELEASE': 80,
    'LFO_RATE': 24,   
    'REVERB': 86,     
    'VCO1_SHAPE': 36
}

# 1. MUSICAL STYLES (The Structure)
STYLES = {
    'Ambient_Drift': {
        'scale': [0, 2, 4, 7, 9], # Pentatonic (open, dreamy)
        'progression': [1, 5, 6, 4],
        'tempo': 65,
        'moods': {'Verse': 'Nebula', 'Chorus': 'Nebula_Bright'}
    },
    'Synthwave_Grid': {
        'scale': [0, 2, 3, 5, 7, 8, 10], # Minor
        'progression': [1, 6, 3, 7],
        'tempo': 130,
        'moods': {'Verse': 'Dark_Gated', 'Chorus': 'Power_Saw'}
    }
}

# 2. SOUND DESIGN PATCHES (The Textures)
PATCHES = {
    'Nebula':      {'CUTOFF': 40, 'RESONANCE': 20, 'AMP_RELEASE': 100, 'REVERB': 90, 'VCO1_SHAPE': 0},
    'Nebula_Bright':{'CUTOFF': 85, 'RESONANCE': 30, 'AMP_RELEASE': 80, 'REVERB': 90, 'VCO1_SHAPE': 20},
    'Dark_Gated':  {'CUTOFF': 45, 'RESONANCE': 80, 'EG_ATTACK': 0, 'AMP_RELEASE': 20, 'LFO_RATE': 50, 'VCO1_SHAPE': 127},
    'Power_Saw':   {'CUTOFF': 110, 'RESONANCE': 40, 'EG_ATTACK': 0, 'AMP_RELEASE': 40, 'LFO_RATE': 0, 'VCO1_SHAPE': 127}
}

# --- BRAIN CLASS ---
class SynthBrain:
    def __init__(self, midi_port):
        self.port = midi_port
        self.current = {k: 64 for k in XD_CC}
        self.target = {k: 64 for k in XD_CC}
        self.chaos_active = False # Flag for the wobble engine

    def set_mood(self, patch_name):
        if patch_name in PATCHES:
            print(f"   [BIO-BRAIN] Morphing to {patch_name}...")
            # Set all targeted parameters
            for param, val in PATCHES[patch_name].items():
                self.target[param] = val
        
            # Clear targets for chaos controls to prevent conflicts
            self.target['VCO1_PITCH'] = 64
            self.target['VCO2_PITCH'] = 64

    def update(self):
        # 1. Handle Chaos (VCO Wobble)
        if self.chaos_active:
            # Sine wave wobble on VCO2 PITCH for detune effect
            wobble_val = int(64 + 5 * math.sin(time.time() * 3.5)) # Wobbles 5 steps around the center (64)
            self.current['VCO2_PITCH'] = wobble_val
            self.send_cc('VCO2_PITCH', wobble_val)
        
        # 2. Handle Morphing (Regular Knobs)
        for param, target_val in self.target.items():
            current_val = self.current[param]
            if current_val != target_val:
                step = 1 if current_val < target_val else -1
                self.current[param] += step
                self.send_cc(param, self.current[param])

    def send_cc(self, param_name, value):
        """Sends a single CC message to the synth."""
        cc_num = XD_CC[param_name]
        msg = mido.Message('control_change', channel=MIDI_CHAN,
                           control=cc_num, value=value)
        self.port.send(msg)

# --- MUSIC LOGIC ---
def get_chord(degree, root, scale):
    """Generates a four-note chord from the scale degree."""
    deg_idx = degree - 1
    notes = []
    # Root, 3rd, 5th, 7th (using only notes from the selected scale)
    for off in [0, 2, 4, 6]: 
        idx = deg_idx + off
        oct_shift = idx // len(scale)
        note = root + scale[idx % len(scale)] + (oct_shift * 12)
        notes.append(note)
    # Use the bass note from the first note one octave down
    notes[0] = notes[0] - 12 
    return notes

def midi_to_name(midi_num):
    NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    return f"{NOTE_NAMES[midi_num % 12]}{midi_num // 12 - 1}"

def play_maestro():
    print("--- Minilogue Maestro V4 (Unified System) ---")
    
    # 1. Connect (Uses the successful 'SOUND' port)
    ports = mido.get_output_names()
    xd_port_name = next((p for p in ports if "SOUND" in p), None)
    
    if not xd_port_name:
        print("Error: Minilogue 'SOUND' port not found.")
        sys.exit(1)
        
    port = mido.open_output(xd_port_name)
    brain = SynthBrain(port)
    print(f"Connected successfully to: {xd_port_name} on Channel {MIDI_CHAN + 1}")

    # 2. Song Setup
    style_key = random.choice(list(STYLES.keys()))
    style = STYLES[style_key]
    bpm = style['tempo']
    beat_sec = 60.0 / bpm
    
    structure = ['Verse', 'Verse', 'Chorus', 'Bridge', 'Chorus', 'Outro']
    
    print(f"Composing: {style_key} | Tempo: {bpm} BPM")

    try:
        for section in structure:
            print(f"\n[{section.upper()}] - {style['moods'].get(section, 'Soft_Pad')}")
            
            # 3. Sound Design Strategy
            mood = style['moods'].get(section, 'Nebula')
            brain.set_mood(mood)
            
            # Activate Chaos for specific sections (e.g., Ambient or Bridge)
            brain.chaos_active = (section == 'Ambient_Drift' or section == 'Bridge')
            
            repeats = 2 if section == 'Chorus' else 1
            
            # 4. Musical Composition
            for _ in range(repeats):
                for degree in style['progression']:
                    
                    # Play Chord
                    notes = get_chord(degree, ROOT_KEY, style['scale'])
                    names = [midi_to_name(n) for n in notes]
                    print(f" Note On: {names}")
                    
                    vel = 110 if section == 'Chorus' else 80
                    for n in notes:
                        port.send(mido.Message('note_on', note=n, velocity=vel, channel=MIDI_CHAN))
                    
                    # 5. Hold Chord & MORPH KNOBS
                    steps = 50 # How many times per chord we update the knobs
                    step_time = (beat_sec * 4) / steps # Chord is 4 beats long
                    
                    for i in range(steps):
                        brain.update() # This runs the morphing and the chaos engine
                        time.sleep(step_time)
                    
                    # Note Off
                    for n in notes:
                        port.send(mido.Message('note_off', note=n, velocity=0, channel=MIDI_CHAN))
                        
    except KeyboardInterrupt:
        print("\nStopping...")
        # Emergency stop
        port.send(mido.Message('control_change', control=120, value=0, channel=MIDI_CHAN))
        port.close()

if __name__ == "__main__":
    play_maestro()