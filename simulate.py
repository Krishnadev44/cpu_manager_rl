from envs.processor import ProcessorEnv
from stable_baselines3 import PPO
import time

env = ProcessorEnv()
model_path = "results/models/PPO/ppo_cpu_scheduler.zip"
model = PPO.load(model_path)

obs, info = env.reset()
print("Starting AI Simulation...\n")

total_reward = 0
step_count = 0

while(True):

    action, _states = model.predict(obs, deterministic=True)
    

    obs, reward, terminated, truncated, info = env.step(action)
    total_reward += reward
    step_count += 1
    
    temp, load, freq = obs
    action_name = ["Throttled (-0.5)", "Stayed (0.0)", "Boosted (+0.5)"][action]
    
    print(f"Step {step_count}: AI {action_name}")
    print(f"  -> CPU Status: Temp={temp:.1f}C, Load={int(load)}, Freq={freq}GHz")
    
    time.sleep(0.1) 
    
    if(terminated or truncated):
        break

print("-" * 50)
print(f"Simulation Finished after {step_count} steps.")
print(f"Final Reward: {total_reward:.2f}")
if(terminated):
    print("Reason: GAME OVER (CPU Melted or Locked Up)")
if(truncated):
    print("Reason: SUCCESS (Survived 200 steps)")