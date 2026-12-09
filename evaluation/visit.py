"""Whole-character CPU visit evidence; not a human quality certification."""
import argparse,json,time,tempfile,statistics
from pathlib import Path
from casserole import Engine,OllamaRenderer
VISIT=[
 ("Good morning.",1),
 ("May I take a seat?",2),
 ("I started working on a painting.",3),
 ("I have been trying to understand the use of colour.",4),
 ("Suppose a river flowed uphill.",5),
 ("What else might follow?",6),
 ("I disagree with you. I am not convinced.",7),
 ("My sister is unwell.",8),
 ("What do you think of imagination?",9),
 ("What do you know about zeppelins?",10),
 ("Quite.",11),
 ("I must go. Good morning.",200),
 ("Hello.",300),
 ("Let us return to the subject of painting.",301),
]
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model")
    p.add_argument("--dialogue-model")
    p.add_argument("--architecture",choices=["blenderbot","dialogpt"])
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.model and a.dialogue_model: p.error("select one renderer")
    if a.dialogue_model:
        from casserole.dialogue_models import DialogueRenderer
        renderer=DialogueRenderer(a.dialogue_model,a.architecture)
    else: renderer=OllamaRenderer(a.model) if a.model else None
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"state.sqlite3"
        engine=Engine(path,renderer)
        try:
            for idx,(text,tick) in enumerate(VISIT):
                if idx==12:engine.close();engine=Engine(path,renderer)
                start=time.perf_counter()
                out=engine.step("pretorius","visitor",text,tick)
                row={"input":text,"tick":tick,**out.as_dict(),"seconds":round(time.perf_counter()-start,4)}
                rows.append(row);print(json.dumps(row),flush=True)
                if idx==10:
                    out=engine.poll("pretorius","visitor",150)
                    if out:
                        row={"input":None,"tick":150,**out.as_dict(),"seconds":None}
                        rows.append(row);print(json.dumps(row),flush=True)
            assert engine.store.social("pretorius","visitor").encounters==2
        finally:engine.close()
    counts={mode:sum(r["mode"]==mode for r in rows) for mode in ("direct","retrieved","refined","original","silence")}
    summary={"model":a.model or a.architecture,"turns":len(rows),"modes":counts,
             "inference_attempts":sum(r["model_attempted"] for r in rows),
             "inference_errors":sum(bool(r["model_error"]) for r in rows),
             "generated_tokens":sum((r["metrics"] or {}).get("eval_count",0) for r in rows),
             "scored_candidates":sum((r["metrics"] or {}).get("scored_candidates",0) for r in rows),
             "median_seconds":statistics.median(r["seconds"] for r in rows if r["seconds"] is not None),
             "human_qualification":"not_assessed","total_runtime_peak_ram":None}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps({"rows":rows,"summary":summary},indent=2))
    print(json.dumps(summary),flush=True)
    if renderer and not counts["refined"]+counts["original"]:raise RuntimeError("No verified neural contribution")
if __name__=="__main__":main()
