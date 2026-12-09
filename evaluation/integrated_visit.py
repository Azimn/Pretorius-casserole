"""Live sequential three-component visit; no standalone comparison arms."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from casserole.service import Service
from casserole.adapters.language_ollama import Ollama

INPUTS = (
    "Good evening.", "May I sit down?",
    "I have been thinking about the nature of chance.",
    "Suppose the moon were made of glass. What would change?",
    "That is an intriguing thought. What else might follow?",
    "A friend has been distant lately. I cannot tell why.",
    "I disagree with you, but perhaps I have misunderstood.",
    "What is your opinion of imagination?",
    "We have wandered rather far from the subject of chance.",
    "I must go for now. Good evening.",
)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model",default="smollm2:135m")
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--diagnostic",action="store_true",help="Record gate failure without failing this optional model configuration")
    a=p.parse_args()
    provider=Ollama(a.model)
    identity=provider.identity()
    model_info=next((m for m in provider.request("/api/tags").get("models",[]) if m.get("name")==a.model or m.get("model")==a.model),{})
    if not identity or not identity["digest"]:
        raise RuntimeError("Installed model required")
    rows=[]
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        service=Service(root,Path(".donors"),model=a.model,create=True)
        try:
            for i,text in enumerate(INPUTS):
                if i==6:
                    service.close()
                    service=Service(root,Path(".donors"),model=a.model)
                emitted=[]
                start=perf_counter()
                reply=service.turn(text,emitted.append)
                if emitted != ([reply] if reply else []):
                    raise RuntimeError("Receipt mismatch")
                rows.append({"input":text,"reply":reply,"seconds":round(perf_counter()-start,3),
                    "selection":service.last_selection,"outcome":service.model.last_outcome,
                    "feedback":service.last_feedback,"cognitive_input":service.last_cognitive_input,
                    "inference":service.model.last_metrics,"scaffold":service.model.last_scaffold,
                    "deliberation":service.last_deliberation,"restart":i==6})
                print(json.dumps(rows[-1],ensure_ascii=False),flush=True)
            history=service.journal.history(service.visitor)
            assert history == [(r["input"],r["reply"]) for r in rows]
        finally:
            service.close()
    summary={"turns":len(rows),"collaborative":sum(r["selection"]=="collaborative" for r in rows),
             "native_feedback":sum((r["feedback"] or {}).get("status")=="processed" for r in rows),
             "cognitive_carryover":sum(bool(r["cognitive_input"]) for r in rows),
             "pre_expression_deliberations":sum(bool(r["deliberation"]) for r in rows),
             "selected_expressions":sum(r["outcome"]=="validated_selection" and r["selection"]=="collaborative" for r in rows),
             "grounded_rule_fallbacks":sum(r["selection"]=="grounded_rules" for r in rows)}
    if __package__:
        from .quality import inspect_visit
    else:
        from quality import inspect_visit
    summary["conversation_quality"] = inspect_visit(rows)
    from statistics import median
    summary["resource_profile"]={"model_file_bytes":model_info.get("size"),
        "model_parameters":model_info.get("details",{}).get("parameter_size"),
        "quantization":model_info.get("details",{}).get("quantization_level"),
        "context_limit":2048,"cpu_only":True,
        "median_turn_seconds":round(median(r["seconds"] for r in rows),3),
        "scaffolded_turns":sum(r["scaffold"] is not None for r in rows),
        "generated_tokens":sum((r["inference"] or {}).get("eval_count",0) for r in rows),
        "model_turns":sum(r["inference"] is not None for r in rows),
        "human_qualification":False,
        "peak_total_ram_bytes":None}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps({"model":identity,"rows":rows,"summary":summary},indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(summary),flush=True)
    # Selection is a linguistic contribution, not an invented idea; do not
    # require post-speech reflection on a host-authored option.
    if summary["collaborative"] < 3 or summary["pre_expression_deliberations"] < 3 or not summary["conversation_quality"]["mechanical_gate"]:
        print("Whole-system reciprocal contribution gate not met",flush=True)
        if not a.diagnostic:
            raise RuntimeError("Whole-system reciprocal contribution gate not met")
if __name__=="__main__":
    main()
