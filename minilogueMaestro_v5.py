#!/usr/bin/python3
import mido
import sys
import random
import time
import math

# --- CONFIGURATION ---
MIDI_CHAN = 0 
ROOT_KEY = 60 # C4
BPM = 100 
# ---------------------

XD_CC = {
    'VCO1_PITCH': 34, 'VCO2_PITCH': 38, 'CUTOFF': 74,     
    'RESONANCE': 71, 'EG_ATTACK': 73, 'AMP_RELEASE': 80,
    'LFO_RATE': 24, 'REVERB': 86, 'VCO1_SHAPE': 36, 'LFO_INT': 26
}

# --- STYLES and PROGRESSION VARIANTS ---
STYLES = {
    'Ambient_Drift': {
        'scale': [0, 2, 4, 7, 9], # Pentatonic (open, dreamy)
        'progressions': [[1, 5, 6, 4], [4, 1, 5, 1], [6, 4, 1, 5]], 
        'tempo': 65,
        'moods': {'Verse': 'Nebula', 'Chorus': 'Nebula_Bright', 'Bridge': 'Ambient_Sweep'}
    }
}

PATCHES = {
    'Nebula':      {'CUTOFF': 40, 'RESONANCE': 20, 'AMP_RELEASE': 100, 'REVERB': 90, 'VCO1_SHAPE': 0},
    'Nebula_Bright':{'CUTOFF': 85, 'RESONANCE': 30, 'AMP_RELEASE': 80, 'REVERB': 90, 'VCO1_SHAPE': 20},
    'Ambient_Sweep':{'CUTOFF': 20, 'RESONANCE': 60, 'AMP_RELEASE': 120, 'REVERB': 127, 'LFO_RATE': 15, 'LFO_INT': 60}
}

# --- HELPER FUNCTIONS (NOW IN GLOBAL SCOPE) ---

def midi_to_name(midi_num):
    NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
    return f"{NOTE_NAMES[midi_num % 12]}{midi_num // 12 - 1}"

def get_chord(degree, root, scale):
    """Generates a four-note chord from the scale degree."""
    deg_idx = degree - 1
    notes = []
    for off in [0, 2, 4, 6]: 
        idx = deg_idx + off
        oct_shift = idx // len(scale)
        note = root + scale[idx % len(scale)] + (oct_shift * 12)
        notes.append(note)
    notes[0] = notes[0] - 12 # Bass note down an octave
    return notes

# Simple Markov transition map for the melody
MELODY_MEMORY = {
    'rest': [0, 2, -2, 'rest'], 
    0:      [2, 3, -2, -3],      
    2:      [0, -2, 5],          
    -2:     [0, 2, -5]
}

def play_second_voice(port, scale, root, last_interval, beat_sec):
    """Generates a simple melody note based on the last movement (Markov)."""
    
    next_interval_choice = MELODY_MEMORY.get(last_interval, [0, 2, -2, 'rest'])
    weighted_choice = next_interval_choice + [0] * 3 
    next_action = random.choice(weighted_choice)
    
    if next_action == 'rest':
        return 'rest', last_interval
        
    base_note = root + 12
    
    # We cheat here: we just use the scale indices relative to the base note
    note_idx = (scale.index(root % 12) + next_action)
    
    octave_shift = note_idx // len(scale) 
    note_idx = note_idx % len(scale)
    
    melody_note = base_note + scale[note_idx] + (octave_shift * 12)
    
    port.send(mido.Message('note_on', channel=MIDI_CHAN, note=melody_note, velocity=90))
    time.sleep(0.1 * beat_sec) # Short duration
    port.send(mido.Message('note_off', channel=MIDI_CHAN, note=melody_note, velocity=0))
    
    return melody_note, next_action


# --- BRAIN CLASS ---
class SynthBrain:
    def __init__(self, midi_port):
        self.port = midi_port
        self.current = {k: 64 for k in XD_CC}
        self.target = {k: 64 for k in XD_CC}
        self.chaos_active = False
        self.update_count = 0
        self.current_mood = 'Nebula' # Store mood name for printing

    def set_mood(self, patch_name):
        if patch_name in PATCHES:
            print(f"   [BIO-BRAIN] Morphing to {patch_name}...")
            self.current_mood = patch_name # Update mood name
            for param, val in PATCHES[patch_name].items():
                self.target[param] = val
            self.target['VCO1_PITCH'] = 64
            self.target['VCO2_PITCH'] = 64

    def update(self):
        self.update_count += 1
        
        # 1. Handle Chaos (Wobble)
        if self.chaos_active:
            wobble_val = int(64 + 5 * math.sin(time.time() * 3.5))
            self.current['VCO2_PITCH'] = wobble_val
            self.send_cc('VCO2_PITCH', wobble_val)
        
        # 2. Handle Morphing & Visualization
        viz_data = {}
        for param, target_val in self.target.items():
            current_val = self.current[param]
            if current_val != target_val:
                step = 1 if current_val < target_val else -1
                self.current[param] += step
                self.send_cc(param, self.current[param])
            
            # Collect data for printing if the parameter is actively controlled by the patch
            if param in PATCHES.get(self.current_mood, {}):
                 viz_data[param] = self.current[param]

        # Print Knob States every 10 updates (approx 0.5 - 1 second)
        if self.update_count % 10 == 0 and viz_data:
            # Only show parameters that are actively morphing or controlled by the current patch
            visuals = [f"{k}: {v:03}" for k, v in viz_data.items()]
            print(f"   [KNOB STATE] {', '.join(visuals)}", end='\r')

    def send_cc(self, param_name, value):
        cc_num = XD_CC[param_name]
        msg = mido.Message('control_change', channel=MIDI_CHAN,
                           control=cc_num, value=value)
        self.port.send(msg)

# --- MAIN LOGIC ---

def play_maestro():
    print("--- Minilogue Maestro V6 (Finalized) ---")
    
    ports = mido.get_output_names()
    xd_port_name = next((p for p in ports if "SOUND" in p), None)
    
    if not xd_port_name:
        print("Error: Minilogue 'SOUND' port not found.")
        sys.exit(1)
        
    port = mido.open_output(xd_port_name)
    brain = SynthBrain(port)
    print(f"Connected to: {xd_port_name} on Channel {MIDI_CHAN + 1}")

    style_key = random.choice(list(STYLES.keys()))
    style = STYLES[style_key]
    bpm = style['tempo']
    beat_sec = 60.0 / bpm
    structure = ['Verse', 'Verse', 'Chorus', 'Bridge', 'Chorus', 'Outro']
    
    melody_last_interval = 'rest' 
    
    print(f"Composing: {style_key} | Tempo: {bpm} BPM")
    time.sleep(1)

    try:
        for section in structure:
            # Clear the knob state line on section change
            print("\n" + " " * 80, end='\r') 
            print(f"[{section.upper()}]")
            
            # 1. Structural Variability (LLM-like choice)
            current_progression = random.choice(style['progressions'])
            print(f"   [STRUCTURE] Progression chosen: {current_progression}")
            
            mood = style['moods'].get(section, 'Nebula')
            brain.set_mood(mood)
            brain.chaos_active = (section == 'Bridge')

            repeats = 1
            
            for _ in range(repeats):
                for chord_idx, degree in enumerate(current_progression):
                    
                    # 2. Play Chord (Voice 1)
                    notes = get_chord(degree, ROOT_KEY, style['scale'])
                    
                    vel = 100 if section == 'Chorus' else 75
                    for n in notes:
                        port.send(mido.Message('note_on', note=n, velocity=vel, channel=MIDI_CHAN))
                    
                    # 3. Hold Chord, Morph Knobs, and Play Melody (4 Beats)
                    steps_per_beat = 20 
                    total_steps = 4 * steps_per_beat
                    step_time = beat_sec / steps_per_beat
                    
                    for i in range(total_steps):
                        brain.update() # Runs morphing/chaos and visualization

                        # Play Second Voice on even beats (i.e., every 20 steps is one beat)
                        if i % steps_per_beat == 0 and i > 0 and section not in ['Outro']:
                            melody_note, melody_last_interval = play_second_voice(
                                port, style['scale'], notes[0], melody_last_interval, beat_sec
                            )
                            # Print confirmation
                            if melody_note != 'rest':
                                print(f"   [VOICE 2] Note: {midi_to_name(melody_note)}", end='\r')

                        time.sleep(step_time)
                    
                    # Note Off
                    for n in notes:
                        port.send(mido.Message('note_off', note=n, velocity=0, channel=MIDI_CHAN))
                        
    except KeyboardInterrupt:
        print("\nStopping...")
        port.send(mido.Message('control_change', control=120, value=0, channel=MIDI_CHAN))
        port.close()

if __name__ == "__main__":
    play_maestro()