from envs.multicore_processor import MultiCoreProcessorEnv
from stable_baselines3 import PPO
from stable_baselines3.common.evaluation import evaluate_policy
import matplotlib.pyplot as plt
import os

cooling_tests = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
final_scores = []

os.makedirs("results/models/Sweeps", exist_ok=True)
os.makedirs("results/plots", exist_ok=True)

print("Starting Automated Cooling Sweep...")

for cooling in cooling_tests:
    print(f"\n--- Training AI with Cooling Factor: {cooling} ---")
    
    env = MultiCoreProcessorEnv(cooling_factor=cooling)
    
    model = PPO("MlpPolicy", env, verbose=0)
    model.learn(total_timesteps=150000)
    
    mean_reward, std_reward = evaluate_policy(model, env, n_eval_episodes=10)
    print(f"Result for Cooling {cooling}: Score = {mean_reward:.2f}")
    
    final_scores.append(mean_reward)
    
    model.save(f"results/models/Sweeps/ppo_cooling_{cooling}")

fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(cooling_tests, final_scores, marker='o', color='red', linewidth=2)

ax.set_title("AI Stability vs Cooling Efficiency")
ax.set_xlabel("Cooling Factor")
ax.set_ylabel("Average AI Score (Reward)")
ax.grid(True)

ax.axhline(y=-100, color='black', linestyle='--', label='System Failure Threshold')
ax.legend()

plot_path = "results/plots/breaking_point_sweep.png"
plt.savefig(plot_path)
print(f"\nSweep complete! Breaking point graph saved to {plot_path}")
plt.show()