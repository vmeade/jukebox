#!/usr/bin/python3
import mido
import sys
import random
import time
import math
import os

# --- CONFIGURATION ---
BPM = 120
DURATION_MINUTES = 8  # Target length
TICKS_PER_BEAT = 480
ROOT_KEY = 58 # Bb

# Calculate total bars needed
# 120 BPM = 2 beats/sec = 0.5 sec/beat = 2.0 sec/bar (4/4 time)
SECONDS_PER_BAR = (60.0 / BPM) * 4
TOTAL_BARS = int((DURATION_MINUTES * 60) / SECONDS_PER_BAR)

print(f"--- ALGO-SYMPHONY LONG FORM ---")
print(f"Target Duration: {DURATION_MINUTES} mins")
print(f"Total Length: {TOTAL_BARS} bars")

# --- 1. THE ARCHITECT (Macro Structure) ---
# We define the song as a sequence of 'Movements'
# Each movement has a specific vibe and chord progression type
STRUCTURE_MAP = [
    {'name': 'INTRO',   'bars': 16,  'intensity': 0.2, 'prog': 'Static'},
    {'name': 'BUILD',   'bars': 16,  'intensity': 0.5, 'prog': 'Rising'},
    {'name': 'VERSE 1', 'bars': 32,  'intensity': 0.6, 'prog': 'Narrative'},
    {'name': 'CHORUS 1','bars': 16,  'intensity': 0.9, 'prog': 'Anthem'},
    {'name': 'VERSE 2', 'bars': 32,  'intensity': 0.6, 'prog': 'Narrative'},
    {'name': 'CHORUS 2','bars': 32,  'intensity': 1.0, 'prog': 'Anthem'},
    {'name': 'BRIDGE',  'bars': 32,  'intensity': 0.4, 'prog': 'Tension'},
    {'name': 'CLIMAX',  'bars': 32,  'intensity': 1.0, 'prog': 'Anthem'},
    {'name': 'OUTRO',   'bars': 32,  'intensity': 0.2, 'prog': 'Static'}
]

# Chord Progressions Library
PROGRESSIONS = {
    'Static':    [1, 1, 1, 1],           # Just the root, droning
    'Rising':    [1, 5, 1, 5],           # Simple movement
    'Narrative': [1, 6, 4, 5],           # Classic storytelling
    'Anthem':    [6, 4, 1, 5],           # High energy pop/epic
    'Tension':   [6, 6, 5, 5]            # Unresolved minor feel
}

SCALE_MINOR = [0, 2, 3, 5, 7, 8, 10]

# --- 2. THE MUSICIANS (Helper Functions) ---

def get_triad(degree, root, scale):
    """Returns a smart 3-note voicing (Root, 3rd, 10th) to sound big but save voices."""
    idx = degree - 1
    # Root
    n1 = root + scale[idx % 7]
    # 3rd (up 2 scale steps)
    n2 = root + scale[(idx + 2) % 7]
    # 10th (3rd up an octave) - spreads the sound out
    n3 = root + 12 + scale[(idx + 2) % 7]
    return [n1, n2, n3]

def get_rhythm_pattern(intensity):
    """Generates a rhythm based on intensity."""
    # Higher intensity = more active notes
    pattern = []
    for i in range(16):
        # Beat 1 is always strong
        if i == 0: 
            val = 1
        # On-beats (4, 8, 12) depend on intensity
        elif i % 4 == 0:
            val = 1 if random.random() < intensity + 0.2 else 0
        # Off-beats are random based on intensity
        else:
            val = 1 if random.random() < intensity - 0.2 else 0
        pattern.append(val)
    return pattern

def get_melody_note(last_val, scale):
    # Simple random walk
    move = random.choice([-2, -1, 0, 1, 2])
    scale_idx = (scale.index((last_val - ROOT_KEY) % 12) + move) % 7
    # Bias towards higher octaves for melody
    return ROOT_KEY + 12 + scale[scale_idx]

# --- MAIN ENGINE ---

def play_long_form():
    # 1. Setup MIDI
    ports = mido.get_output_names()
    # Try to find Minilogue 'SOUND' port, else default
    xd_port = next((p for p in ports if "SOUND" in p), ports[-1] if ports else None)
    if not xd_port:
        print("Error: No MIDI port found.")
        sys.exit(1)
    
    print(f"Connected to: {xd_port}")
    out_port = mido.open_output(xd_port)
    
    # 2. Loop through the Song Structure
    # We don't just loop bars; we loop SECTIONS
    
    total_bars_played = 0
    sixteenth_note_sec = (60.0 / BPM) / 4
    
    try:
        for section in STRUCTURE_MAP:
            name = section['name']
            bars_in_section = section['bars']
            intensity = section['intensity']
            prog_key = section['prog']
            progression = PROGRESSIONS[prog_key]
            
            print(f"\n>>> SECTION: {name} | Intensity: {int(intensity*100)}% | Style: {prog_key}")
            
            # Base settings for this section
            # Send a CC message to set the general mood (Cutoff base level)
            base_cutoff = 30 + (intensity * 80) # Intro=30, Chorus=110
            out_port.send(mido.Message('control_change', control=74, value=int(base_cutoff)))
            
            # Play the bars for this section
            for bar in range(bars_in_section):
                total_bars_played += 1
                remaining = TOTAL_BARS - total_bars_played
                print(f"   Bar {total_bars_played}/{TOTAL_BARS} [{name}]", end='\r')
                
                # 1. Get Chords
                degree = progression[bar % len(progression)]
                chord_notes = get_triad(degree, ROOT_KEY, SCALE_MINOR)
                bass_note = chord_notes[0] - 12
                
                # 2. Get Rhythm (Regenerate every 4 bars for variation)
                if bar % 4 == 0:
                    rhythm = get_rhythm_pattern(intensity)
                
                curr_melody_note = chord_notes[2] # Start melody on chord tone
                
                # 3. Play 16 Steps
                for step in range(16):
                    
                    # A. BASS & CHORD TRIGGER
                    # Always play bass on beat 1
                    is_beat_one = (step == 0)
                    # Play chords based on rhythm grid
                    should_play_chord = (rhythm[step] == 1)
                    
                    if is_beat_one or should_play_chord:
                        vel = 100 if is_beat_one else int(70 * intensity)
                        
                        # Bass (Monophonic, prioritize low end)
                        if is_beat_one:
                            out_port.send(mido.Message('note_on', note=bass_note, velocity=110))
                        
                        # Chord (Stabs)
                        # Only play full chords if intensity is high enough
                        if intensity > 0.3:
                            for n in chord_notes:
                                out_port.send(mido.Message('note_on', note=n, velocity=vel))
                    
                    # B. MELODY (Arpeggiator)
                    # Only play melody if intensity is medium-high
                    if intensity > 0.5 and random.random() < 0.4:
                        curr_melody_note = get_melody_note(curr_melody_note, SCALE_MINOR)
                        out_port.send(mido.Message('note_on', note=curr_melody_note, velocity=90))
                        
                        # Short duration for melody
                        time.sleep(sixteenth_note_sec * 0.75)
                        out_port.send(mido.Message('note_off', note=curr_melody_note, velocity=0))
                        time.sleep(sixteenth_note_sec * 0.25)
                    else:
                        # Rest
                        time.sleep(sixteenth_note_sec)

                    # C. DYNAMIC MOVEMENT (LFO)
                    # Slowly sweep cutoff based on section intensity
                    # Add a Sine wave wobble on top of the base cutoff
                    wobble = math.sin(time.time() * 3) * 10
                    current_cut = min(127, max(0, base_cutoff + wobble))
                    out_port.send(mido.Message('control_change', control=74, value=int(current_cut)))

                    # D. NOTE OFFS (Cleanup)
                    # Kill chords/bass just before next step to prevent mud
                    if step % 2 == 1: # Every 8th note
                        out_port.send(mido.Message('note_off', note=bass_note, velocity=0))
                        for n in chord_notes:
                             out_port.send(mido.Message('note_off', note=n, velocity=0))

    except KeyboardInterrupt:
        print("\nStopping Symphony...")
        out_port.send(mido.Message('control_change', control=120, value=0)) # All Sound Off
        out_port.close()

if __name__ == "__main__":
    play_long_form()