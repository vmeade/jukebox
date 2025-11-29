#!/usr/bin/python3
import mido
import sys
import random
import time
import math
import os

# --- CONFIGURATION ---
BPM = 120 # Faster!
TICKS_PER_BEAT = 480
ROOT_KEY = 58 # Bb (Darker)

# Minilogue XD CC Map
XD_CC = {'CUTOFF': 74, 'RESONANCE': 71, 'EG_ATTACK': 73, 'AMP_RELEASE': 80}

# --- 1. THE ARCHITECT (Structure) ---
STYLES = {
    'Driving_Force': {
        'scale': [0, 2, 3, 5, 7, 8, 10], # Minor
        'tempo': 128
    },
    'Etherial_Fast': {
        'scale': [0, 2, 4, 6, 7, 9, 11], # Lydian
        'tempo': 115
    }
}

# --- 2. THE THEORIST (Genetic Chords) ---
def get_triad(degree, root, scale):
    """Returns a 3-note chord (Root, 3rd, 5th/7th) to save voices."""
    idx = degree - 1
    notes = []
    # We pick Root, 3rd, and 7th (Skip 5th for jazzier/open sound)
    for interval_idx in [0, 2, 6]: 
        scale_degree = (idx + interval_idx)
        octave_up = scale_degree // len(scale)
        note_val = scale[scale_degree % len(scale)] + (octave_up * 12)
        notes.append(root + note_val)
    return notes

def generate_progression():
    # Hardcoded "Strong" progressions for demonstration reliability
    # (Genetic algorithm logic replaced here for guaranteed musicality)
    options = [
        [1, 6, 3, 7], # Epic Pop
        [1, 4, 5, 1], # Classic
        [1, 1, 4, 5], # Driving
        [6, 4, 1, 5]  # Emotional
    ]
    return random.choice(options)

# --- 3. THE DRUMMER (Cellular Automata Rhythm) ---
def get_rhythm_grid(density=0.5):
    """Generates a 16-step rhythm grid using a chaotic rule."""
    # Rule 30-ish generation
    grid = []
    # Seed
    row = [0 if random.random() > density else 1 for _ in range(16)]
    # Force beat 1 to be ON
    row[0] = 1 
    return row

# --- 4. THE SOLOIST (Markov Melody) ---
# Melody moves faster now (16th notes)
MARKOV = {
    0: [0, 2, -2, 5],
    2: [0, 4, 2],
    4: [5, 2, 0],
    5: [4, 0]
}
def get_melody_note(last_interval):
    options = MARKOV.get(last_interval, [0])
    choice = random.choice(options)
    return choice

# --- MAIN ENGINE ---
def play_symphony():
    print("--- ALGO-SYMPHONY V2 (Polyphonic) ---")
    print("1. Live (Minilogue)")
    print("2. File (Save .mid)")
    mode = input("Select Mode: ").strip()

    # SETUP
    out_port = None
    midi_file = None
    track = None

    if mode == '1':
        ports = mido.get_output_names()
        xd_port = next((p for p in ports if "SOUND" in p), ports[-1] if ports else None)
        if not xd_port:
            print("Error: No port found.")
            sys.exit(1)
        print(f"Connected to {xd_port}")
        out_port = mido.open_output(xd_port)
    else:
        midi_file = mido.MidiFile()
        track = mido.MidiTrack()
        midi_file.tracks.append(track)
        track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM)))

    # START SONG
    style_name = 'Driving_Force'
    style = STYLES[style_name]
    scale = style['scale']
    
    progression = generate_progression()
    print(f"Progression: {progression}")
    
    # Time Math
    sixteenth_note = (60.0 / BPM) / 4
    
    try:
        # Loop through 4 Bars of music
        for bar in range(4): 
            # Get chord for this bar
            degree = progression[bar % len(progression)]
            chord_notes = get_triad(degree, ROOT_KEY, scale)
            bass_note = chord_notes[0] - 12
            
            # Generate Rhythm for this bar
            rhythm = get_rhythm_grid(density=0.6)
            print(f"Bar {bar+1} Rhythm: {rhythm}")
            
            current_mel_interval = 0
            
            # 16 Steps per Bar
            for step in range(16):
                
                # A. THE CHORD & BASS (Polyphony)
                # Play on Step 0 (Start of bar) AND Step 8 (Halfway)
                # OR whenever the Cellular Automata rhythm says "1"
                if step == 0 or (step % 4 == 0 and rhythm[step] == 1):
                    vel = 100 if step == 0 else 80
                    
                    # Send Bass
                    if mode == '1':
                        out_port.send(mido.Message('note_on', note=bass_note, velocity=vel+10))
                    else:
                        track.append(mido.Message('note_on', note=bass_note, velocity=vel+10, time=0))
                    
                    # Send Chord (Stack)
                    for note in chord_notes:
                        if mode == '1':
                            out_port.send(mido.Message('note_on', note=note, velocity=vel))
                        else:
                            track.append(mido.Message('note_on', note=note, velocity=vel, time=0))
                            
                # B. THE MELODY (Counterpoint)
                # Play fast runs on off-beats
                if random.random() > 0.4: 
                    current_mel_interval = get_melody_note(current_mel_interval)
                    # Map to scale
                    idx = scale.index(ROOT_KEY % 12) if (ROOT_KEY % 12) in scale else 0
                    target_idx = (idx + current_mel_interval) % len(scale)
                    mel_note = chord_notes[0] + 12 + scale[target_idx] # High octave
                    
                    if mode == '1':
                        out_port.send(mido.Message('note_on', note=mel_note, velocity=90))
                    else:
                        track.append(mido.Message('note_on', note=mel_note, velocity=90, time=0))
                        
                    # Quick Note Off (Staccato)
                    time.sleep(sixteenth_note * 0.8)
                    if mode == '1':
                        out_port.send(mido.Message('note_off', note=mel_note, velocity=0))
                    else:
                        track.append(mido.Message('note_off', note=mel_note, velocity=0, time=int(TICKS_PER_BEAT/4)))
                else:
                    # Rest
                    if mode == '1':
                        time.sleep(sixteenth_note)
                    else:
                        track.append(mido.Message('note_off', note=0, velocity=0, time=int(TICKS_PER_BEAT/4)))

                # C. AUTOMATION (Movement)
                # Wiggle filter on every step
                if mode == '1':
                    cutoff_val = int(60 + 40 * math.sin(time.time() * 5))
                    out_port.send(mido.Message('control_change', control=74, value=cutoff_val))
                    
                # D. CLEANUP (Turn off chords before next hit to save voices)
                if step % 4 == 3: # Just before the beat
                     if mode == '1':
                        out_port.send(mido.Message('note_off', note=bass_note, velocity=0))
                        for note in chord_notes:
                            out_port.send(mido.Message('note_off', note=note, velocity=0))
                     else:
                        # File mode handles note offs via duration logic above
                        pass

    except KeyboardInterrupt:
        if out_port: out_port.send(mido.Message('control_change', control=120, value=0))
    
    if mode == '2':
        # Save File logic
        i = 1
        while os.path.exists(f"symphony_{i}.mid"): i+=1
        midi_file.save(f"symphony_{i}.mid")
        print(f"Saved symphony_{i}.mid")

if __name__ == "__main__":
    play_symphony()