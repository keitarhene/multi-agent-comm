# test_local_model.py
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from pathlib import Path

MODEL_DIR = Path("llm_models")  # folder containing model.safetensors + tokenizer files

print("Using model dir:", MODEL_DIR.resolve())

# load tokenizer (will raise helpful message if missing)
tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)

# load model (transformers will detect safetensors)
print("Loading model (this may take a little while)...")
model = AutoModelForCausalLM.from_pretrained(MODEL_DIR, trust_remote_code=True)
model = model.to("cpu")
model.eval()

prompt = "Explain why the sky is blue in one sentence."
inputs = tokenizer(prompt, return_tensors="pt")
with torch.no_grad():
    outputs = model.generate(**inputs, max_new_tokens=60, do_sample=True, top_p=0.95, temperature=0.7)

print("\n=== Model answer ===")
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
