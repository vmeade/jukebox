#!/usr/bin/python3
import mido
import sys
import random
import time

# --- CONFIGURATION ---
try:
    USER_INSTRUMENT = int(sys.argv[1])
except IndexError:
    USER_INSTRUMENT = 1 

BPM = 90
# ---------------------

SCALES = {
    'Major': [0, 2, 4, 5, 7, 9, 11],
    'Minor': [0, 2, 3, 5, 7, 8, 10],
    'Dorian': [0, 2, 3, 5, 7, 9, 10],
    'Lydian': [0, 2, 4, 6, 7, 9, 11],
    'Phrygian': [0, 1, 3, 5, 7, 8, 10],
    'Dark': [0, 1, 4, 5, 7, 8, 10] # Added a custom exotic scale
}

RHYTHMS = [0.5, 0.5, 1, 1, 1, 2, 4]
NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

# --- HELPER FUNCTIONS ---
def midi_to_name(midi_num):
    """Converts MIDI number (60) to Note Name (C4)"""
    return f"{NOTE_NAMES[midi_num % 12]}{midi_num // 12 - 1}"

def get_scale_notes_mapped(scale_name, key_root, octaves=4):
    intervals = SCALES[scale_name]
    valid_notes = []
    # Range 2 to 6 covers most useful synth range
    for oct_idx in range(2, 2 + octaves):
        base = (oct_idx + 1) * 12 + key_root
        for interval in intervals:
            note = base + interval
            if 0 <= note <= 127:
                valid_notes.append(note)
    return valid_notes

# --- MAIN EXECUTION ---
try:
    output_ports = mido.get_output_names()
    if not output_ports:
        print("Error: No MIDI ports found.")
        sys.exit(1)
    target_port_name = output_ports[-1]
    print(f"Connected to: {target_port_name}")
    port = mido.open_output(target_port_name)
except Exception as e:
    print(f"Error opening port: {e}")
    sys.exit(1)

def play_polyphonic_music():
    print(f"--- Jukebox Live [Instr: {USER_INSTRUMENT}] ---")
    
    # Send Program Change
    port.send(mido.Message('program_change', program=USER_INSTRUMENT-1))

    current_scale = 'Minor'
    current_key = 0 
    valid_notes = get_scale_notes_mapped(current_scale, current_key)
    counter = 0

    try:
        while True:
            # 1. EVOLUTION
            if counter % 24 == 0 and counter > 0:
                if random.random() > 0.6:
                    current_scale = random.choice(list(SCALES.keys()))
                    print(f"\n>>> EVOLVING: Scale is now {current_scale}")
                else:
                    current_key = (current_key + random.choice([-5, 5, 7])) % 12
                    print(f"\n>>> MODULATING: Key Root is {NOTE_NAMES[current_key]}")
                
                valid_notes = get_scale_notes_mapped(current_scale, current_key)

            # 2. SELECTION
            is_chord = random.random() < 0.7
            
            # Safety: Ensure we don't pick a root too close to the end of the list
            max_idx = len(valid_notes) - 5
            if max_idx < 0: max_idx = 0 # Fallback if list is tiny
            
            root_idx = random.randint(0, max_idx)
            notes_to_play = []
            
            if is_chord:
                # Basic Triad
                notes_to_play.append(valid_notes[root_idx])
                notes_to_play.append(valid_notes[root_idx+2])
                notes_to_play.append(valid_notes[root_idx+4])
                
                # Optional 7th/9th (The Jazz Logic)
                if random.random() > 0.5:
                    extension_idx = root_idx + 6
                    # --- THE FIX: Check bounds before appending ---
                    if extension_idx < len(valid_notes):
                        notes_to_play.append(valid_notes[extension_idx])
            else:
                notes_to_play.append(valid_notes[root_idx])

            # 3. LOGGING & PLAYBACK
            velocity = random.randint(55, 105)
            duration_beats = random.choice(RHYTHMS)
            duration_sec = (60.0 / BPM) * duration_beats

            # Convert to readable names for display
            readable_notes = [midi_to_name(n) for n in notes_to_play]
            chord_type = "Chord" if len(notes_to_play) > 1 else "Lead "
            
            print(f"[{counter:03}] {chord_type}: {readable_notes} \t(Vel: {velocity})")

            # Send Note ON
            for n in notes_to_play:
                port.send(mido.Message('note_on', note=n, velocity=velocity))
            
            time.sleep(duration_sec * 0.95)
            
            # Send Note OFF
            for n in notes_to_play:
                port.send(mido.Message('note_off', note=n, velocity=0))
            
            time.sleep(duration_sec * 0.05)
            counter += 1

    except KeyboardInterrupt:
        print("\nPanic Stop! Silencing all notes...")
        for n in range(128):
            port.send(mido.Message('note_off', note=n, velocity=0))
        port.close()
        sys.exit(0)

if __name__ == "__main__":
    play_polyphonic_music()