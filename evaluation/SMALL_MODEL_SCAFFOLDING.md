# Small-model expression scaffolding
Research-informed implementation, not a claim that cited projects demonstrate 135M human-like dialogue.

- Guidance (https://github.com/guidance-ai/guidance): interleave deterministic control and generated text. Insert structure rather than asking the model to regenerate it.
- LMQL (https://lmql.ai/docs/language/constraints.html): constrained choices and token masking. Future constrained choice/slot realization if needed; not implemented in this pass.
- llama.cpp GBNF (https://github.com/ggml-org/llama.cpp/tree/master/grammars): output grammars. Could enforce narrow nonlinguistic selections, not factual correctness or naturalness.
- FunctionGemma 270M (https://ai.google.dev/gemma/docs/functiongemma): task-specific specialization and fine-tuning; consider a small supervised completion corpus only after real failures are collected.
- SmolLM2 base and instruct (https://huggingface.co/HuggingFaceTB/SmolLM2-135M): distinguish pretrained continuation from instruction-tuned behavior. Existing Ollama artifact remains pinned by recorded digest; future base/instruct evaluation must stay inside the same integrated character.
- Ollama raw generation (https://github.com/ollama/ollama/blob/main/docs/api.md): use /api/generate with raw=true to supply a literal unfinished sentence, instead of requesting an entire new assistant message.

Implemented: contextual social act -> host-selected varying linguistic stem -> compact previous actual exchange, public disposition, native affect/tendency -> raw model continuation -> validate combined utterance -> donor speech receipt -> native cognitive feedback. General speech acts and demonstration examples are not benchmark answers. One bounded call per deliberative turn. Habitual and protected acts still bypass generation. The prefix is host-authored, not a verified inner thought. No private autobiographical content is passed or invented. Semantic accuracy and human acceptance remain unproven. Test all three installed sizes under the same scaffold, report actual transcripts, tokens and timings. Do not train on the evaluation scenarios. No new runtime dependency.
