import streamlit as st
import time
import random

# --- 页面配置 ---
st.set_page_config(
    page_title="长沙聚餐决策系统 v4.0 (Pro)",
    page_icon="🌶️",
    layout="centered"
)

# --- CSS样式美化 ---
st.markdown("""
    <style>
    .stButton>button {
        width: 100%;
        border-radius: 12px;
        height: 3.5em;
        font-weight: bold;
        border: 1px solid #e0e0e0;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        border-color: #ff4b4b;
        color: #ff4b4b;
        transform: scale(1.02);
    }
    .result-card {
        padding: 25px;
        border-radius: 15px;
        background: linear-gradient(145deg, #ffffff, #f0f2f6);
        box-shadow: 5px 5px 15px #d1d9e6, -5px -5px 15px #ffffff;
        border-left: 6px solid #ff4b4b;
        margin-top: 20px;
    }
    .tag {
        display: inline-block;
        background-color: #ffeaea;
        color: #ff4b4b;
        padding: 2px 10px;
        border-radius: 15px;
        font-size: 0.8em;
        margin-right: 5px;
    }
    </style>
""", unsafe_allow_html=True)

# --- 核心数据库 (长沙美食地图) ---
# 这里是你可以随意扩充的地方
RESTAURANT_DB = {
    # === 火锅类 ===
    "hotpot_social_spicy": [  # 社交+重辣+颜值
        {"name": "楠火锅", "desc": "甜品届的扛把子，巨型雪山冰解辣神器，拍照极其出片。", "tags": ["排队王", "甜品绝"]},
        {"name": "朱光玉火锅馆", "desc": "复古港风环境，暴打柠檬茶和红丝绒冰必点，氛围感拉满。",
         "tags": ["网红店", "环境好"]},
        {"name": "后捷火锅", "desc": "就在五一广场附近，地道的老火锅味道，牛肉非常新鲜。", "tags": ["位置好", "口味正"]}
    ],
    "hotpot_frog": [  # 特色/牛蛙
        {"name": "蛙来哒 (炭烧紫苏味)", "desc": "长沙牛蛙名片，紫苏味是YYDS，越煮越入味，女生最爱。",
         "tags": ["经典", "紫苏味"]},
        {"name": "大斌家串串火锅", "desc": "如果不吃蛙，这个是长沙本土串串一哥，泡泡干是必点特色。",
         "tags": ["串串", "本土"]},
        {"name": "笼八·砂锅牛蛙", "desc": "如果不去蛙来哒排队，这里的砂锅牛蛙也很绝，更有烟火气。",
         "tags": ["砂锅", "热气腾腾"]}
    ],
    "hotpot_mild": [  # 清淡/养生
        {"name": "八合里牛肉火锅", "desc": "现切牛肉，清汤锅底，完全不辣，健康养生首选。", "tags": ["健康", "不辣"]},
        {"name": "捞缘猪肚鸡", "desc": "先喝汤再吃肉，胡椒味暖胃，吃完身上没味道。", "tags": ["养生", "喝汤"]},
        {"name": "润园四季椰子鸡", "desc": "清甜的椰子水煮鸡，配上特制酱油，非常清爽。", "tags": ["鲜甜", "低卡"]}
    ],

    # === 湘菜/炒菜类 ===
    "cook_queue_king": [  # 愿意排队+重口味
        {"name": "笨萝卜浏阳菜馆", "desc": "长沙排队王，性价比天花板。酸萝卜肚丝、粉皮羊肉必点。",
         "tags": ["顶流", "便宜大碗"]},
        {"name": "壹盏灯", "desc": "老牌重口味湘菜，鸭掌筋辣到怀疑人生，非常下饭。", "tags": ["超辣", "老字号"]},
        {"name": "聚味瞿记", "desc": "虽然是做虾的，但湘菜炒得也很好，口味很重，适合夜宵。", "tags": ["夜宵", "口味重"]}
    ],
    "cook_local": [  # 不想排太久+地道
        {"name": "鲁哥饭店", "desc": "藏在巷子里的老店，咸蛋黄茄子一绝，非常有锅气。", "tags": ["苍蝇馆子", "地道"]},
        {"name": "天下客", "desc": "几十年的老店，就在中山亭，鱿鱼肉丝是招牌。", "tags": ["老长沙", "家常"]},
        {"name": "娟娟餐馆", "desc": "老板娘很热情，铁板鹅肉和美味鲈鱼非常好吃。", "tags": ["口碑好", "必吃榜"]}
    ],
    "cook_fancy": [  # 环境好/宴请
        {"name": "湘江里子", "desc": "就在江边，装修很有格调，菜品精致，适合聊天拍照。", "tags": ["江景", "精致"]},
        {"name": "吃饭皇帝大", "desc": "土家特色浓郁，仪式感强（有时候有表演），菜品有特色。", "tags": ["特色", "氛围"]},
        {"name": "冰火楼", "desc": "服务和环境都很稳的湘菜，带导师或者正式场合绝对不出错。", "tags": ["高端", "稳健"]}
    ],

    # === 特殊保底 ===
    "haidilao": [
        {"name": "海底捞 (Haidilao)", "desc": "全能保底选手。当大家不知道吃什么，或者累了想享受服务时。",
         "tags": ["服务", "美甲"]}
    ]
}


# --- 主程序逻辑 ---
def main():
    st.title("🥘 长沙聚餐决策树 Pro")
    st.caption("v4.0 | Database Updated: 2026-01-30")

    # 初始化状态
    if 'step' not in st.session_state:
        st.session_state.step = 1
    if 'choices' not in st.session_state:
        st.session_state.choices = {}

    # --- Step 1: 能量值 ---
    if st.session_state.step == 1:
        st.subheader("Step 1/3: 现在的状态是？")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✨ 全妆/精力充沛", help="适合拍照，环境要好"):
                st.session_state.choices['energy'] = 'high'
                st.session_state.step = 2
                st.rerun()
        with col2:
            if st.button("🔋 随便吃吃/只想干饭", help="环境无所谓，好吃就行"):
                st.session_state.choices['energy'] = 'low'
                st.session_state.step = 2
                st.rerun()
        if st.button("🛌 累了/求服务 (躺平模式)"):
            st.session_state.choices['energy'] = 'tired'
            go_to_result('haidilao')

    # --- Step 2: 主食赛道 ---
    elif st.session_state.step == 2:
        st.subheader("Step 2/3: 今晚想吃哪个流派？")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🍲 火锅 (自己涮)"):
                st.session_state.choices['type'] = 'hotpot'
                st.session_state.step = 3
                st.rerun()
        with col2:
            if st.button("🍚 湘菜 (大厨炒)"):
                st.session_state.choices['type'] = 'cook'
                st.session_state.step = 3
                st.rerun()

    # --- Step 3: 细分偏好 ---
    elif st.session_state.step == 3:
        st.subheader("Step 3/3: 最后的关键参数")

        if st.session_state.choices['type'] == 'hotpot':
            if st.button("🌶️ 牛油重辣 + 甜品 (颜值局)"):
                go_to_result('hotpot_social_spicy')
            if st.button("🐸 牛蛙/特色/串串 (口味局)"):
                go_to_result('hotpot_frog')
            if st.button("🥬 清淡/不辣 (养生局)"):
                go_to_result('hotpot_mild')

        else:  # 湘菜
            if st.button("⏳ 只要是顶流，愿排1小时"):
                go_to_result('cook_queue_king')
            if st.button("🚀 拒绝排长队，找地道老店"):
                go_to_result('cook_local')
            if st.button("📸 环境要好/适合聊天/宴请"):
                go_to_result('cook_fancy')

    # --- 结果页 ---
    elif st.session_state.step == 4:
        show_final_result()


def go_to_result(category_key):
    st.session_state.choices['final_category'] = category_key
    st.session_state.step = 4
    st.rerun()


def show_final_result():
    category = st.session_state.choices['final_category']
    candidates = RESTAURANT_DB.get(category, RESTAURANT_DB['haidilao'])

    # 模拟计算
    with st.spinner('正在检索本地美食图谱...'):
        time.sleep(0.8)
    with st.spinner('正在计算加权评分...'):
        time.sleep(0.5)

    st.balloons()

    # 随机选择一个作为主推荐
    main_recommendation = random.choice(candidates)

    # 显示结果
    st.markdown(f"### 🎉 算法推荐最优解")

    # 渲染主卡片
    tags_html = "".join([f"<span class='tag'>#{t}</span>" for t in main_recommendation['tags']])
    st.markdown(f"""
        <div class="result-card">
            <h2 style="color:#333; margin-bottom:10px;">{main_recommendation['name']}</h2>
            <div style="margin-bottom:15px;">{tags_html}</div>
            <p style="font-size:16px; color:#555; line-height:1.6;">
                {main_recommendation['desc']}
            </p>
        </div>
    """, unsafe_allow_html=True)

    # 显示备选方案 (如果该分类下还有其他店)
    others = [c for c in candidates if c['name'] != main_recommendation['name']]
    if others:
        st.write("")
        st.write("---")
        st.caption("🔄 同类备选方案 (点击下方按钮切换)")

        # 简单的列表展示
        for other in others:
            st.info(f"**{other['name']}**: {other['desc']}")

    st.write("")
    if st.button("🔄 都不满意？重置所有条件"):
        st.session_state.step = 1
        st.session_state.choices = {}
        st.rerun()


if __name__ == "__main__":
    main()