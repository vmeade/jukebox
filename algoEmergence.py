#!/usr/bin/python3
import mido
import sys
import random
import time
import math
import os

# --- CONFIGURATION ---
# This determines how fast the simulation updates
TICK_RATE = 0.1 # seconds
TICKS_PER_BEAT = 480

# --- HELPER: FILE NAMING ---
def get_next_filename(base_name="emergence", extension="mid"):
    i = 1
    while True:
        fname = f"{base_name}_{i:03d}.{extension}"
        if not os.path.exists(fname): return fname
        i += 1

# --- 1. THE PHYSICS ENGINE (Harmony as Gravity) ---

class MusicalEnvironment:
    def __init__(self):
        self.time_step = 0
        # System Variables
        self.tension = 0.1       # 0.0 (Calm) to 1.0 (Chaos)
        self.gravity_center = 60 # Middle C (The tonal center)
        self.viscosity = 0.8     # Resistance to movement (Rhythm density)
        
        # The Scale is the "Safe Zone"
        self.scale_mask = [0, 2, 4, 5, 7, 9, 11] # Major-ish start

    def update(self):
        """The world changes slowly on its own."""
        self.time_step += 1
        
        # 1. Brownian Motion of Tension (Random Walk)
        change = random.choice([-0.02, 0, 0.02])
        self.tension += change
        self.tension = max(0.05, min(0.95, self.tension))
        
        # 2. Gravity Shift (Modulation)
        # If tension gets too high, the "Key Center" cracks and moves
        if self.tension > 0.8 and random.random() < 0.05:
            shift = random.choice([-5, 5, 7])
            self.gravity_center += shift
            # Keep within range
            self.gravity_center = max(48, min(72, self.gravity_center))
            print(f"   >>> GRAVITY SHIFT: Center is now {self.gravity_center}")
            # Reset tension slightly after a shift (release)
            self.tension -= 0.3

        # 3. Viscosity changes (Rhythm gets faster/slower)
        # High tension = Low viscosity (Fast movement)
        target_viscosity = 1.0 - self.tension
        self.viscosity = (self.viscosity * 0.95) + (target_viscosity * 0.05)

# --- 2. THE AGENTS (The Musicians) ---

class Agent:
    def __init__(self, env, role):
        self.env = env
        self.role = role # 'Pad', 'Pulse', 'Spark'
        self.position = env.gravity_center
        self.velocity = 0
        self.cooldown = 0
        
    def decide(self):
        """Returns a Note or None based on rules."""
        self.cooldown -= 1
        if self.cooldown > 0: return None
        
        # Probability to act depends on Environment Tension vs Viscosity
        threshold = self.env.viscosity * 10 # Higher viscosity = harder to play
        roll = random.randint(0, 10)
        
        if roll < threshold and self.env.tension < 0.8:
            return None # Too thick to move
            
        # -- BEHAVIOR RULES --
        
        # Rule 1: Gravity (Pull towards center)
        dist = self.env.gravity_center - self.position
        # High tension weakens gravity (allows dissonance)
        gravity_strength = (1.0 - self.env.tension) * 0.5
        self.velocity += dist * gravity_strength
        
        # Rule 2: Excitement (Random jumps based on Heat)
        chaos = random.randint(-12, 12) * self.env.tension
        self.velocity += chaos
        
        # Apply Move
        self.position += int(self.velocity)
        
        # Snap to "Safe Zone" (Scale)
        # If tension is MAX, we ignore the scale (Free Jazz/Noise)
        if self.env.tension < 0.9:
            self.snap_to_scale()
            
        # Dampening
        self.velocity *= 0.5
        
        # Reset Cooldown based on Role
        if self.role == 'Pad': self.cooldown = random.randint(20, 50)
        if self.role == 'Pulse': self.cooldown = random.randint(2, 8)
        if self.role == 'Spark': self.cooldown = random.randint(1, 4)
        
        return int(self.position)

    def snap_to_scale(self):
        # Force position to nearest scale degree relative to gravity center
        rel_pos = (self.position - self.env.gravity_center) % 12
        if rel_pos not in self.env.scale_mask:
            self.position += 1 # Simple nudge

# --- MAIN SIMULATION LOOP ---

def run_simulation():
    print("--- ALGO-EMERGENCE: THE BIOSPHERE ---")
    print("1. Live Performance")
    print("2. Render to File (Simulated)")
    mode = input(">> ").strip()
    
    out_port = None
    midi_file = None
    track = None
    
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
        # Set a virtual tempo for the file
        track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(100)))
        print(f"Simulating to: {fname}")

    # INITIALIZE WORLD
    world = MusicalEnvironment()
    
    # Spawn Agents
    agents = []
    agents.append(Agent(world, 'Pad'))   # The Ground
    agents.append(Agent(world, 'Pad'))   # The Sky
    agents.append(Agent(world, 'Pulse')) # The Heartbeat
    agents.append(Agent(world, 'Spark')) # The Chaos
    
    print("\n>>> SIMULATION STARTED <<<")
    print("Press Ctrl+C to stop.")

    try:
        # Simulation steps
        sim_steps = 0
        max_steps = 2000 if mode == '2' else 999999
        
        while sim_steps < max_steps:
            sim_steps += 1
            world.update()
            
            # Visual Feedback
            bar_len = int(world.tension * 20)
            visual = "#" * bar_len
            if sim_steps % 5 == 0: # Don't spam print
                print(f"Tension: {world.tension:.2f} | Viscosity: {world.viscosity:.2f} | {visual}", end='\r')
            
            # Live Control: Map Tension to Filter Cutoff
            # High Tension = Bright Filter
            cutoff = int(30 + (world.tension * 90))
            if mode == '1':
                out_port.send(mido.Message('control_change', control=74, value=cutoff))
            elif mode == '2':
                track.append(mido.Message('control_change', control=74, value=cutoff, time=0))

            # Agents Act
            notes_active = []
            
            for agent in agents:
                note = agent.decide()
                
                if note:
                    vel = int(60 + (world.tension * 60)) # Higher tension = Louder
                    
                    # Offset octaves based on role
                    if agent.role == 'Pad': note -= 12
                    if agent.role == 'Spark': note += 12
                    
                    # Clamp MIDI range
                    note = max(0, min(127, note))
                    notes_active.append(note)
                    
                    # Send Note ON
                    if mode == '1':
                        out_port.send(mido.Message('note_on', note=note, velocity=vel))
                    elif mode == '2':
                        track.append(mido.Message('note_on', note=note, velocity=vel, time=0))

            # Time Step
            if mode == '1':
                # Dynamic Tempo: High tension = faster ticks
                dynamic_sleep = TICK_RATE * world.viscosity
                time.sleep(dynamic_sleep)
                
                # Turn off notes (Staccato simulation for Pulse/Spark, Legato for Pad)
                # For simplicity in this emergent model, we use a quick decay
                for n in notes_active:
                    out_port.send(mido.Message('note_off', note=n, velocity=0))
                    
            elif mode == '2':
                # In file mode, we must advance time
                delta = int(TICKS_PER_BEAT / 4) # 16th note grid approx
                # Turn off notes after delta
                # We attach the time delta to the first note_off event
                first = True
                if not notes_active:
                    # If no notes played, just advance time
                    track.append(mido.Message('note_off', note=0, velocity=0, time=delta))
                else:
                    for n in notes_active:
                        t = delta if first else 0
                        track.append(mido.Message('note_off', note=n, velocity=0, time=t))
                        first = False

    except KeyboardInterrupt:
        print("\nSimulation Halted.")
        if mode == '1': out_port.send(mido.Message('control_change', control=120, value=0))

    if mode == '2':
        midi_file.save(fname)
        print(f"\nSaved: {fname}")

if __name__ == "__main__":
    run_simulation()