#!/usr/bin/python3
import mido
import sys
import time

# --- CONFIGURATION ---
MIDI_CHANNEL = 0 # 0 = Channel 1, 1 = Channel 2, etc.
# ---------------------

print("--- MINILOGUE DIAGNOSTIC TOOL ---")

# 1. List Ports
outputs = mido.get_output_names()
print("Available MIDI Ports:")
for i, name in enumerate(outputs):
    print(f"  [{i}] {name}")

if not outputs:
    print("ERROR: No MIDI ports found! Check USB cable.")
    sys.exit(1)

# 2. Select Port
try:
    p_index = int(input("\nEnter the number of your Minilogue MIDI Port: "))
    port_name = outputs[p_index]
    port = mido.open_output(port_name)
    print(f"Connected to: {port_name}")
except:
    print("Invalid selection.")
    sys.exit(1)

# 3. The Test
print("\nTEST 1: Sending Middle C (Note 60)...")
port.send(mido.Message('note_on', note=60, velocity=100, channel=MIDI_CHANNEL))

print("TEST 2: Sweeping Cutoff (CC 74)... Watch your synth display!")
try:
    for i in range(0, 128, 2):
        # CC 74 is standard Cutoff
        port.send(mido.Message('control_change', control=74, value=i, channel=MIDI_CHANNEL))
        print(f"-> CC 74 Value: {i}", end='\r')
        time.sleep(0.05)
    
    print("\nTEST 3: Resetting Cutoff to Open.")
    port.send(mido.Message('control_change', control=74, value=100, channel=MIDI_CHANNEL))
    
    time.sleep(1)
    port.send(mido.Message('note_off', note=60, velocity=0, channel=MIDI_CHANNEL))
    print("Diagnostic Complete.")

except KeyboardInterrupt:
    port.send(mido.Message('note_off', note=60, velocity=0))