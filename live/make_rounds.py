"""Ask GPT-2 small how likely each word in prompts.txt is, and save the answers to rounds.json."""
import json, pathlib, random
import torch
from transformers import GPT2LMHeadModel, GPT2TokenizerFast

here = pathlib.Path(__file__).parent
tok, model = GPT2TokenizerFast.from_pretrained("gpt2"), GPT2LMHeadModel.from_pretrained("gpt2").eval()
rounds = []
for line in (here / "prompts.txt").read_text(encoding="utf8").splitlines():
    if not line.strip() or line.startswith("#"): continue
    prompt, words, truth = ([s.strip() for s in line.split("|")] + [""])[:3]
    words = [w.strip() for w in words.split(",")]
    ids = [tok.encode(" " + w) for w in words]
    assert len(words) == 4 and all(len(i) == 1 for i in ids), f"need four single-token words: {line}"
    with torch.no_grad():
        probs = model(torch.tensor([[tok.bos_token_id] + tok.encode(prompt)])).logits[0, -1].softmax(-1)
    options = [[w, round(probs[i[0]].item(), 5)] for w, i in zip(words, ids)]
    random.Random(prompt).shuffle(options)
    rounds.append({"prompt": prompt, "options": options, "truth": truth})
(here / "rounds.json").write_text(json.dumps(rounds, indent=1), encoding="utf8")
print(len(rounds), "rounds")
