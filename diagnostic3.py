#!/usr/bin/python3
import mido
import sys
import time
import random

# --- CONFIGURATION ---
# Use the MIDI Channel that successfully played the note in previous tests
MIDI_CHAN = 0 
BPM = 100

# Minilogue XD CC Map (The parameters we're testing)
XD_CC = {
    'CUTOFF': 74,     'RESONANCE': 71,
    'EG_ATTACK': 73,  'AMP_RELEASE': 80,
    'LFO_RATE': 24,   'REVERB_TIME': 86,
    'VCO1_SHAPE': 36
}

# Two extreme sound states for easy identification
PATCHES = {
    'Phase 1: MUFFLED DRONE': {
        'CUTOFF': 10, 'RESONANCE': 90, 'EG_ATTACK': 80, 'AMP_RELEASE': 100,
        'LFO_RATE': 5, 'REVERB_TIME': 10, 'VCO1_SHAPE': 0
    },
    'Phase 2: BRIGHT LEAD': {
        'CUTOFF': 120, 'RESONANCE': 10, 'EG_ATTACK': 0, 'AMP_RELEASE': 30,
        'LFO_RATE': 80, 'REVERB_TIME': 90, 'VCO1_SHAPE': 127
    }
}

# --- MAIN FUNCTION ---
def run_override_test():
    print("--- OVERRIDE DIAGNOSTIC (TWO PHASES) ---")
    
    # 1. Connect to SOUND Port
    ports = mido.get_output_names()
    xd_port_name = next((p for p in ports if "SOUND" in p), None)
    
    if not xd_port_name:
        print("Error: Minilogue 'SOUND' port not found.")
        sys.exit(1)
        
    port = mido.open_output(xd_port_name)
    print(f"Connected to: {xd_port_name}")

    try:
        # Start a drone note (C3)
        print("Playing Drone Note (C3)...")
        port.send(mido.Message('note_on', channel=MIDI_CHAN, note=48, velocity=100))
        
        for phase_name, target_values in PATCHES.items():
            
            print(f"\n--- {phase_name} ---")
            
            # 2. APPLY OVERWRITE
            for param, value in target_values.items():
                cc_num = XD_CC[param]
                
                # Send the CC message
                msg = mido.Message('control_change', channel=MIDI_CHAN, control=cc_num, value=value)
                port.send(msg)
                
            # 3. PRINT THE CURRENT STATE (The "Read" part of your idea)
            # We print what the synth *should* be doing based on our overwrite.
            print("  [CURRENT STATE SUMMARY]")
            
            # Print state in columns
            params = list(target_values.keys())
            values = list(target_values.values())
            
            # Format the output into two rows for cleaner reading
            print(f"    {params[0]:<15} {params[1]:<15} {params[2]:<15} {params[3]:<15}")
            print(f"    {values[0]:<15} {values[1]:<15} {values[2]:<15} {values[3]:<15}")
            
            print(f"    {params[4]:<15} {params[5]:<15} {params[6]:<15}")
            print(f"    {values[4]:<15} {values[5]:<15} {values[6]:<15}")
            
            # Pause to let the synth sound change
            time.sleep(4) 
            
        print("\n--- TEST COMPLETE ---")
        
    except KeyboardInterrupt:
        pass
        
    finally:
        # Stop the note and reset the filter
        port.send(mido.Message('note_off', channel=MIDI_CHAN, note=48, velocity=0))
        port.send(mido.Message('control_change', channel=MIDI_CHAN, control=74, value=100))
        port.close()

if __name__ == "__main__":
    run_override_test()