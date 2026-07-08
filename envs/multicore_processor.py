import gymnasium as gym
from gymnasium import spaces
import numpy as np

class MultiCoreProcessorEnv(gym.Env):
    def __init__(self, cooling_factor = 4.0):
        super(MultiCoreProcessorEnv, self).__init__()

        self.cooling_factor = cooling_factor
        
        #action space: 4 cores, 0=decrease, 1=stay, 2=increase
        self.action_space = spaces.MultiDiscrete([3, 3, 3, 3])
        
        #state: [temp0, temp1, temp2, temp3, freq0, freq1, freq2, freq3, load]
        self.observation_space = spaces.Box(
            low=np.array([0, 0, 0, 0, 1.0, 1.0, 1.0, 1.0, 0]), 
            high=np.array([120, 120, 120, 120, 2.0, 2.0, 4.0, 4.0, 500]), 
            dtype=np.float32
        )
        
        self.max_steps = 200
        self.current_step = 0

        self.reset()

    def reset(self, seed=None, options=None):
        #reset the cores to some standard values
        self.temps = np.array([30.0, 30.0, 30.0, 30.0], dtype=np.float32)
        
        #cores 0 and 1 are little, cores 2 and 3 are big
        self.freqs = np.array([1.0, 1.0, 2.0, 2.0], dtype=np.float32)
        self.load = 50.0
        self.current_step = 0
        
        observation = np.concatenate((self.temps, self.freqs, [self.load]))
        return np.array(observation, dtype=np.float32), {}

    def step(self, action):

        self.current_step += 1

        for i in range(4):
            if(action[i] == 0): #decreasing the frequency
                self.freqs[i] = max(1.0, self.freqs[i] - 0.5)
            elif(action[i] == 2): #increasing the frequency
                if(i < 2): #little cores max out at 2.0
                    self.freqs[i] = min(2.0, self.freqs[i] + 0.5)
                else: #big cores max out at 4.0
                    self.freqs[i] = min(4.0, self.freqs[i] + 0.5)

        tasks_processed = int(np.sum(self.freqs * 5)) #how many tasks are completed by all cores
        self.load = max(0, self.load - tasks_processed)

        new_tasks = np.random.randint(0, 40) #add a random number of new tasks to the queue
        self.load = min(500, self.load + new_tasks)

        voltages = 0.5 + (0.2 * self.freqs) #calculate voltage based on frequency
        power = (voltages**2) * self.freqs #power is voltage squared times frequency

        heat = power * 1.5 #how much heat is generated
        cooling = self.cooling_factor #cooling system cools the cpu by a little bit

        new_temps = np.copy(self.temps)
        
        for i in range(4):
            new_temps[i] += heat[i] - cooling
            
            #neighboring cores bleed heat into each other
            if(i > 0):
                new_temps[i] += 0.05 * max(0, self.temps[i-1] - 20.0)
            if(i < 3):
                new_temps[i] += 0.05 * max(0, self.temps[i+1] - 20.0)
                
        self.temps = np.maximum(20.0, new_temps)

        reward = 0.0
        terminated = False
        truncated = False

        reward -= self.load * 0.1

        for temp in self.temps:
            if(temp > 80.0):
                reward -= 5

            if(temp >= 100):
                reward -= 500
                terminated = True

        if(self.load >= 500):
            reward -= 200
            terminated = True

        observation = np.concatenate((self.temps, self.freqs, [self.load]))
        observation = np.array(observation, dtype=np.float32)
        
        if(self.current_step >= self.max_steps):
            truncated = True
        info = {}

        return observation, reward, terminated, truncated, info