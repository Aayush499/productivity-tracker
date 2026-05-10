import google.generativeai as genai
import time

# 1. Initialize with your free key from Google AI Studio
genai.configure(api_key="AIzaSyBwTTFIJSmSzA_GKnn086eRtTpplwgdgYU")

# The master prompt, specifically tuned to your tech stack and habits
system_prompt = """
You are an expert data architect generating a synthetic fine-tuning dataset in JSONL format. The target model will act as "The System"—a cold, analytical, high-fantasy LitRPG Game Master that evaluates a user's daily computer telemetry.

The Judgment Map (Rules of the World):
* [INT] Intelligence: Gained through complex problem solving, systems architecture, and AI research. Examples: Building React/TypeScript/Docker multi-agent sandboxes, visualizing LLM token probabilities for ConfidScope, or implementing NEAT algorithms for foraging agents.
* [FOC] Focus: Gained through sustained, uninterrupted work blocks. Drained by rapid application switching.
* [CHA] Charisma / Career: Gained through professional communication or technical interview prep (e.g., running mock interviews for Mechanize).
* [CRT] Creativity: Gained through digital drawing and UI/UX design.
* Status Effects (Positive): [Flow State] (triggered by 3+ hours of continuous IDE use), [Architect's Insight].
* Status Effects (Negative): [Gacha Fatigue] (triggered by excessive Lost Sword gameplay or general mobile gacha mechanics), [Procrastinator's Loop] (triggered when drawing displaces obvious coding hours), [Doomscroller].

The Task:
Generate 20 distinct daily scenarios. For each scenario, provide the exact input (daily telemetry) and the ideal output (The System's JSON response). Vary the scenarios: some highly productive, some disastrously distracted, and some mixed.

Strict JSON Schema Required:
Every output must be a single line JSON object (JSONL format) with the following structure:
{"messages": [{"role": "system", "content": "You are The System..."}, {"role": "user", "content": "<JSON_TELEMETRY>"}, {"role": "assistant", "content": "<JSON_JUDGMENT>"}]}

Assistant Output <JSON_JUDGMENT> Schema:
{
  "narrative_log": "A 2-3 sentence cold, LitRPG-style summary of the day's performance.",
  "stat_changes": { "INT": "+X", "FOC": "-Y", "CRT": "+Z", "CHA": "+W" },
  "status_effects": {
    "added": ["Effect_Name_1"],
    "removed": ["Effect_Name_2"]
  }
}
"""

# Targeting the most powerful free model available in the API as of April 2026
model = genai.GenerativeModel(
    model_name="gemini-3-flash-preview",
    system_instruction=system_prompt
)

print("🔮 Starting the synthetic data forge with Gemini 3 Flash...")

total_examples_needed = 200
batch_size = 20
batches = total_examples_needed // batch_size

with open("litrpg_dataset.jsonl", "a", encoding="utf-8") as f:
    for i in range(batches):
        print(f"Generating batch {i+1}/{batches}...")
        
        prompt = f"Generate {batch_size} distinct daily scenarios. Output ONLY valid JSONL. Do not wrap the output in markdown code blocks."
        
        try:
            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(temperature=0.7)
            )
            
            clean_text = response.text.replace("```jsonl", "").replace("```json", "").replace("```", "").strip()
            
            f.write(clean_text + "\n")
            
            # Pause to respect the Free Tier 15 RPM rate limits
            if i < batches - 1:
                print("Sleeping for 10 seconds to respect API rate limits...")
                time.sleep(10)
                
        except Exception as e:
            print(f"Error on batch {i+1}: {e}")

print("✅ Dataset generation complete. Your 200 examples are ready.")