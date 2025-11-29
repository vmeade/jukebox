#!/usr/bin/python3
import mido
import sys
import random
import time

# --- CONFIGURATION ---
# 1=Piano, 19=Organ, 50=Strings, 82=Sawtooth Lead
try:
    USER_INSTRUMENT = int(sys.argv[1])
except IndexError:
    USER_INSTRUMENT = 1

BPM = 100
# ---------------------

# Define "Styles" with specific rules
STYLES = {
    'Pop_Anthem': {
        'scale': [0, 2, 4, 5, 7, 9, 11], # Major
        'progression': [1, 5, 6, 4],     # Classic 4-chord loop (I-V-vi-IV)
        'tempo': 110,
        'velocity_base': 90,
        'density': 0.7
    },
    'Sad_Ballad': {
        'scale': [0, 2, 3, 5, 7, 8, 10], # Natural Minor
        'progression': [1, 6, 3, 7],     # i - VI - III - VII
        'tempo': 75,
        'velocity_base': 70,
        'density': 0.4
    },
    'Jazz_Lounge': {
        'scale': [0, 2, 3, 5, 7, 9, 10], # Dorian
        'progression': [2, 5, 1, 6],     # ii - V - I - vi
        'tempo': 90,
        'velocity_base': 80,
        'density': 0.6
    },
    'Cinematic': {
        'scale': [0, 2, 4, 6, 7, 9, 11], # Lydian (Spacey)
        'progression': [1, 2, 1, 5],     # I - II - I - V
        'tempo': 60,
        'velocity_base': 60,
        'density': 0.9
    }
}

NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

def midi_to_name(midi_num):
    return f"{NOTE_NAMES[midi_num % 12]}{midi_num // 12 - 1}"

# --- PORT CONNECTION ---
try:
    output_ports = mido.get_output_names()
    if not output_ports:
        print("Error: No MIDI ports found.")
        sys.exit(1)
    target_port = output_ports[-1]
    print(f"Connected to: {target_port}")
    port = mido.open_output(target_port)
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)

def get_chord_notes(degree, root_note, scale_intervals):
    """
    Builds a chord based on the scale degree (1-7).
    E.g., Degree 1 in C Major = C E G
    """
    # Convert 1-based degree to 0-based index
    deg_idx = (degree - 1)
    
    # Base note of the chord within the scale
    chord_root_interval = scale_intervals[deg_idx % len(scale_intervals)]
    chord_root_midi = root_note + chord_root_interval
    
    notes = []
    # Build a triad (Root, 3rd, 5th) relative to scale
    # We cheat slightly by mapping strictly to scale indices to stay "in key"
    offsets = [0, 2, 4] # Indices in the scale array
    
    for off in offsets:
        target_idx = (deg_idx + off)
        # Calculate octave wrap
        octave_shift = target_idx // len(scale_intervals)
        real_idx = target_idx % len(scale_intervals)
        
        interval = scale_intervals[real_idx]
        notes.append(root_note + interval + (octave_shift * 12))
        
    return notes

def play_structured_song(style_name):
    style = STYLES[style_name]
    print(f"\n>>> STARTING SONG | Style: {style_name} | BPM: {style['tempo']} <<<")
    
    port.send(mido.Message('program_change', program=USER_INSTRUMENT-1))
    
    # Song State
    root_key = 60 # C4
    beat_time = 60.0 / style['tempo']
    
    # Structure: Verse -> Chorus -> Verse -> Chorus -> Outro
    structure = ['Verse', 'Verse', 'Chorus', 'Verse', 'Chorus', 'Outro']
    
    try:
        for section in structure:
            print(f"\n--- SECTION: {section} ---")
            
            # Define Section Dynamics
            if section == 'Chorus':
                volume_boost = 20
                repeats = 2 # Repeat the progression twice
            elif section == 'Outro':
                volume_boost = -20
                repeats = 1
            else: # Verse
                volume_boost = 0
                repeats = 2

            # Loop through the chord progression
            for _ in range(repeats):
                for degree in style['progression']:
                    
                    # 1. Build the Chord (The "Pad")
                    chord_notes = get_chord_notes(degree, root_key - 12, style['scale'])
                    
                    velocity = max(0, min(127, style['velocity_base'] + volume_boost))
                    
                    display_notes = [midi_to_name(n) for n in chord_notes]
                    print(f"Chord {degree} [{section}]: {display_notes}")

                    # Play Chord
                    for n in chord_notes:
                        port.send(mido.Message('note_on', note=n, velocity=velocity))
                    
                    # 2. Arpeggiator / Melody Logic (While chord holds)
                    # We hold the chord for 4 beats (1 bar)
                    # We subdivide into 4 quarter notes
                    for beat in range(4):
                        
                        # "Improvise" a melody note on top?
                        if random.random() < style['density']:
                            # Pick a note from the chord or the scale
                            if random.random() > 0.5:
                                melody_note = random.choice(chord_notes) + 12 # One octave up
                            else:
                                # Random scale walk
                                melody_note = root_key + random.choice(style['scale']) + 12
                            
                            mel_vel = velocity + 15
                            port.send(mido.Message('note_on', note=melody_note, velocity=mel_vel))
                            time.sleep(beat_time * 0.8)
                            port.send(mido.Message('note_off', note=melody_note, velocity=0))
                            time.sleep(beat_time * 0.2)
                        else:
                            # Rest
                            time.sleep(beat_time)

                    # Stop Chord
                    for n in chord_notes:
                        port.send(mido.Message('note_off', note=n, velocity=0))
            
    except KeyboardInterrupt:
        print("\nEnding song...")
        for n in range(128):
            port.send(mido.Message('note_off', note=n, velocity=0))
        port.close()

if __name__ == "__main__":
    # Pick a random style or hardcode one
    chosen_style = random.choice(list(STYLES.keys()))
    play_structured_song(chosen_style)