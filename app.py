import io
import json
import os
import textwrap
import urllib.parse
import requests
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

st.set_page_config(
    page_title="Nhật Ký Mùa Bận - Webtoon Kế Kiểm",
    page_icon="📊",
    layout="centered",
)

st.markdown(
    """
    <style>
    .comic-header {
        text-align: center;
        padding: 0.5rem 0 1rem 0;
    }
    /* Tạo viền khung tranh chuẩn truyện tranh */
    [data-testid="stImage"] img {
        border: 3px solid #111827;
        border-radius: 6px;
        box-shadow: 4px 4px 0px #111827;
        margin-bottom: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_stories(filepath: str = "stories.json"):
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_resource
def get_comic_font(size: int = 22):
    """Tải font chữ viết tay hỗ trợ đầy đủ tiếng Việt (Patrick Hand từ Google Fonts)."""
    font_path = "PatrickHand-Regular.ttf"
    if not os.path.exists(font_path):
        try:
            url = "https://github.com/google/fonts/raw/main/ofl/patrickhand/PatrickHand-Regular.ttf"
            r = requests.get(url, timeout=10)
            if r.status_code == 200:
                with open(font_path, "wb") as f:
                    f.write(r.content)
        except Exception:
            pass

    if os.path.exists(font_path):
        return ImageFont.truetype(font_path, size)

    # Fallback sang font hệ thống Linux/Windows có sẵn tiếng Việt
    for sys_font in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "arial.ttf",
    ]:
        if os.path.exists(sys_font):
            return ImageFont.truetype(sys_font, size - 2)

    return ImageFont.load_default()


@st.cache_data(show_spinner=False)
def generate_ai_panel_bytes(prompt: str, seed: int) -> bytes | None:
    """Tự động tạo ảnh minh họa từ prompt bằng Pollinations.ai (miễn phí, không cần API key)."""
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=800&height=800&nologo=true&seed={seed}"
    try:
        resp = requests.get(url, timeout=45)
        if resp.status_code == 200 and resp.content:
            return resp.content
    except Exception:
        pass
    return None


def find_local_image(base_path: str) -> str | None:
    """Tự động tìm ảnh bất kể chữ hoa/thường hay nằm ở assets/ hay assets/tap_1/."""
    target_name = os.path.basename(base_path).lower()  # ví dụ: "panel_1"
    search_dirs = [os.path.dirname(base_path), "assets"]
    valid_exts = (".webp", ".png", ".jpg", ".jpeg", ".jfif")

    for folder in search_dirs:
        if os.path.exists(folder) and os.path.isdir(folder):
            for fname in os.listdir(folder):
                name_no_ext, ext = os.path.splitext(fname)
                if name_no_ext.lower() == target_name and ext.lower() in valid_exts:
                    return os.path.join(folder, fname)
    return None

def draw_speech_bubbles(img: Image.Image, bubbles: list) -> Image.Image:
    """Vẽ bong bóng lời thoại kiểu truyện tranh trực tiếp lên bức ảnh."""
    img = img.convert("RGBA")
    width, height = img.size
    draw = ImageDraw.Draw(img)

    font_text = get_comic_font(size=max(20, int(width * 0.03)))
    font_speaker = get_comic_font(size=max(18, int(width * 0.026)))

    for bubble in bubbles:
        speaker = bubble.get("speaker", "")
        text = bubble.get("text", "")
        pos = bubble.get("position", "top-left")

        # 1. Hộp dẫn truyện (Caption box màu vàng nhạt ở góc trên)
        if pos == "top-banner":
            lines = textwrap.wrap(text, width=42)
            padding = 14
            line_h = font_text.size + 6
            box_w = min(width - 40, max(260, max(len(l) for l in lines) * int(font_text.size * 0.52) + padding * 2))
            box_h = len(lines) * line_h + padding * 2

            x1, y1 = 20, 20
            x2, y2 = x1 + box_w, y1 + box_h

            draw.rectangle([x1, y1, x2, y2], fill="#FEF08A", outline="#111827", width=3)
            curr_y = y1 + padding
            for line in lines:
                draw.text((x1 + padding, curr_y), line, fill="#111827", font=font_text)
                curr_y += line_h
            continue

        # 2. Bong bóng lời thoại nhân vật (Hình bo tròn + đuôi nhọn chỉ hướng)
        wrap_chars = 30
        lines = textwrap.wrap(text, width=wrap_chars)
        padding_x, padding_y = 20, 14
        line_h = font_text.size + 6
        speaker_h = font_speaker.size + 6 if speaker else 0

        # Tính kích thước chính xác của khối chữ
        max_line_w = 0
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font_text)
            max_line_w = max(max_line_w, bbox[2] - bbox[0])

        if speaker:
            sp_bbox = draw.textbbox((0, 0), speaker, font=font_speaker)
            max_line_w = max(max_line_w, sp_bbox[2] - sp_bbox[0])

        box_w = min(int(width * 0.68), max_line_w + padding_x * 2)
        box_h = speaker_h + len(lines) * line_h + padding_y * 2

        margin = 22
        if pos == "top-left":
            x1, y1 = margin, margin
            tail_points = [(x1 + 55, y1 + box_h - 2), (x1 + 85, y1 + box_h - 2), (x1 + 60, y1 + box_h + 24)]
        elif pos == "top-right":
            x1, y1 = width - box_w - margin, margin
            tail_points = [(x1 + box_w - 85, y1 + box_h - 2), (x1 + box_w - 55, y1 + box_h - 2), (x1 + box_w - 60, y1 + box_h + 24)]
        elif pos == "bottom-left":
            x1, y1 = margin, height - box_h - margin - 18
            tail_points = [(x1 + 55, y1 + 2), (x1 + 85, y1 + 2), (x1 + 65, y1 - 22)]
        else:  # bottom-right
            x1, y1 = width - box_w - margin, height - box_h - margin - 18
            tail_points = [(x1 + box_w - 85, y1 + 2), (x1 + box_w - 55, y1 + 2), (x1 + box_w - 65, y1 - 22)]

        x2, y2 = x1 + box_w, y1 + box_h

        # Vẽ đuôi bong bóng thoại & khung trắng bo tròn
        draw.polygon(tail_points, fill="#FFFFFF", outline="#111827")
        draw.rounded_rectangle([x1, y1, x2, y2], radius=24, fill="#FFFFFF", outline="#111827", width=3)
        # Che đường viền giao nhau giữa đuôi và khung để liền mạch như truyện thật
        draw.polygon(tail_points, fill="#FFFFFF")

        curr_y = y1 + padding_y
        if speaker:
            speaker_color = "#1D4ED8" if "Minh" in speaker else "#B91C1C"
            draw.text((x1 + padding_x, curr_y), f"{speaker}:", fill=speaker_color, font=font_speaker)
            curr_y += speaker_h

        for line in lines:
            draw.text((x1 + padding_x, curr_y), line, fill="#111827", font=font_text)
            curr_y += line_h

    return img.convert("RGB")


def main():
    stories = load_stories()

    st.markdown(
        """
        <div class="comic-header">
            <h1>📊 NHẬT KÝ MÙA BẬN</h1>
            <p><i>Webtoon AI dành cho dân Kế toán – Kiểm toán</i></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    episode_titles = [ep["title"] for ep in stories]
    selected_title = st.selectbox("📖 Chọn tập muốn đọc:", episode_titles)
    current_ep = next(ep for ep in stories if ep["title"] == selected_title)

    add_bubbles = st.toggle("💬 Tự động vẽ bong bóng lời thoại lên tranh", value=True)
    st.divider()

    # Hiển thị lần lượt các khung truyện tranh
    for idx, panel in enumerate(current_ep["panels"]):
        local_file = find_local_image(panel["image"])
        img = None

        if local_file:
            img = Image.open(local_file)
        else:
            with st.spinner(f"🎨 AI đang vẽ Khung #{panel['panel_number']}... (chỉ mất vài giây ở lần đầu)"):
                img_bytes = generate_ai_panel_bytes(panel["prompt"], seed=100 + idx)
                if img_bytes:
                    img = Image.open(io.BytesIO(img_bytes))

        if img is not None:
            # Đảm bảo kích thước chuẩn 800x800 để bong bóng thoại cân đối
            img = img.resize((800, 800))
            if add_bubbles and panel.get("bubbles"):
                img = draw_speech_bubbles(img, panel["bubbles"])
            st.image(img, use_container_width=True)
        else:
            st.warning(f"Không thể tải ảnh cho Khung #{panel['panel_number']}. Hãy bấm F5 để thử lại.")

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
