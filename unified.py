#!/usr/bin/python3
import mido
import sys
import random
import time

# --- CONFIGURATION ---
# IF THE HUNTER FOUND CHANNEL 1, SET THIS TO 0. 
# IF HUNTER FOUND CHANNEL 2, SET THIS TO 1.
MIDI_CHAN = 0 
BPM = 95
# ---------------------

# Minilogue XD CC Map
XD_CC = {
    'CUTOFF': 74,     'RESONANCE': 71,
    'EG_ATTACK': 73,  'EG_DECAY': 75,
    'EG_INT': 79,     'AMP_RELEASE': 80,
    'LFO_RATE': 24,   'LFO_INT': 26,
    'REVERB': 86,     'DELAY': 29,
    'VCO1_SHAPE': 36
}

STYLES = {
    'Pop_Anthem': {
        'scale': [0, 2, 4, 5, 7, 9, 11], 
        'progression': [1, 5, 6, 4],
        'tempo': 105,
        'moods': {'Verse': 'Soft_Pad', 'Chorus': 'Power_Saw'}
    },
    'Cyber_Noir': {
        'scale': [0, 2, 3, 5, 7, 8, 10], 
        'progression': [1, 6, 3, 7],
        'tempo': 85,
        'moods': {'Verse': 'Dark_Drone', 'Chorus': 'Acid_Lead'}
    }
}

PATCHES = {
    'Soft_Pad':  {'CUTOFF': 45, 'RESONANCE': 20, 'AMP_RELEASE': 80, 'REVERB': 90},
    'Power_Saw': {'CUTOFF': 110, 'RESONANCE': 40, 'AMP_RELEASE': 40, 'REVERB': 30},
    'Dark_Drone':{'CUTOFF': 30, 'RESONANCE': 60, 'AMP_RELEASE': 100, 'REVERB': 100},
    'Acid_Lead': {'CUTOFF': 85, 'RESONANCE': 95, 'AMP_RELEASE': 20, 'REVERB': 20}
}

NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

def midi_to_name(midi_num):
    return f"{NOTE_NAMES[midi_num % 12]}{midi_num // 12 - 1}"

class SynthBrain:
    def __init__(self, midi_port):
        self.port = midi_port
        self.current = {k: 64 for k in XD_CC}
        self.target = {k: 64 for k in XD_CC}

    def set_mood(self, patch_name):
        if patch_name in PATCHES:
            print(f"   [BIO-BRAIN] Morphing to {patch_name}...")
            for param, val in PATCHES[patch_name].items():
                self.target[param] = val

    def update(self):
        for param, target_val in self.target.items():
            current_val = self.current[param]
            if current_val != target_val:
                step = 1 if current_val < target_val else -1
                self.current[param] += step
                # Send CC to SPECIFIED CHANNEL
                msg = mido.Message('control_change', channel=MIDI_CHAN,
                                   control=XD_CC[param], value=self.current[param])
                self.port.send(msg)

def get_chord(degree, root, scale):
    deg_idx = degree - 1
    notes = []
    for off in [0, 2, 4]:
        idx = deg_idx + off
        oct_shift = idx // len(scale)
        note = root + scale[idx % len(scale)] + (oct_shift * 12)
        notes.append(note)
    notes.append(notes[0] - 12)
    return notes

def main():
    print("--- Minilogue Maestro V3 (Sound Port Fixed) ---")
    
    # --- CRITICAL FIX: FIND THE 'SOUND' PORT ---
    ports = mido.get_output_names()
    # Search for a port containing "SOUND"
    xd_port_name = next((p for p in ports if "SOUND" in p), None)
    
    if not xd_port_name:
        print("Error: Could not find Minilogue 'SOUND' port.")
        print("Ports found:", ports)
        sys.exit(1)
        
    print(f"Connected to: {xd_port_name}")
    port = mido.open_output(xd_port_name)
    brain = SynthBrain(port)

    style_key = random.choice(list(STYLES.keys()))
    style = STYLES[style_key]
    bpm = style['tempo']
    beat_sec = 60.0 / bpm
    root = 60
    structure = ['Verse', 'Verse', 'Chorus', 'Verse', 'Chorus', 'Outro']

    print(f"Now Playing: {style_key} | BPM: {bpm}")

    try:
        for section in structure:
            print(f"\n[{section.upper()}]")
            mood = style['moods'].get(section, 'Soft_Pad')
            brain.set_mood(mood)
            
            repeats = 2 if section == 'Chorus' else 1
            
            for _ in range(repeats):
                for degree in style['progression']:
                    notes = get_chord(degree, root - 12, style['scale'])
                    names = [midi_to_name(n) for n in notes]
                    print(f" Note On: {names}")
                    
                    vel = 100 if section == 'Chorus' else 70
                    for n in notes:
                        port.send(mido.Message('note_on', note=n, velocity=vel, channel=MIDI_CHAN))
                    
                    # Hold Chord & Morph Knobs
                    steps = 40
                    step_time = (beat_sec * 4) / steps
                    for i in range(steps):
                        brain.update()
                        time.sleep(step_time)
                    
                    for n in notes:
                        port.send(mido.Message('note_off', note=n, velocity=0, channel=MIDI_CHAN))
                        
    except KeyboardInterrupt:
        print("\nStopping...")
        # Send "All Sound Off" on the specific channel
        port.send(mido.Message('control_change', control=120, value=0, channel=MIDI_CHAN))
        port.close()

if __name__ == "__main__":
    main()