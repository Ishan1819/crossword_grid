# Agent Architecture

The system uses two LangChain agents:

- **Creator Agent**: initialised with `langchain.agents.create_agent`, the model configured by `NVIDIA_CREATOR_MODEL`, and a news classification tool. Deterministic Python code validates its selections, builds the grid, assigns coordinates, and calculates intersections.
- **Player Agent**: a reusable `create_player_agent()` factory creates isolated sessions for the sports, entertainment, and current-affairs personas. All three use the model configured by `NVIDIA_PLAYER_MODEL`, with separate prompts, conversation histories, and attempt state.

LangGraph workflows orchestrate creator generation, persona play, private evaluation, performance analysis, and learning. The private answer key is kept outside the player public puzzle and is never passed to player prompts.

```text
News -> Creator Agent -> Deterministic Grid -> Public Puzzle
                                      -> Private Answer Key
Public Puzzle + Persona News -> Three Isolated Player Agents
Private Key -> Evaluation -> Performance Analyzer -> Learning Engine
Learning State + Improvement Log -> Next Round
```

Persona results drive structured state adaptations in `state/creator_state.json`. Historical entries are appended atomically to `logs/improvement_log.json`. The player prompts and miss limits never change during training.

Run `python check_model_connections.py` to test each configured NVIDIA model before training.
