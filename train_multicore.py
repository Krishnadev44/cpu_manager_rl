from envs.multicore_processor import MultiCoreProcessorEnv
from stable_baselines3 import PPO
from stable_baselines3.common.evaluation import evaluate_policy
import os

models_dir = "results/models/PPO_Multicore"
os.makedirs(models_dir, exist_ok=True)

env = MultiCoreProcessorEnv()

print("Initializing Multi-Core AI Agent...")
model = PPO("MlpPolicy", env, verbose=1)

print("Starting Training (50,000 steps)... This might take a minute or two.")
model.learn(total_timesteps=300000)

model_path = f"{models_dir}/ppo_multicore_scheduler"
model.save(model_path)
print(f"\nModel saved to {model_path}.zip")

print("\nEvaluating trained model...")
mean_reward, std_reward = evaluate_policy(model, env, n_eval_episodes=10)
print(f"Average Reward over 10 episodes: {mean_reward:.2f} +/- {std_reward:.2f}")