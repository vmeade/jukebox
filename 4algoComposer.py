#!/usr/bin/python3
import mido
import sys
import random
import time
import math
import os

# --- CONFIGURATION ---
BPM = 120
MIN_DURATION_MINUTES = 0.5  # Minimum 30 seconds
MAX_DURATION_MINUTES = 20.0 # Maximum 20 minutes
TICKS_PER_BEAT = 480
ROOT_KEY = 58 # Bb

# Define Scale (Minor)
SCALE_MINOR = [0, 2, 3, 5, 7, 8, 10]

# --- 1. THE ARCHITECT (Variable Structure) ---
# We define the "Shape" of the song, but not the exact length yet.
# The 'weight' determines how much relative time each section takes.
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

PROGRESSIONS = {
    'Static':    [1, 1, 1, 1],           
    'Rising':    [1, 5, 1, 5],           
    'Narrative': [1, 6, 4, 5],           
    'Anthem':    [6, 4, 1, 5],           
    'Tension':   [6, 6, 5, 5]            
}

# --- HELPER FUNCTIONS ---
def get_next_filename(base_name="symphony", extension="mid"):
    """Finds the next available filename to avoid overwriting."""
    i = 1
    while True:
        fname = f"{base_name}_{i:03d}.{extension}"
        if not os.path.exists(fname):
            return fname
        i += 1

def calculate_structure(target_minutes):
    """Stretches the template to fit the generated time."""
    seconds_per_bar = (60.0 / BPM) * 4
    total_target_bars = int((target_minutes * 60) / seconds_per_bar)
    
    final_structure = []
    for section in STRUCTURE_TEMPLATE:
        # Calculate bars for this section based on weight
        bars = int(total_target_bars * section['weight'])
        if bars < 4: bars = 4 # Minimum length safety
        
        new_sec = section.copy()
        new_sec['bars'] = bars
        final_structure.append(new_sec)
        
    return final_structure, total_target_bars

def get_triad(degree, root, scale):
    idx = degree - 1
    n1 = root + scale[idx % 7]
    n2 = root + scale[(idx + 2) % 7]
    n3 = root + 12 + scale[(idx + 2) % 7]
    return [n1, n2, n3]

def get_rhythm_pattern(intensity):
    pattern = []
    for i in range(16):
        if i == 0: val = 1
        elif i % 4 == 0: val = 1 if random.random() < intensity + 0.2 else 0
        else: val = 1 if random.random() < intensity - 0.2 else 0
        pattern.append(val)
    return pattern

def get_melody_note(last_val, scale):
    move = random.choice([-2, -1, 0, 1, 2])
    scale_idx = (scale.index((last_val - ROOT_KEY) % 12) + move) % 7
    return ROOT_KEY + 12 + scale[scale_idx]

# --- MAIN ENGINE ---
def main():
    print("--- ALGO-SYMPHONY V4 (Final Architect) ---")
    
    # 1. THE UI
    print("Select Output Mode:")
    print("  [1] Live Performance (Minilogue XD)")
    print("  [2] Render to MIDI File (Auto-Save)")
    mode = input(">> ").strip()
    
    out_port = None
    midi_file = None
    track = None
    filename = ""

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
        # Set Tempo meta message
        track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM)))
        print(f"Preparing to render: {filename}")
    else:
        print("Invalid selection.")
        sys.exit(1)

    # 2. RANDOMIZE DURATION
    generated_duration = random.uniform(MIN_DURATION_MINUTES, MAX_DURATION_MINUTES)
    print(f"\n>>> GENERATING COMPOSITION: {generated_duration:.2f} Minutes")
    
    structure, total_bars = calculate_structure(generated_duration)
    print(f"Total Bars: {total_bars}")

    # 3. PLAYBACK / RENDER LOOP
    sixteenth_note_sec = (60.0 / BPM) / 4
    ticks_per_16th = int(TICKS_PER_BEAT / 4)
    
    bars_played = 0
    
    try:
        for section in structure:
            name = section['name']
            bars = section['bars']
            intensity = section['intensity']
            prog_key = section['prog']
            progression = PROGRESSIONS[prog_key]
            
            print(f"Processing: {name} ({bars} bars) - Style: {prog_key}")
            
            # If Live, send mood CC
            if mode == '1':
                base_cutoff = 30 + (intensity * 80)
                out_port.send(mido.Message('control_change', control=74, value=int(base_cutoff)))

            for bar in range(bars):
                bars_played += 1
                if mode == '1':
                    print(f"   Bar {bars_played}/{total_bars}", end='\r')
                
                # Logic
                degree = progression[bar % len(progression)]
                chord_notes = get_triad(degree, ROOT_KEY, SCALE_MINOR)
                bass_note = chord_notes[0] - 12
                
                # Regenerate rhythm every 4 bars
                if bar % 4 == 0: rhythm = get_rhythm_pattern(intensity)
                
                curr_melody_note = chord_notes[2]

                # 16 Steps
                for step in range(16):
                    is_beat_one = (step == 0)
                    should_play_chord = (rhythm[step] == 1)
                    
                    # LIVE MODE LOGIC
                    if mode == '1':
                        if is_beat_one:
                            out_port.send(mido.Message('note_on', note=bass_note, velocity=110))
                        
                        if (is_beat_one or should_play_chord) and intensity > 0.3:
                            vel = 100 if is_beat_one else int(70 * intensity)
                            for n in chord_notes:
                                out_port.send(mido.Message('note_on', note=n, velocity=vel))
                        
                        # Melody
                        if intensity > 0.5 and random.random() < 0.4:
                            curr_melody_note = get_melody_note(curr_melody_note, SCALE_MINOR)
                            out_port.send(mido.Message('note_on', note=curr_melody_note, velocity=90))
                            time.sleep(sixteenth_note_sec * 0.8)
                            out_port.send(mido.Message('note_off', note=curr_melody_note, velocity=0))
                            time.sleep(sixteenth_note_sec * 0.2)
                        else:
                            time.sleep(sixteenth_note_sec)
                            
                        # Note Offs (Cleanup)
                        if step % 2 == 1:
                            out_port.send(mido.Message('note_off', note=bass_note, velocity=0))
                            for n in chord_notes: out_port.send(mido.Message('note_off', note=n, velocity=0))
                            
                        # LFO Automation
                        wobble = math.sin(time.time() * 3) * 10
                        current_cut = min(127, max(0, base_cutoff + wobble))
                        out_port.send(mido.Message('control_change', control=74, value=int(current_cut)))

                    # FILE RENDER LOGIC
                    elif mode == '2':
                        delta_time = 0 # Accumulator for this step
                        
                        # Bass
                        if is_beat_one:
                            track.append(mido.Message('note_on', note=bass_note, velocity=110, time=0))
                        
                        # Chords
                        if (is_beat_one or should_play_chord) and intensity > 0.3:
                            vel = 100 if is_beat_one else int(70 * intensity)
                            for n in chord_notes:
                                track.append(mido.Message('note_on', note=n, velocity=vel, time=0))

                        # Melody
                        played_melody = False
                        if intensity > 0.5 and random.random() < 0.4:
                            curr_melody_note = get_melody_note(curr_melody_note, SCALE_MINOR)
                            track.append(mido.Message('note_on', note=curr_melody_note, velocity=90, time=0))
                            played_melody = True
                        
                        # ADVANCE TIME (Note Offs happen at start of next step effectively)
                        # This is a simplified rendering approach: Note ONs happen at time=0
                        # We then advance time by one 16th note.
                        # We need to turn OFF notes that were playing.
                        
                        # Ideally, we append Note Offs *after* the delta time.
                        # For simplicity in this linear script, we will assume staccato 16ths for file render
                        track.append(mido.Message('note_off', note=bass_note, velocity=0, time=ticks_per_16th))
                        # Since we used time=ticks on the previous line, subsequent events in this cluster need time=0
                        for n in chord_notes:
                            track.append(mido.Message('note_off', note=n, velocity=0, time=0))
                        if played_melody:
                            track.append(mido.Message('note_off', note=curr_melody_note, velocity=0, time=0))

    except KeyboardInterrupt:
        if mode == '1':
            out_port.send(mido.Message('control_change', control=120, value=0))

    # SAVE
    if mode == '2':
        midi_file.save(filename)
        print(f"\n✅ Render Complete. Saved to: {filename}")

if __name__ == "__main__":
    main()