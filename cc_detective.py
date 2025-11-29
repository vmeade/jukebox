#!/usr/bin/python3
import mido
import sys
import time

print("--- MIDI SIGNAL PROBE ---")

# 1. FIND THE PORT
ports = mido.get_output_names()
xd_port_name = next((p for p in ports if "SOUND" in p), None)

if not xd_port_name:
    print("Error: Minilogue SOUND port not found.")
    print("Found:", ports)
    sys.exit(1)

print(f"Connected to: {xd_port_name}")
port = mido.open_output(xd_port_name)

print("\nScanning for the 'Secret Channel'...")
print("I will send a Note, then wiggle the Cutoff Knob on all 16 channels.")
print("WATCH YOUR MINILOGUE DISPLAY.\n")

try:
    # Loop through all 16 MIDI channels (0-15 in code, 1-16 on synth)
    for chan in range(16):
        print(f"--- TESTING CHANNEL {chan+1} (ID: {chan}) ---")
        
        # 1. Play Note (To confirm sound works)
        note_msg = mido.Message('note_on', channel=chan, note=60, velocity=80)
        port.send(note_msg)
        
        # 2. Wiggle the Cutoff Knob (CC 74)
        # We send value 0 (Closed) then value 127 (Open)
        cc_low = mido.Message('control_change', channel=chan, control=74, value=0)
        cc_high = mido.Message('control_change', channel=chan, control=74, value=127)
        
        # PRINT THE EXACT SIGNAL MESSAGES (As you requested)
        print(f"   [Signal Sent] {cc_low}")
        port.send(cc_low)
        time.sleep(0.2)
        
        print(f"   [Signal Sent] {cc_high}")
        port.send(cc_high)
        time.sleep(0.2)
        
        # Turn note off
        port.send(mido.Message('note_off', channel=chan, note=60, velocity=0))
        
        # Pause for you to notice
        time.sleep(0.5)

    print("\nScan Complete.")

except KeyboardInterrupt:
    port.close()