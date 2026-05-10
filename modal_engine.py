import modal

app = modal.App("example-get-started")


@app.function()
def square(x):
    print("This code is running on a remote worker!")
    return x**2


@app.local_entrypoint()
def main():
    print("the square is", square.remote(42))
import modal
from pydantic import BaseModel

# 1. Define the infrastructure
app = modal.App("system-game-master")

# 2. Define the container environment (installing vLLM, the industry standard inference engine)
vllm_image = modal.Image.debian_slim().pip_install("vllm", "huggingface_hub")

class PromptRequest(BaseModel):
    system_prompt: str
    user_data: str

# 3. Define the GPU class. 
# We use an A100 because a 27B parameter model is massive.
@app.cls(gpu="A100", image=vllm_image, secrets=[modal.Secret.from_name("HF_TOKEN")], timeout=120)
class GameMasterModel:
    @modal.enter()
    def load_model(self):
        from vllm import LLM
        print("Cold Booting Gemma 4 31B into VRAM...")
        # vLLM optimizes memory and makes generation insanely fast
        self.llm = LLM(model="google/gemma-4-31b", max_model_len=4096)

    @modal.fastapi_endpoint(method="POST")
    def evaluate_day(self, request: PromptRequest):
        from vllm import SamplingParams
        import json
        
        # We format the prompt to force JSON output
        full_prompt = f"""<start_of_turn>user
{request.system_prompt}
Daily Telemetry: {request.user_data}
Output strictly valid JSON.<end_of_turn>
<start_of_turn>model
{{"""
        
        # Stop generating if it tries to spit out markdown code blocks
        sampling_params = SamplingParams(temperature=0.2, max_tokens=500, stop=["```"])
        
        output = self.llm.generate([full_prompt], sampling_params)
        response_text = "{" + output[0].outputs[0].text
        
        try:
            # Verify it's clean JSON before returning
            return json.loads(response_text)
        except json.JSONDecodeError:
            return {"error": "LLM failed to output pure JSON", "raw": response_text}