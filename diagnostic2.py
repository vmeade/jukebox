#!/usr/bin/python3
import mido
import sys
import time

print("--- KORG CHANNEL HUNTER ---")

# 1. Find the "SOUND" Port
outputs = mido.get_output_names()
# We specifically look for the word "SOUND" now
target_name = next((p for p in outputs if "SOUND" in p), None)

if not target_name:
    print("Error: Could not find a 'SOUND' port for Minilogue.")
    print("Available:", outputs)
    sys.exit(1)

print(f"Targeting: {target_name}")
port = mido.open_output(target_name)

print("\nScanning all 16 MIDI Channels...")
print("Listen for a note! (Press Ctrl+C when you hear it)")

try:
    # Loop through Channels 0 to 15 (which appear as 1-16 on the synth)
    for channel_id in range(16):
        print(f"Ping -> Channel {channel_id + 1}...")
        
        # Play a loud Note
        port.send(mido.Message('note_on', note=60, velocity=120, channel=channel_id))
        time.sleep(0.5)
        port.send(mido.Message('note_off', note=60, velocity=0, channel=channel_id))
        time.sleep(0.1)

    print("\n--- Scan Complete ---")
    print("If you heard nothing, check the Volume knob or 'Global Settings > MIDI Ch' on the synth.")

except KeyboardInterrupt:
    for i in range(16):
        port.send(mido.Message('note_off', note=60, velocity=0, channel=i))