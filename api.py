from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from envs.multicore_processor import MultiCoreProcessorEnv
from stable_baselines3 import PPO

app = FastAPI(title="AI CPU Scheduler API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

print("Loading AI Model...")
model = PPO.load("results/models/PPO_Multicore/ppo_multicore_scheduler.zip")

@app.get("/simulate")
def run_simulation(steps: int = 50, spike: int = 0):
    env = MultiCoreProcessorEnv()
    obs, _ = env.reset()
    
    if spike > 0:
        env.load = min(500.0, float(spike))
        obs[8] = env.load 
        
    history = []
    
    for _ in range(steps):
        action, _ = model.predict(obs, deterministic=True)
        obs, reward, terminated, truncated, _ = env.step(action)
        
        history.append({
            "temps": obs[0:4].tolist(),
            "freqs": obs[4:8].tolist(),
            "load": float(obs[8]),
            "reward": float(reward)
        })
        
        if terminated or truncated:
            break
            
    return {"status": "success", "total_steps": len(history), "data": history}