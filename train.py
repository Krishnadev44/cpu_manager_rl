from envs.processor import ProcessorEnv
from stable_baselines3 import PPO
from stable_baselines3.common.evaluation import evaluate_policy
import os

models_dir = "results/models/PPO"
os.makedirs(models_dir, exist_ok=True)

env = ProcessorEnv()

print("Initialising agent")
model = PPO("MlpPolicy", env, verbose=1)

steps = 20000

print(f"Starting Training {steps} steps")
model.learn(total_timesteps=steps)

model_path = f"{models_dir}/ppo_cpu_scheduler"
model.save(model_path)
print(f"\nModel saved to {model_path}.zip")

print("\nEvaluating trained model")
mean_reward, std_reward = evaluate_policy(model, env, n_eval_episodes=10)
print(f"Average Reward over 10 episodes: {mean_reward:.2f} +/- {std_reward:.2f}")