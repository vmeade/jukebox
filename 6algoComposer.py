#!/usr/bin/python3
import mido
import sys
import random
import time
import math
import os

# --- CONFIGURATION ---
TICKS_PER_BEAT = 480
ROOT_KEY = random.randint(48, 62) 

# --- HELPER: FILE NAMING ---
def get_next_filename(base_name="archetype", extension="mid"):
    i = 1
    while True:
        fname = f"{base_name}_{i:03d}.{extension}"
        if not os.path.exists(fname): return fname
        i += 1

# --- 1. THE ARCHETYPES (The Philosophies) ---
# Each class represents a completely different way of thinking about music.

class EngineRomantic:
    """
    Philosophy: Emotion, Rubato, Flowing Arpeggios.
    Structure: Ternary (A - B - A)
    Time Signature: Often 3/4 or 6/8
    """
    def __init__(self):
        self.name = "The Romantic (Chopin-esque)"
        self.bpm = random.randint(60, 90)
        self.meter = 3 # Waltz feel
        self.scale = [0, 2, 3, 5, 7, 8, 11] # Harmonic Minor
        self.texture = "Arpeggiated"
    
    def generate_structure(self, duration_minutes):
        # Romantic works are often A-B-A (Theme, Departure, Return)
        # They don't use 'Intro/Verse/Chorus'
        total_bars = int((duration_minutes * 60) / ((60/self.bpm)*self.meter))
        return [
            {'type': 'THEME A', 'bars': int(total_bars * 0.3), 'energy': 0.4, 'key_shift': 0},
            {'type': 'THEME B', 'bars': int(total_bars * 0.4), 'energy': 0.7, 'key_shift': 7}, # Modulate to V
            {'type': 'THEME A', 'bars': int(total_bars * 0.3), 'energy': 0.4, 'key_shift': 0}
        ]

    def play_bar(self, bar_idx, section, port, mode, track, root, time_tracker):
        # Rubato: The tempo breathes. It is not fixed.
        # We simulate this by varying the sleep time slightly per note.
        rubato = random.uniform(0.9, 1.1)
        beat_len = (60.0 / self.bpm) * rubato
        
        # Determine Chord (Rich harmony)
        if section['type'] == 'THEME A':
            prog = [0, 4, 5, 0] # i - V - VI - i
        else:
            prog = [0, 3, 6, 4] # Dramatic
            
        degree = prog[bar_idx % 4]
        # LH Arpeggio Pattern (Root - 5th - Octave - 5th)
        base = root + section['key_shift']
        notes = [base + self.scale[degree], base + self.scale[(degree+4)%7], base + 12 + self.scale[degree]]
        
        # Play 3 beats (Waltz)
        for beat in range(3):
            # Left Hand (Accompaniment)
            note = notes[beat % 3]
            vel = 60 + int(20 * math.sin(bar_idx * 0.5)) # Swelling dynamics
            
            if mode == '1':
                port.send(mido.Message('note_on', note=note, velocity=vel))
            elif mode == '2':
                track.append(mido.Message('note_on', note=note, velocity=vel, time=0))

            # Right Hand (Lyrical Melody) - Sparse
            if random.random() > 0.3:
                # Melody plays high and floats
                mel_note = note + 12 + random.choice([0, 2, 4, 7])
                if mode == '1':
                    port.send(mido.Message('note_on', note=mel_note, velocity=vel+10))
                elif mode == '2':
                    track.append(mido.Message('note_on', note=mel_note, velocity=vel+10, time=0))
                
                # Cleanup Melody
                time.sleep(beat_len * 0.9) if mode == '1' else None
                if mode == '1': port.send(mido.Message('note_off', note=mel_note, velocity=0))
                if mode == '2': track.append(mido.Message('note_off', note=mel_note, velocity=0, time=int(TICKS_PER_BEAT)))
            else:
                time.sleep(beat_len) if mode == '1' else None
                if mode == '2': track.append(mido.Message('note_off', note=0, velocity=0, time=int(TICKS_PER_BEAT)))
                
            # Cleanup LH
            if mode == '1': port.send(mido.Message('note_off', note=note, velocity=0))
            if mode == '2': track.append(mido.Message('note_off', note=note, velocity=0, time=0))


class EngineMinimalist:
    """
    Philosophy: Process, Repetition, Phase Shifting.
    Structure: Additive / Linear. No distinct sections.
    Time Signature: Fast, Pulse-based.
    """
    def __init__(self):
        self.name = "The Minimalist (Reich-esque)"
        self.bpm = random.randint(110, 140)
        self.meter = 4
        self.scale = [0, 2, 4, 7, 9] # Pentatonic (Neutral)
        self.pattern = [random.choice([0, 2, 4, 7]) for _ in range(8)] # The "Cell"
        
    def generate_structure(self, duration_minutes):
        # Minimalist structure is one long block that evolves
        total_bars = int((duration_minutes * 60) / ((60/self.bpm)*4))
        return [{'type': 'PROCESS', 'bars': total_bars, 'energy': 1.0, 'key_shift': 0}]

    def play_bar(self, bar_idx, section, port, mode, track, root, time_tracker):
        # Strict Tempo. No Rubato.
        beat_len = (60.0 / self.bpm) / 4 # 16th notes
        
        # Phasing Logic: Every 8 bars, shift the pattern by 1 step
        shift = (bar_idx // 8) % 8
        current_pattern = self.pattern[shift:] + self.pattern[:shift]
        
        for step in range(16): # 16 steps per bar
            note_idx = step % 8
            pitch = root + 12 + self.scale[current_pattern[note_idx] % 5]
            
            # Velocity pulses slowly over time
            vel = 70 + int(30 * math.sin(bar_idx * 0.1))
            
            if mode == '1':
                # Staccato pulse
                port.send(mido.Message('note_on', note=pitch, velocity=vel))
                time.sleep(beat_len * 0.5)
                port.send(mido.Message('note_off', note=pitch, velocity=0))
                time.sleep(beat_len * 0.5)
                
                # Occasional Bass anchor
                if step == 0:
                    port.send(mido.Message('note_on', note=root, velocity=90))
                    time.sleep(0.01) # Non-blocking
                    # Note off logic handled loosely here for brevity
                    
            elif mode == '2':
                track.append(mido.Message('note_on', note=pitch, velocity=vel, time=0))
                track.append(mido.Message('note_off', note=pitch, velocity=0, time=int(TICKS_PER_BEAT/4)))


class EngineModernist:
    """
    Philosophy: Texture, Timbre, Dissonance, Drone.
    Structure: Through-Composed (A -> B -> C -> D)
    Time Signature: Free / Drone
    """
    def __init__(self):
        self.name = "The Modernist (Ambient/Drone)"
        self.bpm = random.randint(40, 60)
        self.meter = 4
        self.scale = [0, 1, 4, 5, 7, 8, 11] # Exotic
        
    def generate_structure(self, duration_minutes):
        total_bars = int((duration_minutes * 60) / ((60/self.bpm)*4))
        # Slowly evolving textures
        return [
            {'type': 'TEXTURE 1', 'bars': int(total_bars*0.5), 'energy': 0.2, 'key_shift': 0},
            {'type': 'TEXTURE 2', 'bars': int(total_bars*0.5), 'energy': 0.8, 'key_shift': 5}
        ]

    def play_bar(self, bar_idx, section, port, mode, track, root, time_tracker):
        # Very slow updates. Knob turning is more important than notes.
        beat_len = (60.0 / self.bpm)
        
        # Drone Note (Held for whole bar)
        if bar_idx % 4 == 0: # Change chord every 4 bars
            note = root + section['key_shift'] + random.choice([0, 7, 12])
            if mode == '1':
                port.send(mido.Message('note_on', note=note, velocity=60))
                # Don't send note off immediately, let it drone
                
        # Texture manipulation (LFO)
        steps = 20
        for i in range(steps):
            # Math-based knob turning
            chaos = math.sin(time.time()) * math.cos(time.time() * 0.5) * 40
            cutoff = int(64 + chaos)
            cutoff = max(0, min(127, cutoff))
            
            if mode == '1':
                port.send(mido.Message('control_change', control=74, value=cutoff))
                time.sleep((beat_len * 4) / steps)
            elif mode == '2':
                # File mode just creates a gap
                track.append(mido.Message('control_change', control=74, value=cutoff, time=int((TICKS_PER_BEAT*4)/steps)))
        
        # Cleanup drone (simplification for loop)
        if bar_idx % 4 == 3:
             if mode == '1': port.send(mido.Message('control_change', control=123, value=0)) # All notes off


# --- MAIN CONTROLLER ---

def main():
    print("--- ALGO-ARCHETYPES: TRUE VARIATION ---")
    print("1. Live Performance")
    print("2. File Export")
    mode = input(">> ").strip()
    
    out_port = None
    midi_file = None
    track = None
    fname = ""

    if mode == '1':
        ports = mido.get_output_names()
        xd_port = next((p for p in ports if "SOUND" in p), ports[-1] if ports else None)
        if not xd_port:
            print("Error: No MIDI port found.")
            sys.exit(1)
        print(f"Connected to: {xd_port}")
        out_port = mido.open_output(xd_port)
    elif mode == '2':
        fname = get_next_filename()
        midi_file = mido.MidiFile()
        track = mido.MidiTrack()
        midi_file.tracks.append(track)
        print(f"Rendering: {fname}")

    # --- STEP 1: SELECT THE COMPOSER ---
    # This is where the variation happens. 
    # We don't just change variables; we change the LOGIC class.
    composers = [EngineRomantic, EngineMinimalist, EngineModernist]
    SelectedEngine = random.choice(composers)
    composer = SelectedEngine()
    
    print(f"\n>>> COMPOSER SELECTED: {composer.name} <<<")
    print(f"BPM: {composer.bpm} | Meter: {composer.meter}/4")
    
    # --- STEP 2: GENERATE FORM ---
    duration = random.uniform(1.0, 5.0) # Minutes
    structure = composer.generate_structure(duration)
    print(f"Form: {[s['type'] for s in structure]}")
    
    if mode == '2':
        track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(composer.bpm)))

    # --- STEP 3: EXECUTION ---
    try:
        if mode == '1':
            # Reset Synth settings for new song
            out_port.send(mido.Message('control_change', control=74, value=64))
            out_port.send(mido.Message('control_change', control=71, value=20))

        for section in structure:
            print(f"Playing Section: {section['type']}")
            for bar in range(section['bars']):
                # Delegate the logic of playing music to the Composer Class
                # The main loop doesn't know HOW to play, it just asks the composer to do it.
                composer.play_bar(bar, section, out_port, mode, track, ROOT_KEY, 0)
                
    except KeyboardInterrupt:
        if mode == '1': out_port.send(mido.Message('control_change', control=123, value=0))

    if mode == '2':
        midi_file.save(fname)
        print(f"Saved: {fname}")

if __name__ == "__main__":
    main()