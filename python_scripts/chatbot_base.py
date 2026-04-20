import json
import datetime
import os
from openai import OpenAI

class BaseBot:
    def __init__(self, name, prompt):
        self.name = name
        self.prompt = prompt
        self.history = []
        self.load_memory()
    
    def _get_time(self):
        return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def chat(self, user_input):
        client = OpenAI(
            api_key = os.environ.get("DEEPSEEK_API_KEY"),
            base_url = "https://api.deepseek.com"
        )

        # --- 1. 构建完整的上下文列表 ---
        # 先放系统人设
        messages_to_send = [{"role": "system", "content": self.prompt}]
        
        # 再把历史记录塞进去
        for log in self.history:
            # 我们的历史记录里有 time 字段，API 不需要 time，只取 role 和 content
            messages_to_send.append({
                "role": log["role"],       # 这里必须是 "user" 或 "assistant"
                "content": log["content"]
            })
            
        # 最后加上当前这一句用户说的话
        messages_to_send.append({"role": "user", "content": user_input})

        # --- 2. 发送请求 ---
        response = client.chat.completions.create(
            model = "deepseek-chat", 
            messages = messages_to_send, # 发送完整列表
            stream = False
        ).choices[0].message.content

        # ... (后面保存历史的代码保持不变，记得把 "bot" 改成 "assistant") ...
        user_message = {
            "role" : "user",
            "content" : user_input,
            "time" : self._get_time()
        }
        self.history.append(user_message)
        bot_message = {
            "role" : "assistant",
            "content" : response,
            "time" : self._get_time()
        }
        self.history.append(bot_message)
        self.save_memory()
        return response
    
    def save_memory(self):
        filename = f"{self.name}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=4)
    
    def load_memory(self):
        filename = f"{self.name}.json"
        if os.path.exists(filename):
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
                print(f"【系统】成功加载{len(self.history)}条聊天记录。")
            except Exception as e:
                print(f"【系统】聊天记录文件损坏，已重置记忆！")
                self.history = []
        else:
            print("【系统】暂无聊天记录。")

    def show_memory(self):
        print(f"---{self.name}的回忆录---")
        for message in self.history:
            role = message["role"]
            content = message["content"]
            time = message["time"]
            print(f"[{time}]{role}:\n{content}")

    def clear_memory(self, clear_json = False):
        self.history = []
        print("【系统】成功清除暂存记忆！")
        if clear_json:
            filename = f"{self.name}.json"
            try:
                with open(filename, "w", encoding="utf-8") as f:
                    print("【系统】成功清除记忆文件！")
            except Exception as e:
                print("【系统】暂无记忆文件，无法清除！")


if __name__ == "__main__":
    bot = BaseBot("JSONbot", "你是一个测试机器人，名字叫JSONbot，用来测试我的代码！")
    bot.clear_memory(clear_json=True)
    print(bot.chat("你好！你是谁？我是Alkaid，希望你记住！"))
    print(bot.chat("你是哪个大模型？"))
    print(bot.chat("你还记得我是谁吗？"))
    bot.show_memory()