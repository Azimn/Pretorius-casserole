import argparse
from . import Engine,OllamaRenderer
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--state",default="character.sqlite3")
    p.add_argument("--character",default="pretorius")
    p.add_argument("--partner",default="visitor")
    p.add_argument("--model")
    p.add_argument("--dialogue-model",help="local model directory")
    p.add_argument("--architecture",choices=["blenderbot","dialogpt"])
    a=p.parse_args()
    if a.model and a.dialogue_model: p.error("select one renderer")
    if a.dialogue_model and not a.architecture: p.error("--architecture required")
    if a.dialogue_model:
        from .dialogue_models import DialogueRenderer
        renderer=DialogueRenderer(a.dialogue_model,a.architecture)
    else: renderer=OllamaRenderer(a.model) if a.model else None
    engine=Engine(a.state,renderer)
    tick=engine.store.social(a.character,a.partner).last_tick
    try:
        while True:
            try: line=input("Visitor: ").strip()
            except (EOFError,KeyboardInterrupt): break
            if line=="/quit": break
            if not line: continue
            tick+=1
            if line=="/tick": tick+=100; out=engine.poll(a.character,a.partner,tick)
            else: out=engine.step(a.character,a.partner,"I must go." if line=="/leave" else line,tick)
            if out and out.text: print("Pretorius:",out.text,flush=True)
    finally: engine.close()
if __name__=="__main__": main()
