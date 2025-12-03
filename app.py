import streamlit as st
import random
import time
import pandas as pd
import altair as alt
import graphviz

# Cấu hình trang
st.set_page_config(page_title="Blockchain Consensus Simulation", layout="wide")
st.title("🛡️ Blockchain Consensus Simulation")
st.markdown("Mô phỏng các cơ chế đồng thuận theo yêu cầu bài tập.")

# Tạo các tab cho 3 nhiệm vụ
tab1, tab2, tab3 = st.tabs(["1. PoW Simulator", "2. PoS Simulator", "3. Fork Resolution"])

# ==============================================================================
# TASK 1: PoW Simulator
# ==============================================================================
with tab1:
    st.header("1. Proof of Work (PoW) & Difficulty Adjustment")
    st.markdown("""
    **Mục tiêu:** Mô phỏng các thợ đào (Miners) tìm số ngẫu nhiên. Nếu tìm thấy quá nhanh, tăng độ khó (tăng phạm vi tìm kiếm).
    """)

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("Cấu hình")
        num_miners = st.slider("Số lượng Miner", 1, 10, 3)
        initial_difficulty = st.number_input("Độ khó ban đầu (Phạm vi tìm kiếm 1-N)", value=1000, step=100)
        target_time = st.number_input("Thời gian mục tiêu mỗi Block (giây)", value=2.0)
        
        # Session state để lưu lịch sử block
        if 'pow_blocks' not in st.session_state:
            st.session_state.pow_blocks = []
        if 'current_difficulty' not in st.session_state:
            st.session_state.current_difficulty = initial_difficulty

        if st.button("Đào Block mới (Simulate)"):
            # 1. Tạo Miner objects (Logic ảo)
            miners = [f"Miner_{i+1}" for i in range(num_miners)]
            
            # 2. Mô phỏng cuộc đua (Race)
            search_range = st.session_state.current_difficulty
            winning_miner = None
            attempts = 0
            start_time = time.time()
            
            # Giả lập việc tìm kiếm số ngẫu nhiên
            # Để UI không bị treo, ta dùng toán học để giả lập thời gian trôi qua
            # Thay vì while True, ta random thời gian dựa trên difficulty
            
            # Giả sử mỗi miner có hashrate bằng nhau, tốc độ tìm ra phụ thuộc search_range
            # Thời gian thực tế (giả lập)
            simulated_duration = random.uniform(0.1, search_range / 500) # Công thức giả định
            
            winning_miner = random.choice(miners)
            
            # 3. Difficulty Adjustment logic
            # Nếu tìm quá nhanh (< target_time), tăng range. Nếu chậm, giảm range.
            old_diff = st.session_state.current_difficulty
            status = "Ổn định"
            
            if simulated_duration < target_time:
                # Tìm quá nhanh -> Tăng khó (Tăng range lên 20%)
                st.session_state.current_difficulty = int(old_diff * 1.2)
                status = "Quá nhanh (Tăng độ khó)"
            elif simulated_duration > target_time * 1.5:
                # Tìm quá chậm -> Giảm khó
                st.session_state.current_difficulty = int(max(100, old_diff * 0.8))
                status = "Quá chậm (Giảm độ khó)"

            # Lưu kết quả
            new_block = {
                "Block Height": len(st.session_state.pow_blocks) + 1,
                "Winner": winning_miner,
                "Time Taken (s)": round(simulated_duration, 2),
                "Old Difficulty": old_diff,
                "New Difficulty": st.session_state.current_difficulty,
                "Status": status
            }
            st.session_state.pow_blocks.append(new_block)

        if st.button("Reset PoW"):
            st.session_state.pow_blocks = []
            st.session_state.current_difficulty = initial_difficulty

    with col2:
        st.subheader("Kết quả Blockchain")
        if st.session_state.pow_blocks:
            df_pow = pd.DataFrame(st.session_state.pow_blocks)
            st.dataframe(df_pow, use_container_width=True)
            
            # Biểu đồ thay đổi độ khó
            st.markdown("### Biểu đồ thay đổi độ khó (Search Range)")
            chart = alt.Chart(df_pow).mark_line(point=True).encode(
                x='Block Height',
                y='New Difficulty',
                tooltip=['Block Height', 'New Difficulty', 'Time Taken (s)']
            ).interactive()
            st.altair_chart(chart, use_container_width=True)
        else:
            st.info("Chưa có block nào được đào. Hãy nhấn nút 'Đào Block mới'.")

# ==============================================================================
# TASK 2: PoS Simulator
# ==============================================================================
with tab2:
    st.header("2. Proof of Stake (PoS) & Weighted Selection")
    st.markdown("""
    **Mục tiêu:** Tạo các Validators với lượng Coin khác nhau. Kiểm chứng việc Validator có nhiều Coin hơn sẽ thắng nhiều hơn (Weighted Random Selection).
    """)

    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Thiết lập Validator")
        # Mặc định theo đề bài: 10, 50, 40
        v1_stake = st.number_input("Stake Validator A", value=10)
        v2_stake = st.number_input("Stake Validator B (Target ~50%)", value=50)
        v3_stake = st.number_input("Stake Validator C", value=40)
        
        total_stake = v1_stake + v2_stake + v3_stake
        st.metric("Tổng lượng Stake", total_stake)
        
        validators = ["Validator A", "Validator B", "Validator C"]
        stakes = [v1_stake, v2_stake, v3_stake]
        
        num_simulations = st.slider("Số lần mô phỏng (Block)", 100, 5000, 1000)
        
        if st.button("Chạy Mô Phỏng PoS"):
            # Implement Weighted Random Selection
            # random.choices trả về list dựa trên trọng số (weights)
            results = random.choices(validators, weights=stakes, k=num_simulations)
            
            # Tính toán thống kê
            counts = {v: results.count(v) for v in validators}
            
            data = []
            for i, v in enumerate(validators):
                expected_pct = (stakes[i] / total_stake) * 100
                actual_pct = (counts[v] / num_simulations) * 100
                data.append({
                    "Validator": v,
                    "Stake Amount": stakes[i],
                    "Expected Win %": round(expected_pct, 2),
                    "Actual Win %": round(actual_pct, 2),
                    "Wins": counts[v]
                })
            
            st.session_state.pos_data = pd.DataFrame(data)

    with col2:
        st.subheader("Kết quả Phân tích")
        if 'pos_data' in st.session_state:
            df_pos = st.session_state.pos_data
            st.dataframe(df_pos, use_container_width=True)
            
            # Visualize so sánh
            st.markdown("### So sánh Tỷ lệ Thắng Dự kiến vs Thực tế")
            
            # Melt data để vẽ grouped bar chart
            df_melted = df_pos.melt(id_vars=['Validator'], value_vars=['Expected Win %', 'Actual Win %'], var_name='Type', value_name='Percentage')
            
            chart_pos = alt.Chart(df_melted).mark_bar().encode(
                x=alt.X('Validator', axis=None),
                y='Percentage',
                color='Type',
                column='Validator',
                tooltip=['Validator', 'Type', 'Percentage']
            )
            st.altair_chart(chart_pos)
            
            # Kiểm tra nhanh Validator B
            val_b_actual = df_pos[df_pos['Validator'] == "Validator B"]['Actual Win %'].values[0]
            st.success(f"Validator B (50 coins) thắng {val_b_actual}% số lần. (Kỳ vọng: {df_pos[df_pos['Validator'] == 'Validator B']['Expected Win %'].values[0]}%)")

# ==============================================================================
# TASK 3: Fork Resolution
# ==============================================================================
with tab3:
    st.header("3. Fork Resolution & Longest Chain Rule")
    st.markdown("""
    **Mục tiêu:** Mô phỏng hiện tượng phân nhánh (Fork) do độ trễ mạng và quy tắc chuỗi dài nhất (Longest Chain Rule).
    """)

    # State machine đơn giản cho Fork Simulation
    if 'fork_step' not in st.session_state:
        st.session_state.fork_step = 0

    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("### Các bước mô phỏng")
        
        if st.button("Bước 1: Trạng thái bình thường"):
            st.session_state.fork_step = 1
        
        st.write("⬇️")
        
        if st.button("Bước 2: Phân nhánh (Network Latency)"):
            st.session_state.fork_step = 2
            st.caption("Hai miner tìm thấy block cùng lúc!")
            
        st.write("⬇️")
        
        if st.button("Bước 3: Giải quyết (Longest Chain)"):
            st.session_state.fork_step = 3
            st.caption("Một block mới được tìm thấy trên nhánh trên.")

    with col2:
        st.markdown("### Trực quan hóa Chuỗi (DAG)")
        
        graph = graphviz.Digraph()
        graph.attr(rankdir='LR')
        
        if st.session_state.fork_step >= 1:
            # Genesis và Block 1
            graph.node('G', 'Genesis', shape='box', style='filled', color='lightgrey')
            graph.node('B1', 'Block 1', shape='box')
            graph.edge('G', 'B1')
            
        if st.session_state.fork_step == 2:
            # Tạo Fork
            graph.node('B2A', 'Block 2A (Miner A)', shape='box', color='red', style='dashed')
            graph.node('B2B', 'Block 2B (Miner B)', shape='box', color='red', style='dashed')
            
            graph.edge('B1', 'B2A', label=' Latency')
            graph.edge('B1', 'B2B', label=' Latency')
            
            st.warning("⚠️ Đang xảy ra Fork! Mạng lưới bị chia tách tạm thời.")

        if st.session_state.fork_step == 3:
            # Giải quyết Fork
            graph.node('B2A', 'Block 2A', shape='box', color='green', penwidth='2') # Winner path
            graph.node('B2B', 'Block 2B (Orphan)', shape='box', color='grey', style='dotted') # Loser
            
            graph.edge('B1', 'B2A', penwidth='2')
            graph.edge('B1', 'B2B', style='dotted')
            
            # Block quyết định
            graph.node('B3', 'Block 3', shape='box', color='green', penwidth='2')
            graph.edge('B2A', 'B3', penwidth='2')
            
            st.success("✅ Fork đã được giải quyết theo quy tắc Chuỗi dài nhất (Longest Chain). Block 2B bị loại bỏ (Orphan block).")

        st.graphviz_chart(graph)