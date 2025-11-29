#!/usr/bin/python3
import mido
import sys
import random
import time
import math
import os

# --- 1. THE DNA LAB (The Gears of Variation) ---

class MusicalDNA:
    def __init__(self):
        # GEAR 1: TEMPO & KEY
        self.bpm = random.randint(80, 135)
        self.root_key = random.randint(48, 62) # C3 to D4 range
        
        # GEAR 2: THE MODE (The emotional color)
        self.scales_lib = {
            'Aeolian (Sad)':    [0, 2, 3, 5, 7, 8, 10],
            'Dorian (Groovy)':  [0, 2, 3, 5, 7, 9, 10],
            'Phrygian (Dark)':  [0, 1, 3, 5, 7, 8, 10],
            'Lydian (Dreamy)':  [0, 2, 4, 6, 7, 9, 11],
            'Mixolydian (Rock)': [0, 2, 4, 5, 7, 9, 10],
            'Ionian (Happy)':   [0, 2, 4, 5, 7, 9, 11]
        }
        self.mode_name = random.choice(list(self.scales_lib.keys()))
        self.scale = self.scales_lib[self.mode_name]
        
        # GEAR 3: THE SOUND PROFILE (Synth Texture)
        # Decides how the synth should behave for this entire track
        self.texture_type = random.choice(['Pluck', 'Sweep', 'Wobble', 'Static'])
        self.base_cutoff = random.randint(30, 60)
        self.lfo_speed = random.choice([0.1, 2.0, 6.0])
        
        # GEAR 4: PROGRESSION GENERATOR (The most important gear)
        # Instead of hardcoded chords, we generate them based on the mode.
        self.progressions = {
            'Static':    [1, 1, 1, 1],
            'Rising':    self.generate_progression('safe'),
            'Narrative': self.generate_progression('story'),
            'Anthem':    self.generate_progression('epic'),
            'Tension':   self.generate_progression('unstable')
        }

    def generate_progression(self, vibe):
        """Generates a 4-chord loop based on the desired vibe."""
        prog = []
        if vibe == 'safe':
            # I - V - I - V type stuff
            prog = [1, 5, 1, 5]
        elif vibe == 'epic':
            # Starts strong, moves to IV or VI
            prog = [random.choice([1, 6]), random.choice([4, 5]), 1, 5]
        elif vibe == 'story':
            # Standard pop movements
            choices = [1, 4, 5, 6, 3]
            prog = [random.choice(choices) for _ in range(4)]
        elif vibe == 'unstable':
            # Weird intervals (ii, iii, vii)
            choices = [2, 3, 6, 7]
            prog = [random.choice(choices) for _ in range(4)]
        
        # Ensure it's not totally random chaos (smooth voice leading check could go here)
        return prog

    def __str__(self):
        return f"{self.mode_name} @ {self.bpm} BPM | Texture: {self.texture_type}"


# --- 2. THE ARCHITECT (Structure Calculation) ---

STRUCTURE_TEMPLATE = [
    {'name': 'INTRO',    'weight': 0.10, 'intensity': 0.2, 'prog': 'Static'},
    {'name': 'BUILD',    'weight': 0.10, 'intensity': 0.5, 'prog': 'Rising'},
    {'name': 'VERSE 1',  'weight': 0.15, 'intensity': 0.6, 'prog': 'Narrative'},
    {'name': 'CHORUS 1', 'weight': 0.10, 'intensity': 0.9, 'prog': 'Anthem'},
    {'name': 'VERSE 2',  'weight': 0.15, 'intensity': 0.6, 'prog': 'Narrative'},
    {'name': 'CHORUS 2', 'weight': 0.15, 'intensity': 1.0, 'prog': 'Anthem'},
    {'name': 'BRIDGE',   'weight': 0.10, 'intensity': 0.4, 'prog': 'Tension'},
    {'name': 'CLIMAX',   'weight': 0.10, 'intensity': 1.0, 'prog': 'Anthem'},
    {'name': 'OUTRO',    'weight': 0.05, 'intensity': 0.2, 'prog': 'Static'}
]

def calculate_structure(target_minutes, dna):
    seconds_per_bar = (60.0 / dna.bpm) * 4
    total_target_bars = int((target_minutes * 60) / seconds_per_bar)
    
    final_structure = []
    for section in STRUCTURE_TEMPLATE:
        bars = int(total_target_bars * section['weight'])
        if bars < 4: bars = 4
        
        new_sec = section.copy()
        new_sec['bars'] = bars
        # Map the abstract 'prog' name to the actual generated chords in the DNA
        new_sec['chord_seq'] = dna.progressions[section['prog']]
        final_structure.append(new_sec)
        
    return final_structure, total_target_bars

# --- 3. THE PERFORMERS (Generators) ---

def get_triad(degree, root, scale):
    # Smart Voicing: Root, 3rd, 10th (Open spread)
    idx = degree - 1
    try:
        n1 = root + scale[idx % 7]
        n2 = root + scale[(idx + 2) % 7]
        n3 = root + 12 + scale[(idx + 2) % 7] # 10th
        return [n1, n2, n3]
    except:
        return [root, root+7, root+12] # Safety fallback

def get_rhythm_pattern(intensity, vibe_seed):
    # Generates a unique rhythm pattern for this section
    pattern = []
    random.seed(vibe_seed) # Keep rhythm consistent within a section
    for i in range(16):
        if i == 0: val = 1
        elif i % 4 == 0: val = 1 if random.random() < intensity + 0.2 else 0
        else: val = 1 if random.random() < intensity - 0.2 else 0
        pattern.append(val)
    random.seed() # Reset seed
    return pattern

def get_melody_note(last_val, root, scale):
    move = random.choice([-2, -1, 0, 1, 2, 3]) # Slightly wider range
    # Find current index in scale
    try:
        current_interval = (last_val - root - 12) # remove octave offset
        closest_idx = min(range(len(scale)), key=lambda i: abs(scale[i]-current_interval))
        new_idx = (closest_idx + move) % 7
        return root + 12 + scale[new_idx]
    except:
        return root + 12 # Fallback

def get_next_filename(base_name="kaleidoscope", extension="mid"):
    i = 1
    while True:
        fname = f"{base_name}_{i:03d}.{extension}"
        if not os.path.exists(fname): return fname
        i += 1

# --- MAIN ENGINE ---

def main():
    print("--- ALGO-SYMPHONY V5: KALEIDOSCOPE ---")
    print("Infinite variation engine initialized.")
    
    print("Select Output Mode:")
    print("  [1] Live Performance (Minilogue XD)")
    print("  [2] Render to MIDI File")
    mode = input(">> ").strip()
    
    out_port = None
    midi_file = None
    track = None
    filename = ""

    # SETUP OUTPUT
    if mode == '1':
        ports = mido.get_output_names()
        xd_port = next((p for p in ports if "SOUND" in p), ports[-1] if ports else None)
        if not xd_port:
            print("Error: No MIDI port found.")
            sys.exit(1)
        print(f"Connected Live to: {xd_port}")
        out_port = mido.open_output(xd_port)
    elif mode == '2':
        filename = get_next_filename()
        midi_file = mido.MidiFile()
        track = mido.MidiTrack()
        midi_file.tracks.append(track)
    else:
        sys.exit(1)

    # --- PHASE 1: GENERATE DNA ---
    dna = MusicalDNA()
    print(f"\n>>> NEW SONG GENERATED <<<")
    print(f"DNA: {dna}")
    print(f"Chords (Anthem): {dna.progressions['Anthem']}")
    print(f"Chords (Narrative): {dna.progressions['Narrative']}")
    
    if mode == '2':
        track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(dna.bpm)))

    # --- PHASE 2: CALCULATE STRUCTURE ---
    # Random duration 2 to 15 mins
    duration = random.uniform(2.0, 15.0)
    structure, total_bars = calculate_structure(duration, dna)
    print(f"Duration: {duration:.2f} min ({total_bars} bars)")
    
    # --- PHASE 3: EXECUTION ---
    sixteenth_sec = (60.0 / dna.bpm) / 4
    ticks_16th = int(480 / 4)
    bars_played = 0
    
    # LFO State
    lfo_phase = 0.0
    
    try:
        for section in structure:
            name = section['name']
            bars = section['bars']
            intensity = section['intensity']
            progression = section['chord_seq']
            
            # Unique rhythm seed for this section so it locks in
            rhythm_seed = random.randint(0, 9999)
            rhythm = get_rhythm_pattern(intensity, rhythm_seed)
            
            print(f"Playing: {name} (Int: {intensity})")
            
            # Initial Patch Setup for Section
            if mode == '1':
                # Set Base Cutoff
                cutoff = int(dna.base_cutoff + (intensity * 60))
                cutoff = min(127, max(0, cutoff))
                out_port.send(mido.Message('control_change', control=74, value=cutoff))

            for bar in range(bars):
                bars_played += 1
                if mode == '1': print(f"   Bar {bars_played}/{total_bars}", end='\r')
                
                # Chord Selection
                degree = progression[bar % len(progression)]
                chord_notes = get_triad(degree, dna.root_key, dna.scale)
                bass_note = chord_notes[0] - 12
                
                curr_melody = chord_notes[2] # Start melody on chord tone
                
                # Regenerate rhythm occasionally for variation within section
                if bar % 8 == 0: 
                     rhythm = get_rhythm_pattern(intensity, rhythm_seed + bar)

                # 16 Steps
                for step in range(16):
                    is_beat_one = (step == 0)
                    should_play_chord = (rhythm[step] == 1)
                    
                    # --- LIVE MODE ---
                    if mode == '1':
                        # Bass
                        if is_beat_one:
                            out_port.send(mido.Message('note_on', note=bass_note, velocity=110))
                        
                        # Chords
                        if (is_beat_one or should_play_chord) and intensity > 0.3:
                            vel = 100 if is_beat_one else int(70 * intensity)
                            for n in chord_notes:
                                out_port.send(mido.Message('note_on', note=n, velocity=vel))
                        
                        # Melody
                        if intensity > 0.5 and random.random() < 0.35:
                            curr_melody = get_melody_note(curr_melody, dna.root_key, dna.scale)
                            out_port.send(mido.Message('note_on', note=curr_melody, velocity=90))
                            time.sleep(sixteenth_sec * 0.7)
                            out_port.send(mido.Message('note_off', note=curr_melody, velocity=0))
                            time.sleep(sixteenth_sec * 0.3)
                        else:
                            time.sleep(sixteenth_sec)
                            
                        # Note Offs
                        if step % 2 == 1:
                            out_port.send(mido.Message('note_off', note=bass_note, velocity=0))
                            for n in chord_notes: 
                                out_port.send(mido.Message('note_off', note=n, velocity=0))
                        
                        # Procedural Automation (LFO)
                        # Varies based on the DNA Texture Type
                        if dna.texture_type == 'Wobble':
                            val = math.sin(lfo_phase) * 15
                        elif dna.texture_type == 'Sweep':
                            val = math.sin(lfo_phase * 0.1) * 30
                        else:
                            val = 0
                            
                        lfo_phase += dna.lfo_speed * 0.1
                        final_cut = int(dna.base_cutoff + (intensity*50) + val)
                        final_cut = min(127, max(0, final_cut))
                        out_port.send(mido.Message('control_change', control=74, value=final_cut))

                    # --- FILE MODE ---
                    elif mode == '2':
                        # We simplify automation for file mode to keep it clean
                        # Bass
                        if is_beat_one:
                            track.append(mido.Message('note_on', note=bass_note, velocity=110, time=0))
                        
                        # Chords
                        if (is_beat_one or should_play_chord) and intensity > 0.3:
                            vel = 100 if is_beat_one else int(70 * intensity)
                            for n in chord_notes:
                                track.append(mido.Message('note_on', note=n, velocity=vel, time=0))
                        
                        # Melody
                        has_melody = False
                        if intensity > 0.5 and random.random() < 0.35:
                            curr_melody = get_melody_note(curr_melody, dna.root_key, dna.scale)
                            track.append(mido.Message('note_on', note=curr_melody, velocity=90, time=0))
                            has_melody = True
                            
                        # Advance Time
                        track.append(mido.Message('note_off', note=bass_note, velocity=0, time=ticks_16th))
                        for n in chord_notes:
                             track.append(mido.Message('note_off', note=n, velocity=0, time=0))
                        if has_melody:
                            track.append(mido.Message('note_off', note=curr_melody, velocity=0, time=0))

    except KeyboardInterrupt:
        if mode == '1': out_port.send(mido.Message('control_change', control=120, value=0))

    if mode == '2':
        midi_file.save(filename)
        print(f"\n✅ Render Complete: {filename}")

if __name__ == "__main__":
    main()