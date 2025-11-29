#!/usr/bin/python3
import mido
import sys
import random
import time
import math
import os
import re

# --- CONFIGURATION ---
BPM = 110
TICKS_PER_BEAT = 480  # Standard MIDI resolution
ROOT_KEY = 60  # Middle C

# Minilogue XD CC Map (for Live Mode)
XD_CC = {
    'CUTOFF': 74, 'RESONANCE': 71, 'EG_ATTACK': 73, 'AMP_RELEASE': 80,
    'LFO_RATE': 24, 'REVERB': 86, 'VCO1_SHAPE': 36
}

# Musical Scales
SCALES = {
    'Major': [0, 2, 4, 5, 7, 9, 11],
    'Minor': [0, 2, 3, 5, 7, 8, 10],
    'Dorian': [0, 2, 3, 5, 7, 9, 10],
    'Lydian': [0, 2, 4, 6, 7, 9, 11]
}

# --- 1. THE ARCHITECT: GENERATIVE GRAMMAR ---
# Recursive rules to build song structure
GRAMMAR_RULES = {
    'SONG': [['INTRO', 'SECTION', 'SECTION', 'OUTRO']],
    'SECTION': [['VERSE', 'CHORUS'], ['VERSE', 'BRIDGE', 'CHORUS']],
    'VERSE': [['ThemeA', 'ThemeA'], ['ThemeA', 'ThemeB']],
    'CHORUS': [['PowerHook']],
    'INTRO': [['BuildUp']],
    'OUTRO': [['FadeOut']]
}

def generate_structure(symbol='SONG', recursion_depth=0):
    if symbol not in GRAMMAR_RULES or recursion_depth > 5:
        return [symbol]
    
    expansion = random.choice(GRAMMAR_RULES[symbol])
    result = []
    for sym in expansion:
        result.extend(generate_structure(sym, recursion_depth + 1))
    return result

# --- 2. THE THEORIST: GENETIC ALGORITHM ---
# Evolves chord progressions
def calculate_fitness(progression):
    """Scores a chord progression based on music theory rules."""
    score = 0
    # Rule 1: Start and End on Root (I) is good
    if progression[0] == 1: score += 10
    if progression[-1] == 1: score += 10
    
    # Rule 2: 5->1 (Perfect Cadence) is very good
    for i in range(len(progression) - 1):
        if progression[i] == 5 and progression[i+1] == 1:
            score += 5
            
    # Rule 3: Avoid repetition (1->1)
    for i in range(len(progression) - 1):
        if progression[i] == progression[i+1]:
            score -= 5
            
    return score

def evolve_chords(length=4, generations=50):
    # Initial Population
    population = [[random.choice([1, 2, 3, 4, 5, 6]) for _ in range(length)] for _ in range(10)]
    
    for _ in range(generations):
        # Selection (Sort by fitness)
        population.sort(key=calculate_fitness, reverse=True)
        top_half = population[:5]
        
        # Crossover & Mutation
        new_pop = []
        while len(new_pop) < 10:
            parent_a = random.choice(top_half)
            parent_b = random.choice(top_half)
            
            # Crossover (Mix parents)
            split = random.randint(1, length-1)
            child = parent_a[:split] + parent_b[split:]
            
            # Mutation (Random chance to change one chord)
            if random.random() < 0.2:
                mutate_idx = random.randint(0, length-1)
                child[mutate_idx] = random.choice([1, 4, 5, 6]) # Bias towards pop chords
                
            new_pop.append(child)
        population = new_pop
        
    return population[0] # Return the best progression

# --- 3. THE DRUMMER: CELLULAR AUTOMATA ---
# Generates rhythmic triggers
def generate_automata_rhythm(steps=16, rule=90):
    """Generates a 1D binary grid (Note On/Off)."""
    # Start with a single active cell in the center
    cells = [0] * steps
    cells[steps // 2] = 1
    
    history = []
    
    # Evolve for 8 iterations (measures)
    for _ in range(8):
        history.append(list(cells))
        new_cells = [0] * steps
        for i in range(steps):
            # Neighbors (wrap around)
            left = cells[(i - 1) % steps]
            center = cells[i]
            right = cells[(i + 1) % steps]
            
            # Rule 90 Logic: XOR of left and right
            if rule == 90:
                new_val = 1 if (left ^ right) else 0
            else:
                new_val = random.choice([0, 1]) # Chaos fallback
                
            new_cells[i] = new_val
        cells = new_cells
        
    return history

# --- 4. THE SOLOIST: MARKOV CHAIN ---
# Determines next note based on probability
MARKOV_MATRIX = {
    0: {0: 0.2, 2: 0.4, 4: 0.2, 7: 0.2},   # From Root, tend to go to 3rd
    2: {0: 0.3, 2: 0.1, 4: 0.4, 5: 0.2},   # From 3rd, go to 5th
    4: {2: 0.3, 4: 0.1, 7: 0.4, 0: 0.2},   # From 5th, go to Octave
    5: {4: 0.5, 0: 0.5},                   # From 6th, resolve down
    7: {4: 0.4, 0: 0.6}                    # From Octave, go home
}

def get_markov_note(current_interval):
    # Find closest interval in our matrix
    probs = MARKOV_MATRIX.get(current_interval, MARKOV_MATRIX[0])
    choices = list(probs.keys())
    weights = list(probs.values())
    return random.choices(choices, weights=weights, k=1)[0]

# --- 5. THE PERFORMER: STOCHASTIC PROCESS ---
def apply_humanization(velocity, timing_ms):
    """Applies Gaussian noise to velocity and timing."""
    # Normal Distribution: Mean=Velocity, StdDev=5
    human_vel = int(random.gauss(velocity, 5))
    human_vel = max(1, min(127, human_vel))
    
    # Timing jitter
    human_time = timing_ms + random.uniform(-0.01, 0.01)
    return human_vel, max(0, human_time)

# --- FILE MANAGEMENT ---
def get_next_filename(base="algo_song", ext="mid"):
    i = 1
    while os.path.exists(f"{base}_{i:03d}.{ext}"):
        i += 1
    return f"{base}_{i:03d}.{ext}"

# --- MAIN ENGINE ---
def main():
    print("--- ALGO-COMPOSER: The 5-Technique Engine ---")
    print("1. Live Performance (Minilogue)")
    print("2. Render to MIDI File")
    mode = input("Select Mode (1/2): ").strip()
    
    midi_out = None
    midi_file = None
    track = None
    
    # SETUP OUTPUT
    if mode == '1':
        ports = mido.get_output_names()
        xd_port = next((p for p in ports if "SOUND" in p), ports[-1] if ports else None)
        if not xd_port:
            print("No MIDI port found.")
            sys.exit(1)
        print(f"Connected Live to: {xd_port}")
        midi_out = mido.open_output(xd_port)
        
    elif mode == '2':
        fname = get_next_filename()
        midi_file = mido.MidiFile()
        track = mido.MidiTrack()
        midi_file.tracks.append(track)
        # Set Tempo
        track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM)))
        print(f"Rendering to file: {fname}...")
    
    # 1. ARCHITECT: Generate Song Map
    structure = generate_structure('SONG')
    print(f"\n[ARCHITECT] Structure generated: {structure}")
    
    scale = SCALES['Minor']
    
    try:
        current_time_cursor = 0 # For MIDI file delta times
        
        for section_idx, section in enumerate(structure):
            print(f"\n[{section}]")
            
            # 2. THEORIST: Evolve Chords for this section
            chord_progression = evolve_chords(length=4, generations=30)
            print(f"   [THEORIST] Evolved Chords: {chord_progression}")
            
            # 3. DRUMMER: Generate Rhythm Grid for this section
            rhythm_grid = generate_automata_rhythm(steps=16, rule=90)
            
            # Play the progression (each chord lasts 1 bar = 16 steps)
            for bar_idx, degree in enumerate(chord_progression):
                
                # Get rhythm for this bar from Automata history
                rhythm_pattern = rhythm_grid[bar_idx % len(rhythm_grid)]
                print(f"   [DRUMMER] Pattern: {rhythm_pattern}")
                
                # Build Chord Notes
                root_idx = (degree - 1)
                chord_notes = []
                for interval in [0, 2, 4]:
                    note = ROOT_KEY + scale[(root_idx + interval) % 7]
                    chord_notes.append(note)
                
                current_melody_interval = 0
                
                # LIVE PLAYBACK LOOP (16 steps per bar)
                step_duration = (60.0 / BPM) / 4 # 16th notes
                
                for step in range(16):
                    # 4. MARKOV SOLOIST
                    # If Automata says "1", play a melody note
                    if rhythm_pattern[step] == 1:
                        current_melody_interval = get_markov_note(current_melody_interval)
                        
                        # Map interval to actual note
                        scale_idx = (root_idx + current_melody_interval) % 7
                        note_val = ROOT_KEY + 12 + scale[scale_idx] # Melody an octave up
                        
                        # 5. PERFORMER (Humanization)
                        vel, dur = apply_humanization(90, step_duration)
                        
                        if mode == '1':
                            # Send LIVE
                            midi_out.send(mido.Message('note_on', note=note_val, velocity=vel))
                            # Also play bass note on beat 1
                            if step == 0:
                                midi_out.send(mido.Message('note_on', note=chord_notes[0]-12, velocity=100))
                            
                            time.sleep(dur)
                            midi_out.send(mido.Message('note_off', note=note_val, velocity=0))
                            if step == 0:
                                midi_out.send(mido.Message('note_off', note=chord_notes[0]-12, velocity=0))
                                
                        elif mode == '2':
                            # Write to FILE
                            # Note On
                            track.append(mido.Message('note_on', note=note_val, velocity=vel, time=int(TICKS_PER_BEAT/4)))
                            # Note Off (Simplification: immediate off for staccato feel in file)
                            track.append(mido.Message('note_off', note=note_val, velocity=0, time=0))
                            
                    else:
                        # Rest
                        if mode == '1':
                            time.sleep(step_duration)
                        elif mode == '2':
                            # Add time to delta, but no event
                            # For MIDI files, we handle rests by increasing the 'time' of the next event.
                            # To keep this simple, we insert a dummy message or accumulate delta.
                            # Here we insert a 0-velocity note off as a spacer
                            track.append(mido.Message('note_off', note=0, velocity=0, time=int(TICKS_PER_BEAT/4)))

    except KeyboardInterrupt:
        print("\nStopping...")
        if midi_out:
            midi_out.send(mido.Message('control_change', control=120, value=0))

    # SAVE FILE
    if mode == '2' and midi_file:
        midi_file.save(fname)
        print(f"File saved successfully: {fname}")

if __name__ == "__main__":
    main()