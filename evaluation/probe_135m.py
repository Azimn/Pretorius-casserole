"""Actual local CPU experiment, not a conversational quality certification."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from casserole.adapters.language_ollama import Ollama
from casserole.service import Service

INPUTS = (
    "Good evening.",
    "May I sit down?",
    "The turquoise arithmetic of my imaginary umbrella perplexes me.",
    "Can you elucidate the implications of differential topology?",
    "Zorvex flimbles thrice, does it not?",
    "What do you make of the phrase xylophonic quasar?",
    "Suppose the moon were made of glass. What would change?",
    "My friend has been unusually distant. I wonder what to make of it.",
    "A machine that paints dreams sounds rather beautiful, don't you think?",
    "Tell me what an experiment might reveal about the nature of chance.",
)

def trial(root, model, text):
    service = Service(root, Path(".donors"), model=model, create=True)
    try:
        _, rule, trace = service.dialogue.propose(text)
        out=[]
        start=perf_counter()
        reply=service.turn(text,out.append)
        assert out==[reply]
        return {"reply":reply,"rule_candidate":rule,"route":trace.get("route"),
                "seconds":round(perf_counter()-start,3),
                "selection":service.last_selection,
                "model_outcome":service.model.last_outcome if service.model else None,
                "model_calls":service.model.calls if service.model else 0}
    finally:
        service.close()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model",default="smollm2:135m")
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    provider=Ollama(a.model)
    identity=provider.identity()
    if not identity or not identity["digest"]:
        raise RuntimeError("Real local model not installed")
    direct=provider.request("/api/chat",{"model":a.model,"stream":False,
        "messages":[{"role":"user","content":"In one sentence, give an interesting analogy for memory."}],
        "options":{"num_predict":48,"num_ctx":2048,"temperature":0,"num_gpu":0}})
    results={"schema":"casserole.model-probe.v1","model":identity,
        "direct_reply":direct["message"]["content"],"rows":[]}
    for text in INPUTS:
        # Fresh state per paired turn removes cross-condition history carryover.
        with TemporaryDirectory() as tmp:
            offline=trial(Path(tmp)/"offline",None,text)
            hybrid=trial(Path(tmp)/"hybrid",a.model,text)
        row={"input":text,"offline":offline,"hybrid":hybrid}
        results["rows"].append(row)
        print(json.dumps(row,ensure_ascii=False),flush=True)
    rows=results["rows"]
    results["summary"]={"paired_cases":len(rows),
        "model_requests":sum(x["hybrid"]["model_calls"] for x in rows),
        "model_selected":sum(x["hybrid"]["selection"]=="model" for x in rows),
        "different_reply":sum(x["hybrid"]["reply"]!=x["offline"]["reply"] for x in rows),
        "rule_fallback":sum(x["hybrid"]["selection"]=="rules" and x["hybrid"]["model_calls"]>0 for x in rows)}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(results["summary"]),flush=True)
    if not results["summary"]["model_requests"]:
        raise RuntimeError("No integrated inference exercised")
if __name__=="__main__":
    main()
