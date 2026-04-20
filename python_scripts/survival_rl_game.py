import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
import time
import os
import random
from collections import deque

# 规则配置
MAP_SIZE = 10
APPLE_COUNT = 5
MAX_HP = 100
AGENTS_COUNT = 3

# 深度学习参数配置
EPSILON_START = 1.0   # 一开始 100% 瞎走
EPSILON_END = 0.1     # 最后保留 10% 的瞎走概率
DECAY_RATE = 0.997    # 每次行动后，瞎走概率衰减一点点
LEARNING_RATE = 0.001    # 学习率
BATCH_SIZE = 32      # 每次复习 32 个片段
MEMORY_SIZE = 2000   # 脑容量：记住最近 2000 步

# 符号
EMPTY = 0
APPLE = 1
AGENT_START_ID = 2

class World:    # 世界类
    def __init__(self):
        self.grid = np.zeros((MAP_SIZE, MAP_SIZE))
        self.agents = []
        self.apples = []
    
    def reset(self):    # 重置世界
        self.grid.fill(0)
        self.apples = []
        for _ in range(APPLE_COUNT):
            self.spawn_apple()
        return self.get_state()
    
    def spawn_apple(self):  # 生成苹果
        while 1:
            x, y = np.random.randint(0, MAP_SIZE, 2)
            if self.grid[x, y] == 0:
                self.grid[x, y] = APPLE;
                self.apples.append((x, y))
                break
    
    def render(self, epoch):   # 绘制世界
        os.system('cls' if os.name == 'nt' else 'clear')
        display_grid = np.copy(self.grid)
        print(f"当前纪元：{epoch}\n剩余智能体: {len(self.agents)}\n\n")
        for i in range(MAP_SIZE):
            row_str = "|"
            for j in range(MAP_SIZE):
                agent_here = None
                for agent in self.agents:
                    if agent.x == i and agent.y == j:
                        agent_here = agent
                        break
                if agent_here:
                    row_str += f"{chr(ord('A') + agent_here.id - AGENT_START_ID)} "
                elif display_grid[i, j] == APPLE:
                    row_str += "🍎"
                else:
                    row_str += "  "
            row_str += "|"
            print(row_str)
        print()
        for agent in self.agents:
            print(f"Agent {chr(ord('A') + agent.id - AGENT_START_ID)}: HP={agent.hp} | Pos=({agent.x},{agent.y})")
        
    def get_state(self):    # 世界状态快照
        return self.grid.copy()
    
class Brain(nn.Module): # 智能体大脑类
    def __init__(self):
        super().__init__()
        self.fc1 = nn.Linear(25, 64)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(64, 5)

    def forward(self, x):
        x = x.view(-1, 25)  # 展平信息
        x = self.fc1(x)
        x = self.relu(x)
        x = self.fc2(x)
        return x

class Creature():   # 智能体类
    def __init__(self, id, world, start_x, start_y, existing_brain = None):
        self.id = id
        self.world = world
        self.hp = MAX_HP
        if existing_brain:
            self.brain = existing_brain
        else:
            self.brain = Brain()
        self.x, self.y = start_x, start_y

        # 优化器
        self.optimizer = optim.Adam(self.brain.parameters(), lr = LEARNING_RATE)
        # 损失函数（均方误差）
        self.criterion = nn.MSELoss()
        # 探索率
        self.epsilon = EPSILON_START
        # 海马体
        self.memory = deque(maxlen=MEMORY_SIZE)

    def sense(self):    # 感知周围5*5环境
        perception = np.zeros((5, 5), dtype=int)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                xx = self.x + dx
                yy = self.y + dy
                if 0 <= xx < MAP_SIZE and 0 <= yy < MAP_SIZE:
                    other_agent = None
                    for agent in self.world.agents:
                        if agent.x == xx and agent.y == yy and agent.id != self.id:
                            other_agent = agent
                            break
                    if other_agent:
                        perception[dx+2, dy+2] = 0.5
                    elif self.world.grid[xx, yy] == APPLE:
                        perception[dx+2, dy+2] = 1
                    else:
                        perception[dx+2, dy+2] = 0
                else:   # 坐标超出范围
                    perception[dx+2, dy+2] = -1
        # 转为张量
        perception_flat = torch.tensor(perception.flatten(), dtype=torch.float32)
        return perception_flat
    
    def remember(self, state, action, reward, next_state):  # 记忆
        self.memory.append((state, action, reward, next_state))

    def replay(self):
        # 记忆过少先不学习
        if len(self.memory) < BATCH_SIZE:
            return

        # 随机抽取经历
        minibatch = random.sample(self.memory, BATCH_SIZE)
        
        # 打包成Tensor一次性算
        states = torch.stack([i[0] for i in minibatch])
        actions = torch.tensor([i[1] for i in minibatch])
        rewards = torch.tensor([i[2] for i in minibatch], dtype=torch.float32)
        next_states = torch.stack([i[3] for i in minibatch])
        
        # 预测
        current_q_values = self.brain(states)
        q_pred = current_q_values.gather(1, actions.unsqueeze(1)).squeeze(1)
        
        # 目标
        with torch.no_grad():
            next_q_values = self.brain(next_states)
            max_next_q = next_q_values.max(1)[0]
            q_target = rewards + 0.9 * max_next_q
            
        # 反向传播
        loss = self.criterion(q_pred, q_target)
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

    def train_step(self, state, action, reward, next_state):    # 训练一步
        # 预测得分
        q_values = self.brain(state)
        q_pred = q_values[action]
        # 实际得分
        with torch.no_grad():
            next_q_values = self.brain(next_state)
            # Bellman 方程：目标分 = 眼前奖励 + 0.9 * 未来最优决策
            q_target = reward + 0.9 * torch.max(next_q_values)
        # 反向传播
        loss = self.criterion(q_pred, q_target)
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()
    
    def act(self):  # 思考并行动
        # 感知环境
        state = self.sense()
        # 决定要不要思考
        if np.random.rand() < self.epsilon:
            action = np.random.randint(0, 5)
        else:
            with torch.no_grad():
                logits = self.brain(state)
                action = torch.argmax(logits).item()
        # 探索率衰减
        if len(self.memory) > BATCH_SIZE:
            self.epsilon = max(EPSILON_END, self.epsilon * DECAY_RATE)
        # 移动
        self.hp -= 1
        nx, ny = self.x, self.y
        if action == 1: nx -= 1
        elif action == 2: nx += 1
        elif action == 3: ny -= 1
        elif action == 4: ny += 1
        # 奖励或惩罚
        reward = -1 # 呼吸也要惩罚
        if not (0 <= nx < MAP_SIZE and 0 <= ny < MAP_SIZE): # 撞墙惩罚
            reward = -10
            nx, ny = self.x, self.y
        else:
            # 撞人惩罚
            collision = False
            for agent in self.world.agents:
                if agent.x == nx and agent.y == ny and agent.id != self.id:
                    reward = -10
                    collision = True
                    nx, ny = self.x, self.y # 留在原地
                    break
            if not collision:   # 有效移动
                self.x, self.y = nx, ny
        if self.world.grid[self.x, self.y] == APPLE:
            reward = 30 # 吃苹果奖励
            self.hp = min(self.hp + 20, MAX_HP)
            self.world.grid[self.x, self.y] = 0
            if (self.x, self.y) in self.world.apples:
                self.world.apples.remove((self.x, self.y))
            self.world.spawn_apple()
        if self.hp <= 0:
            reward = -100   # 死亡惩罚
        
        next_state = self.sense()   # 感知移动后的状态

        # 记忆并回忆
        self.remember(state, action, reward, next_state)
        self.replay()


def main():
    world = World()
    epoch = 1

    while 1:
        world.reset()
        world.agents = []
        ancestral_brain_state = None
        if os.path.exists("smart_brain.pth"):
            print("发现存档")
            ancestral_brain_state = torch.load("smart_brain.pth", weights_only=True)
        else:
            print("未发现存档")
        for i in range(AGENTS_COUNT):
            # 创建新肉体
            c = Creature(i + AGENT_START_ID, world, 0, i)
            # 读取大脑
            if ancestral_brain_state:
                c.brain.load_state_dict(ancestral_brain_state)
                c.epsilon = 0.5
            world.agents.append(c)
            
        print(f"=== 第 {epoch} 纪元开始 ===")
        if epoch >= 1000:
            time.sleep(1)
        
        turn = 0
        best_agent = None
        while world.agents:
            turn += 1
            for agent in world.agents[:]:
                agent.act()
                best_agent = agent # 始终记录最后一个行动的 Agent
                if agent.hp <= 0:
                    world.agents.remove(agent)
            if epoch >= 1000:
                world.render(epoch)
            if turn > 2000:
                print("强制结束纪元")
                break
            if epoch >= 1000:
                time.sleep(0.2)

        if best_agent:   # 存档大脑
            torch.save(best_agent.brain.state_dict(), "smart_brain.pth")
            print(f"存档成功")
        epoch += 1

if __name__ == "__main__":
    main()