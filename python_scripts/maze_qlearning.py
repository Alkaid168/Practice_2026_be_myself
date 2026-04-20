import numpy as np
import time
import os

# --- 1. 定义 2D 迷宫环境 ---
# 坐标系：(row, col)
# 🤖: (0,0) 开始
# 🔥: (1,1) 和 (2,2) 是陷阱
# 🍎: (3,3) 是宝藏
ROWS = 4
COLS = 4
ACTIONS = ['up', 'down', 'left', 'right']

# 超参数
EPSILON = 0.9    # 90% 脑子，10% 瞎搞
ALPHA = 0.1      # 学习率
GAMMA = 0.9      # 远见度
EPISODES = 30    # 训练 30 局

# 创建 Q-Table：16个格子(状态)，每个格子4个动作
q_table = np.zeros((ROWS * COLS, len(ACTIONS)))

def state_to_idx(r, c):
    """把二维坐标变成一维的序号 (0~15)"""
    return r * COLS + c

def choose_action(state_idx):
    """大脑抉择"""
    if np.random.uniform() > EPSILON or np.all(q_table[state_idx, :] == 0):
        return np.random.choice(ACTIONS)
    else:
        return ACTIONS[np.argmax(q_table[state_idx, :])]

def step(r, c, action):
    """物理引擎：执行动作，返回新位置和奖励"""
    if action == 'up':
        r = max(0, r - 1)
    elif action == 'down':
        r = min(ROWS - 1, r + 1)
    elif action == 'left':
        c = max(0, c - 1)
    elif action == 'right':
        c = min(COLS - 1, c + 1)
    
    # 判定奖励
    if r == 3 and c == 3: # 吃到宝藏
        return r, c, 10, True
    elif (r == 1 and c == 1) or (r == 2 and c == 2): # 掉进火坑
        return r, c, -10, True
    else:
        return r, c, -0.1, False # 走平地扣一点点体力，鼓励走捷径

def render(r, c, episode, step_num):
    """渲染游戏画面"""
    # Windows 用 'cls'，Mac/Linux 用 'clear'
    os.system('cls' if os.name == 'nt' else 'clear') 
    print(f"=== Episode: {episode + 1}/{EPISODES} | Steps: {step_num} ===")
    
    for i in range(ROWS):
        row_str = ""
        for j in range(COLS):
            if i == r and j == c:
                row_str += "🤖"
            elif i == 3 and j == 3:
                row_str += "🍎"
            elif (i == 1 and j == 1) or (i == 2 and j == 2):
                row_str += "🔥"
            else:
                row_str += "⬜"
        print(row_str)
    
    # 前几局瞎走太慢，我们让它动快点；后几局学会了，我们放慢看它秀
    if episode < 20:
        time.sleep(0.01) 
    else:
        time.sleep(0.3)

# --- 2. 训练主循环 ---
def train():
    for episode in range(EPISODES):
        r, c = 0, 0 # 回到起点
        is_done = False
        step_num = 0
        
        while not is_done:
            # 渲染画面 (取消注释可以看完整动画，但前几局会闪得很厉害)
            render(r, c, episode, step_num)
            
            state_idx = state_to_idx(r, c)
            action = choose_action(state_idx)
            
            # 往前走
            next_r, next_c, reward, is_done = step(r, c, action)
            next_state_idx = state_to_idx(next_r, next_c)
            
            # 贝尔曼方程：更新大脑！
            q_predict = q_table[state_idx, ACTIONS.index(action)]
            if not is_done:
                q_target = reward + GAMMA * np.max(q_table[next_state_idx, :])
            else:
                q_target = reward
                
            q_table[state_idx, ACTIONS.index(action)] += ALPHA * (q_target - q_predict)
            
            # 更新状态
            r, c = next_r, next_c
            step_num += 1
            
            # 如果这局卡死超过100步，强行重开
            if step_num > 100:
                break
                
        # 死了或者赢了，在原地停顿一下让我们看看
        render(r, c, episode, step_num)
        time.sleep(0.5)

if __name__ == "__main__":
    train()
    print("\n🎉 训练完成！AI 已经记住了迷宫的最优解。")