#!/usr/bin/python3
import mido
import sys
import random
import time
import math

# --- CONFIGURATION ---
# Minilogue XD specific CC Mapping (Based on Korg Manual)
XD_CC = {
    'VCO1_SHAPE': 36,
    'VCO2_SHAPE': 40,
    'VCO1_PITCH': 34,  # Detuning
    'VCO2_PITCH': 38,
    'CROSS_MOD': 42,   # Adds grit
    'CUTOFF': 74,      # The most important knob!
    'RESONANCE': 71,
    'EG_ATTACK': 73,
    'EG_DECAY': 75,
    'EG_INT': 79,      # How much Envelope affects Filter
    'LFO_RATE': 24,
    'LFO_INT': 26,
    'DELAY_TIME': 29,  # Built-in FX
    'REVERB_TIME': 86
}

# Define "Moods" (Target Parameter States)
MOODS = {
    'Nebula': {
        'CUTOFF': 40, 'RESONANCE': 20, 'EG_ATTACK': 60, 
        'LFO_RATE': 10, 'LFO_INT': 40, 'REVERB_TIME': 90, 'CROSS_MOD': 0
    },
    'Acid_Rain': {
        'CUTOFF': 90, 'RESONANCE': 85, 'EG_ATTACK': 0, 
        'LFO_RATE': 80, 'LFO_INT': 60, 'REVERB_TIME': 20, 'CROSS_MOD': 10
    },
    'Broken_Tape': {
        'CUTOFF': 60, 'RESONANCE': 10, 'EG_ATTACK': 10, 
        'LFO_RATE': 5, 'LFO_INT': 80, 'REVERB_TIME': 60, 'CROSS_MOD': 50
    },
    'Pure_Saw': {
        'CUTOFF': 127, 'RESONANCE': 0, 'EG_ATTACK': 0, 
        'LFO_RATE': 0, 'LFO_INT': 0, 'REVERB_TIME': 10, 'CROSS_MOD': 0
    }
}

# Musical Scales
SCALES = {
    'Minor': [0, 2, 3, 5, 7, 8, 10],
    'Phrygian': [0, 1, 3, 5, 7, 8, 10]
}

# --- SETUP ---
try:
    output_ports = mido.get_output_names()
    # Look specifically for "minilogue" in the name if possible
    xd_port_name = next((p for p in output_ports if "minilogue" in p.lower()), output_ports[-1])
    print(f"Targeting Neural Interface: {xd_port_name}")
    port = mido.open_output(xd_port_name)
except Exception as e:
    print(f"Connection Error: {e}")
    sys.exit(1)

# --- THE BRAIN (Helper Class) ---
class ParameterBrain:
    def __init__(self):
        # Current value of every knob (0-127)
        self.current_values = {k: 64 for k in XD_CC.keys()}
        # Where we want the knobs to go
        self.target_values = {k: 64 for k in XD_CC.keys()}
        
    def set_mood(self, mood_name):
        """Updates targets based on the chosen Mood"""
        mood = MOODS[mood_name]
        print(f"\n>>> BRAIN CHANGE: Mood shifting to '{mood_name}'...")
        for key, val in mood.items():
            self.target_values[key] = val
            
    def morph(self):
        """
        Slowly moves current values towards target values.
        Run this once per note or per loop.
        """
        updates = []
        for param, target in self.target_values.items():
            current = self.current_values[param]
            
            # If we aren't at the target, move 1 step closer
            if current != target:
                if current < target:
                    current += 1
                else:
                    current -= 1
                
                self.current_values[param] = current
                
                # Send the MIDI CC immediately
                cc_num = XD_CC[param]
                port.send(mido.Message('control_change', control=cc_num, value=current))
                
                # Only log major changes to avoid spam
                if current % 10 == 0: 
                    updates.append(f"{param}:{current}")
        
        if updates:
            print(f"   [Morphing] {', '.join(updates)}")

# --- MAIN LOOP ---
def main():
    brain = ParameterBrain()
    brain.set_mood('Nebula') # Start dreamy
    
    note_counter = 0
    current_scale = SCALES['Minor']
    root = 48 # C3
    
    print("--- Minilogue XD Bio-Engine Active ---")
    print("Press Ctrl+C to sever connection.")

    try:
        while True:
            # 1. THE BRAIN (Parameter Morphing)
            # Every 32 notes, pick a new random mood
            if note_counter % 32 == 0 and note_counter > 0:
                new_mood = random.choice(list(MOODS.keys()))
                brain.set_mood(new_mood)
            
            # Randomly twitch a knob ("Novelty")
            # This simulates 'human imperfection' or random experimentation
            if random.random() > 0.90:
                random_param = random.choice(list(XD_CC.keys()))
                twitch_val = random.randint(0, 127)
                brain.target_values[random_param] = twitch_val
                print(f"   [Discovery] AI exploring {random_param} -> {twitch_val}")

            # Execute the morph (turn knobs slightly)
            brain.morph()

            # 2. THE HANDS (Note Playing)
            # Simple Arpeggiator logic
            note_idx = random.choice(current_scale)
            octave = random.choice([0, 1, 2])
            note = root + note_idx + (octave * 12)
            
            velocity = random.randint(70, 110)
            duration = random.choice([0.15, 0.3, 0.6]) # Speed in seconds

            port.send(mido.Message('note_on', note=note, velocity=velocity))
            time.sleep(duration)
            port.send(mido.Message('note_off', note=note, velocity=0))
            
            note_counter += 1

    except KeyboardInterrupt:
        print("\nReleasing control...")
        # Reset Cutoff to open so we don't leave it muted
        port.send(mido.Message('control_change', control=74, value=100))
        port.close()

if __name__ == "__main__":
    main()