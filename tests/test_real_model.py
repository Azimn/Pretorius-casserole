"""Actual Ollama HTTP calls; never substitutes a mock for this gate."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from casserole.adapters.language_ollama import Ollama
from casserole.service import Service

@unittest.skipUnless(os.getenv("CASSEROLE_REAL_MODEL"), "requires live local Ollama model")
class RealModelTests(unittest.TestCase):
    def test_actual_provider_and_integrated_call(self):
        model=os.environ["CASSEROLE_REAL_MODEL"]
        provider=Ollama(model)
        identity=provider.identity()
        self.assertTrue(identity and identity["digest"])
        raw=provider.request("/api/chat",{"model":model,"stream":False,"messages":[{"role":"user","content":"Say hello in one sentence."}],"options":{"num_predict":32}})
        self.assertTrue(raw["message"]["content"].strip())
        with tempfile.TemporaryDirectory() as path:
            service=Service(Path(path),Path(".donors"),model=model,create=True)
            try:
                # Find an actual repair route using the pinned donor, not a forced fake trace.
                text=None
                for q in ("The turquoise arithmetic of my imaginary umbrella perplexes me.","Can you elucidate the implications of differential topology?", "Zorvex flimbles thrice, does it not?", "What do you make of the phrase xylophonic quasar?"):
                    _,_,trace=service.dialogue.propose(q)
                    if trace.get("route")=="repair":
                        text=q
                        break
                self.assertIsNotNone(text,"No actual repair route found in smoke corpus")
                delivered=[]
                reply=service.turn(text,delivered.append)
                self.assertEqual(delivered,[reply])
                self.assertEqual(service.model.calls,1)
                print(json.dumps({"model":identity,"direct_inference":True,"integrated_model_requests":service.model.calls,"reply":reply,"model_failures":service.model.failures}))
            finally:
                service.close()
