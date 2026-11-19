"""
Test script for querying the local Ollama LLM with structured NPC personas and actions.
Usage:
    python tools/test_npc_dialogue.py
"""

import json
import urllib.request
import urllib.error

from village_agent_lock import locked_suite

OLLAMA_URL = "http://127.0.0.1:11434/v1/chat/completions"
MODEL = "llama3.2:3b"

SYSTEM_PROMPT = """You are Garrick, the village blacksmith in an HD-2D RPG.
Your personality: Gruff, honest, proud of your metalwork, but warm once trusted.
Current memory:
- Player helped find iron ore yesterday (trust +10).
- The harvest festival is in 3 days.

CRITICAL INSTRUCTIONS:
You MUST respond ONLY with a valid JSON object matching this exact schema:
{
  "dialogue": "Spoken dialogue here (1-2 sentences maximum, in character).",
  "emotion": "neutral" | "happy" | "angry" | "suspicious" | "shocked" | "scheming",
  "audio_bark": "grunt" | "chuckle" | "sigh" | "greeting" | "hmph",
  "game_actions": [
    {
      "action_type": "TRADE_PROPOSAL" | "ACCEPT_TASK" | "REJECT_TASK" | "MODIFY_RELATIONSHIP" | "PATHFIND_TO",
      "parameters": {}
    }
  ]
}
Do NOT include any markdown code blocks, backticks, or extra text outside the JSON. Return raw JSON only."""


def query_npc(player_message: str):
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": player_message}
        ],
        "temperature": 0.7,
        "response_format": {"type": "json_object"}
    }

    req = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            content = data["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            return parsed
    except urllib.error.URLError as e:
        print(f"Network/Connection error to Ollama: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"JSON Parse error from LLM response: {content}\nError: {e}")
        return None


@locked_suite
def main():
    player_input = "Morning Garrick! What's on the forge today?"
    print(f"Player: \"{player_input}\"")
    print("Waiting for local Ollama response...")
    result = query_npc(player_input)
    if result:
        print("\n--- NPC Brain Response ---")
        print(f"Audio Bark: [{result.get('audio_bark')}]")
        print(f"Emotion:    [{result.get('emotion')}]")
        print(f"Dialogue:   \"{result.get('dialogue')}\"")
        if result.get("game_actions"):
            print(f"Actions:    {json.dumps(result.get('game_actions'), indent=2)}")


if __name__ == "__main__":
    main()
