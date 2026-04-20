import streamlit as st

# 1. 标题和文字
st.title("这是大标题")
st.header("这是二级标题")
st.write("st.write 是万能的，哪怕你扔给它一个字典、列表、Dataframe，它都能渲染出来！")

# 2. 布局：列 (Columns)
col1, col2 = st.columns(2) # 把屏幕分成两列
with col1:
    st.image("https://streamlit.io/images/brand/streamlit-mark-color.png", width=100)
with col2:
    st.metric(label="当前温度", value="24°C", delta="1.2°C")

# 3. 交互组件
name = st.text_input("请输入你的名字")
if name:
    st.write(f"你好，{name}！")

# 4. 按钮与状态 (重点！)
if "count" not in st.session_state:
    st.session_state.count = 0

if st.button("点我 +1"):
    st.session_state.count += 1
    # 这一行运行完，脚本会重跑，页面会刷新，数字就变了

st.write(f"当前计数: {st.session_state.count}")

# 5. 侧边栏
with st.sidebar:
    st.radio("你是谁？", ["学生", "老师", "开发者"])