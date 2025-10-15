import asyncio
import websockets
import json
import os
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_DIR = os.path.join(os.getcwd(), "llm_models")
tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForCausalLM.from_pretrained(MODEL_DIR)

async def run_agent(name, role):
    uri = f"ws://localhost:8000/ws/{name}"
    while True:
        try:
            async with websockets.connect(uri) as websocket:
                print(f"✅ {name} connected")
                await websocket.send(json.dumps({"type": "register", "name": name, "role": role}))

                # Send first message to start conversation
                await websocket.send(json.dumps({
                    "type": "message",
                    "sender": name,
                    "recipient": "broadcast",
                    "content": f"Hello from {name}!"
                }))

                while True:
                    msg = await websocket.recv()
                    data = json.loads(msg)
                    incoming = data.get("text") or data.get("content") or "Hello"

                    print(f"📨 {name} received: {incoming}")

                    prompt = f"{role} received: {incoming}\nRespond briefly:"
                    inputs = tokenizer(prompt, return_tensors="pt")
                    outputs = model.generate(**inputs, max_new_tokens=50)
                    reply = tokenizer.decode(outputs[0], skip_special_tokens=True)

                    await websocket.send(json.dumps({
                        "type": "message",
                        "sender": name,
                        "recipient": "broadcast",
                        "content": reply
                    }))
                    print(f"💬 {name} replied: {reply[:60]}...")
        except Exception as e:
            print(f"⚠️ {name} disconnected or error: {e}. Reconnecting in 3s...")
            await asyncio.sleep(3)

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python agent_sim.py <AgentName> <Role>")
    else:
        asyncio.run(run_agent(sys.argv[1], sys.argv[2]))

