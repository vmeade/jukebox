#!/usr/bin/python3
import mido
import sys
import time
import math

# --- CONFIGURATION ---
# Change this if your "Channel Hunter" found a different channel (0=Ch1)
MIDI_CHAN = 0 
CC_CUTOFF = 74 
CC_RESONANCE = 71

print("--- MATHEMATICAL FORMULA ENGINE ---")

# 1. Connect to SOUND Port
ports = mido.get_output_names()
xd_port_name = next((p for p in ports if "SOUND" in p), None)
if not xd_port_name:
    print("Error: Minilogue SOUND port not found.")
    sys.exit(1)

print(f"Targeting: {xd_port_name}")
port = mido.open_output(xd_port_name)

try:
    print("\n>>> INITIALIZING PHYSICS ENGINE <<<")
    # 1. Set Resonance HIGH so the sweep is obvious (whistling sound)
    port.send(mido.Message('control_change', channel=MIDI_CHAN, control=CC_RESONANCE, value=80))
    
    # 2. Play a low drone note (C2)
    print("Playing Drone Note...")
    port.send(mido.Message('note_on', channel=MIDI_CHAN, note=36, velocity=100))
    
    start_time = time.time()
    
    print("Applying Sine Wave to Filter Cutoff...")
    print("Press Ctrl+C to stop.")

    while True:
        # --- THE MATH ---
        # Get current time
        now = time.time() - start_time
        
        # Calculate Sine Wave (Oscillates between -1 and 1)
        # Speed = 2.0 (Fairly fast breathing)
        oscillation = math.sin(now * 2.0)
        
        # Map [-1, 1] to MIDI [0, 127]
        # Formula: (sin + 1) / 2 * 127
        midi_value = int((oscillation + 1) / 2 * 127)
        
        # Send the value to the Cutoff Knob (CC 74)
        port.send(mido.Message('control_change', channel=MIDI_CHAN, control=CC_CUTOFF, value=midi_value))
        
        # Visualization bar
        bar = "#" * (midi_value // 5)
        print(f"Cutoff: {midi_value:03} [{bar:<25}]", end='\r')
        
        # Update rate (approx 20 times per second is smooth enough)
        time.sleep(0.05)

except KeyboardInterrupt:
    print("\nStopping...")
    port.send(mido.Message('note_off', channel=MIDI_CHAN, note=36, velocity=0))
    # Reset Cutoff to open
    port.send(mido.Message('control_change', channel=MIDI_CHAN, control=CC_CUTOFF, value=100))
    port.close()