import gymnasium as gym
from gymnasium import spaces
import numpy as np

class ProcessorEnv(gym.Env):
    def __init__(self):
        super(ProcessorEnv, self).__init__()
        
        #Action Space: 0=Decrease, 1=Stay, 2=Increase Frequency
        self.action_space = spaces.Discrete(3)
        
        #State: [Temperature, Load, Frequency]
        self.observation_space = spaces.Box(
            low=np.array([0, 0, 1.0]), 
            high=np.array([120, 100, 4.0]), 
            dtype=np.float32
        )
        
        self.max_steps = 200
        self.current_step = 0


        self.reset()

    def reset(self, seed=None, options=None):
        #reset the cpu to some standard values
        self.temp = 30.0
        self.load = 50
        self.freq = 2.0
        self.current_step = 0
        return np.array([self.temp, self.load, self.freq], dtype=np.float32), {}

    def step(self, action):

        self.current_step += 1

        if(action == 0): #decreasing the frequency
        	self.freq = max(1.0, self.freq - 0.5)
        elif(action == 2): #increasing the frequency
        	self.freq = min(4.0, self.freq + 0.5)

        tasks_processed = int(self.freq*5) #how many tasks are completed based on the current frequncy
        self.load = max(0, self.load - tasks_processed)

        new_tasks = np.random.randint(0,15) #add a random number of new tasks to the queue
        self.load = min(100, self.load + new_tasks)


        heat = self.freq**2 #how much heat is generated
        cooling = 6.0 #cooling system cools the cpu by a little bit

        self.temp = max(20.0, self.temp + heat - cooling)

        reward = 0.0
        terminated = False
        truncated = False

        reward -= self.load*0.1

        if(self.temp > 80.0):
        	reward -= 10

        if(self.temp >= 100):
        	reward -= 50
        	terminated = True

        if(self.load == 100):
            reward -= 20
            truncated = True

        observation = np.array([self.temp, self.load, self.freq], dtype = np.float32)
        if(self.current_step >= self.max_steps):
            truncated = True
        info = {}



        return observation, reward, terminated, truncated, info