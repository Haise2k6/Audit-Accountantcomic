import json
import os
import streamlit as st

# Cấu hình trang (layout="centered" giúp khung đọc truyện dọc chuẩn như Webtoon)
st.set_page_config(
    page_title="Nhật Ký Mùa Bận - Webtoon Kế Kiểm",
    page_icon="📊",
    layout="centered",
)

# CSS tối giản giúp các khung tranh liền mạch và dễ đọc trên cả điện thoại lẫn máy tính
st.markdown(
    """
    <style>
    .comic-header {
        text-align: center;
        padding: 1rem 0 0.5rem 0;
    }
    .panel-box {
        border: 2px solid #262730;
        border-radius: 10px;
        padding: 1.2rem;
        margin-bottom: 1rem;
        background-color: #f8f9fa;
        color: #1f2937;
    }
    .panel-badge {
        font-weight: 700;
        font-size: 0.85rem;
        text-transform: uppercase;
        color: #2563eb;
        margin-bottom: 0.4rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_stories(filepath: str = "stories.json"):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    stories = load_stories()

    # Header thương hiệu
    st.markdown(
        """
        <div class="comic-header">
            <h1>📊 NHẬT KÝ MÙA BẬN</h1>
            <p><i>Truyện tranh AI dành cho dân Kế toán – Kiểm toán</i></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Thanh chọn tập truyện
    episode_titles = [ep["title"] for ep in stories]
    selected_title = st.selectbox("📖 Chọn tập muốn đọc:", episode_titles)
    current_ep = next(ep for ep in stories if ep["title"] == selected_title)

    st.divider()

    # Hiển thị lần lượt 4 khung tranh
    for panel in current_ep["panels"]:
        img_path = panel["image"]

        if os.path.exists(img_path):
            # Khi đã có ảnh thật trong thư mục assets/
            st.image(img_path, use_container_width=True)
        else:
            # Khung hiển thị tạm thời khi chưa tạo ảnh AI
            st.markdown(
                f"""
                <div class="panel-box">
                    <div class="panel-badge">Khung #{panel['panel_number']} (Chưa có ảnh: {img_path})</div>
                    <p><strong>🎬 Bối cảnh:</strong> {panel['scene']}</p>
                    <p style="margin-bottom:0;"><strong>💬 Lời thoại:</strong> {panel['dialogue']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()

    # Khu vực Mini-game trắc nghiệm nghiệp vụ cuối tập
    st.subheader("🧠 Góc Nghiệp Vụ Cuối Tập")
    quiz = current_ep["quiz"]

    user_choice = st.radio(
        quiz["question"],
        quiz["options"],
        index=None,
        key=f"quiz_{current_ep['id']}",
    )

    if st.button("Kiểm tra đáp án", type="primary"):
        if user_choice is None:
            st.warning("Bạn hãy chọn một đáp án trước khi kiểm tra nhé!")
        elif quiz["options"].index(user_choice) == quiz["answer_index"]:
            st.success(quiz["explanation"])
            st.balloons()
        else:
            st.error("Chưa chuẩn rồi! Hãy đọc lại gợi ý của chị Lan ở Khung #3 và thử lại nhé.")

    st.divider()

    # Nút tương tác cảm xúc đơn giản
    like_key = f"likes_{current_ep['id']}"
    if like_key not in st.session_state:
        st.session_state[like_key] = 128

    col1, col2 = st.columns([2, 3])
    with col1:
        if st.button(f"☕ Tiếp sức mùa kiểm toán ({st.session_state[like_key]})"):
            st.session_state[like_key] += 1
            st.rerun()
    with col2:
        st.caption(f"Series: {current_ep['series']} • Tác giả: {current_ep['author']}")


if __name__ == "__main__":
    main()
