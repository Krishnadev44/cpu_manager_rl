from envs.multicore_processor import MultiCoreProcessorEnv
from stable_baselines3 import PPO
import matplotlib.pyplot as plt
import os

env = MultiCoreProcessorEnv()
model = PPO.load("results/models/PPO_Multicore/ppo_multicore_scheduler.zip")
obs, info = env.reset()

steps = []
temps = [[], [], [], []]
freqs = [[], [], [], []]
loads = []

for i in range(200):
    action, _ = model.predict(obs, deterministic=True)
    obs, reward, terminated, truncated, info = env.step(action)
    
    steps.append(i)
    for c in range(4):
        temps[c].append(obs[c])
        freqs[c].append(obs[c+4])
    loads.append(obs[8])
    
    if(terminated or truncated):
        break

fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(10, 10))
fig.suptitle('Multi-Core AI CPU Scheduler Performance')

colors = ['green', 'lightgreen', 'red', 'darkred']
labels = ['Core 0 (LITTLE)', 'Core 1 (LITTLE)', 'Core 2 (big)', 'Core 3 (big)']

for i in range(4):
    ax1.plot(steps, temps[i], color=colors[i], label=labels[i])
ax1.axhline(y=80, color='black', linestyle='--', label='Thermal Limit (80C)')
ax1.set_ylabel('Temperature (C)')
ax1.legend(loc='upper right', fontsize='small')
ax1.grid(True)

ax2.plot(steps, loads, color='blue', label='System Load')
ax2.set_ylabel('Tasks')
ax2.legend(loc='upper right')
ax2.grid(True)

for i in range(4):
    ax3.step(steps, freqs[i], color=colors[i], label=labels[i])
ax3.set_ylabel('Frequency (GHz)')
ax3.set_xlabel('Time Steps')
ax3.legend(loc='upper right', fontsize='small')
ax3.grid(True)

plt.tight_layout()

os.makedirs("results/plots", exist_ok=True)
plot_path = "results/plots/multicore_performance.png"
plt.savefig(plot_path)
print(f"Graph saved successfully to {plot_path}")

plt.show()