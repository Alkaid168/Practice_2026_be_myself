import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import random

st.set_page_config(page_title="迷宫游戏", layout="wide")

# ─── 迷宫生成 ───────────────────────────────────────────────
class MazeGenerator:
    def __init__(self, size):
        self.size = size
        self.maze = [[1] * size for _ in range(size)]

    def generate(self):
        self._carve(1, 1)
        return self.maze

    def _carve(self, x, y):
        self.maze[y][x] = 0
        dirs = [(0, -2), (2, 0), (0, 2), (-2, 0)]
        random.shuffle(dirs)
        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            if 0 < nx < self.size - 1 and 0 < ny < self.size - 1 and self.maze[ny][nx] == 1:
                self.maze[y + dy // 2][x + dx // 2] = 0
                self._carve(nx, ny)

# ─── Q-learning ─────────────────────────────────────────────
class QLearner:
    def __init__(self, maze):
        self.maze = np.array(maze)
        h, w = self.maze.shape
        self.start = (1, 1)
        self.goal = (h - 2, w - 2)
        self.q = {}
        self.rewards = []

    def _actions(self, pos):
        y, x = pos
        result = []
        for i, (dy, dx) in enumerate([(0,1),(1,0),(0,-1),(-1,0)]):
            ny, nx = y + dy, x + dx
            if 0 <= ny < self.maze.shape[0] and 0 <= nx < self.maze.shape[1] and self.maze[ny, nx] == 0:
                result.append((i, (ny, nx)))
        return result

    def _q(self, s, a):
        return self.q.get((s, a), 0.0)

    def train(self, episodes=200):
        for _ in range(episodes):
            pos = self.start
            total = 0
            for _ in range(300):
                if pos == self.goal:
                    break
                acts = self._actions(pos)
                if not acts:
                    break
                if random.random() < 0.15:
                    ai, npos = random.choice(acts)
                else:
                    ai, npos = max(acts, key=lambda a: self._q(pos, a[0]))
                r = 10 if npos == self.goal else -0.1
                total += r
                best_next = max([self._q(npos, a[0]) for a in self._actions(npos)], default=0)
                self.q[(pos, ai)] = self._q(pos, ai) + 0.1 * (r + 0.95 * best_next - self._q(pos, ai))
                pos = npos
            self.rewards.append(total)

    def solve(self):
        path, pos = [self.start], self.start
        for _ in range(500):
            if pos == self.goal:
                break
            acts = self._actions(pos)
            if not acts:
                return None
            _, pos = max(acts, key=lambda a: self._q(pos, a[0]))
            path.append(pos)
        return path if pos == self.goal else None

# ─── 绘图 ────────────────────────────────────────────────────
def draw_maze(maze, path=None, title=""):
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.imshow(np.array(maze), cmap="binary")
    h, w = np.array(maze).shape
    if path:
        py, px = zip(*path)
        ax.plot(px, py, "r-", linewidth=2)
    ax.plot(1, 1, "go", markersize=10)
    ax.plot(w - 2, h - 2, "r*", markersize=14)
    ax.set_title(title, fontsize=13)
    ax.axis("off")
    plt.tight_layout()
    return fig

def draw_curve(rewards):
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(rewards, color="steelblue", linewidth=1.5)
    ax.set_xlabel("训练轮数")
    ax.set_ylabel("累积奖励")
    ax.set_title("AI 学习曲线")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return fig

# ─── 初始化 session state ────────────────────────────────────
def init():
    if "maze" not in st.session_state:
        st.session_state.maze = None
        st.session_state.agent = None
        st.session_state.ai_path = None
        st.session_state.size = 21
        st.session_state.episodes = 200

def run_new_game(size, episodes):
    gen = MazeGenerator(size)
    maze = gen.generate()
    agent = QLearner(maze)
    agent.train(episodes)
    st.session_state.maze = maze
    st.session_state.agent = agent
    st.session_state.ai_path = agent.solve()
    st.session_state.size = size
    st.session_state.episodes = episodes

# ─── 主界面 ──────────────────────────────────────────────────
init()

st.title("🎮 迷宫 AI 求解器")

with st.sidebar:
    st.header("⚙️ 设置")
    size = st.slider("迷宫大小", 11, 31, st.session_state.size, step=2)
    episodes = st.slider("AI 训练轮数", 50, 500, st.session_state.episodes, step=50)
    
    if st.button("🎲 生成新迷宫并训练", use_container_width=True):
        with st.spinner("生成迷宫 + 训练 AI 中..."):
            run_new_game(size, episodes)

# 首次自动生成
if st.session_state.maze is None:
    with st.spinner("初始化中..."):
        run_new_game(size, episodes)

maze = st.session_state.maze
agent = st.session_state.agent
ai_path = st.session_state.ai_path

# 显示结果
col1, col2 = st.columns(2)

with col1:
    steps = len(ai_path) - 1 if ai_path else "失败"
    title = f"AI 路径（{steps} 步）" if ai_path else "AI 未能求解"
    st.pyplot(draw_maze(maze, ai_path, title))
    if ai_path:
        st.success(f"✅ 成功！{steps} 步到达终点")
    else:
        st.error("❌ AI 未能找到路径，试试增加训练轮数")

with col2:
    st.pyplot(draw_curve(agent.rewards))
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("迷宫大小", f"{size}×{size}")
    col_b.metric("训练轮数", episodes)
    col_c.metric("路径步数", steps)
