import json
from file_manager import get_next_filename # Import the utility

# --- CONCEPTUAL LLM INTERFACE ---
# REPLACE THIS WITH YOUR ACTUAL LLM CLIENT/API CALL
class LLMClient:
    def generate_json(self, prompt):
        """Simulates calling an LLM API and forcing JSON output."""
        # The LLM's output must conform to the STRUCTURE_FORMAT specified below.
        
        # In a real scenario, this would be an API call:
        # response = client.generate(prompt, response_format={"type": "json_object"})
        
        # For demonstration, we return a dynamic, complex structure:
        print("  [LLM] Simulating complex musical generation...")
        
        complexity = random.randint(1, 10)
        
        # This structure is far more complex than the previous hardcoded lists
        ai_structure = {
            "title": f"Ambient Dream {complexity}.0",
            "tempo": 70,
            "root_key": 60, # MIDI note 60 = C4
            "global_scale": [0, 2, 4, 7, 9], # Pentatonic
            "structure_map": [
                {"section": "Verse", "mood": "Nebula", "progression": [1, 5, 6, 4]},
                {"section": "Chorus", "mood": "Nebula_Bright", "progression": [4, 1, 5, 1]},
                {"section": "Verse", "mood": "Ambient_Sweep", "progression": [6, 4, 1, 5]},
                {"section": "Bridge", "mood": "Nebula_Bright", "progression": [2, 5, 1, 1], "chaos_on": True},
                {"section": "Outro", "mood": "Nebula", "progression": [6, 1], "repeats": 4}
            ]
        }
        return json.dumps(ai_structure)

def generate_song_structure(style_prompt):
    """Generates the song structure using the LLM and saves it with auto-increment."""
    
    client = LLMClient()
    
    # 1. Craft the Prompt (Tell the LLM exactly what format is required)
    full_prompt = (
        f"Generate a complex song structure in the style of: '{style_prompt}'. "
        "The output MUST be a single JSON object. "
        "Use only the following scale degrees: 1, 2, 3, 4, 5, 6, 7. "
        "The object must contain: 'title', 'tempo', 'root_key', 'global_scale' (list of MIDI intervals), "
        "and a 'structure_map' (list of sections, each with 'section', 'mood', and 'progression')."
    )
    
    # 2. Get LLM Output
    json_data = client.generate_json(full_prompt)
    
    # 3. Save with Auto-Increment
    new_filename = get_next_filename()
    
    with open(new_filename, 'w') as f:
        f.write(json_data)
        
    print(f"\n✅ New composition saved to: {new_filename}")
    return new_filename