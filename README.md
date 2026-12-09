# Casserole V2: conversational character engine

An independent research implementation. The former integration is preserved on integration/casserole-v1. V2 does not require Pretorius 1.0, MINIMUS, Pretorius 2015, Ollama, or a cloud service to run its non-neural core. The first character is an authored interpretation of Doctor Pretorius, not a migrated individual or a reproduction of his prior memories. Character state is independent of model weights.

Python 3.11+; standard-library core. Start from the repository root:

    python -m casserole --state character.sqlite3 --partner visitor
    python -m unittest discover -s tests -v
    python -m evaluation.visit --output evidence.json

Optional local model integration (install and run Ollama separately; download once, then run offline):

    ollama pull smollm2:135m
    python -m casserole --state character.sqlite3 --partner visitor --model smollm2:135m
    python -m evaluation.visit --model smollm2:135m --output hybrid-evidence.json

Type /tick to advance an idle opportunity, /leave to end the visit, /quit to close the host. Ordinary farewell also ends the visit. Multiple characters and partners can share the SQLite file and one renderer object via the Python API; no inference happens for unattended characters. Engine.step returns a committed output decision, not proof of physical speech or human perception. The CLI prints that decision; external games should own their delivery acknowledgments.

Read DESIGN.md, RESEARCH.md and EVALUATION.md before extending this prototype. Optional dialogue-specialist adapter: install CPU PyTorch and transformers 4.x, download a local checkpoint directory, then use --dialogue-model PATH --architecture blenderbot (90M) or dialogpt (117M). This path ranks valid authored variants using conditional sequence likelihood rather than prompting the model to follow instructions; unknown dialogue may use constrained original question generation. No runtime network required. CI exercises both checkpoint families; first results pending.

Current limits: small seed corpus, shallow intent and topic extraction, limited fact/world API, constrained choice and novel question generation rather than unrestricted paraphrasing, one active engine call at a time, no trained weights, no ASR/TTS, no human quality certification, no measured complete runtime memory floor. No legacy brain or dialogue code is silently used. CI executes deterministic and actual local-model paths; test outcomes must be inspected. All characters currently share the initial authored Pretorius response library, even though their state is isolated; configurable character content is still needed.
