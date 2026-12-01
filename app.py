import base64
import io
import json
import os
import textwrap
import urllib.parse
import requests
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

st.set_page_config(
    page_title="AUDIT TOON - Webtoon Kế toán & Kiểm toán",
    page_icon="📗",
    layout="wide",
)

# ================= CSS TÙY CHỈNH GIAO DIỆN GIỐNG WEBTOON =================
st.markdown(
    """
    <style>
    /* Ẩn thanh header mặc định của Streamlit và thu gọn lề trên */
    header[data-testid="stHeader"] { display: none; }
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 3rem !important;
        max-width: 1280px !important;
    }

    /* Thanh Navbar giống WEBTOON */
    .wt-navbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 0 18px 0;
        border-bottom: 1px solid #e5e7eb;
        margin-bottom: 24px;
        flex-wrap: wrap;
        gap: 12px;
    }
    .wt-nav-left {
        display: flex;
        align-items: center;
        gap: 26px;
        flex-wrap: wrap;
    }
    .wt-logo {
        background-color: #00DC64;
        color: #FFFFFF;
        font-weight: 900;
        font-size: 16px;
        line-height: 1.05;
        padding: 10px 10px;
        border-radius: 6px;
        transform: rotate(-4deg);
        letter-spacing: 0.5px;
        text-align: center;
        box-shadow: 0 2px 6px rgba(0, 220, 100, 0.35);
    }
    .wt-menu-item {
        font-weight: 800;
        font-size: 15px;
        color: #111827;
        letter-spacing: 0.3px;
        cursor: pointer;
    }
    .wt-menu-item:hover {
        color: #00DC64;
    }
    .wt-nav-right {
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .wt-sub-link {
        font-weight: 700;
        font-size: 13px;
        color: #374151;
    }
    .wt-btn-dark {
        background-color: #111827;
        color: #FFFFFF;
        font-weight: 700;
        font-size: 13px;
        padding: 7px 16px;
        border-radius: 999px;
    }
    .wt-btn-light {
        background-color: #FFFFFF;
        color: #111827;
        border: 1px solid #d1d5db;
        font-weight: 600;
        font-size: 13px;
        padding: 6px 15px;
        border-radius: 999px;
    }

    /* Tiêu đề chuyên mục */
    .wt-section-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
    }
    .wt-section-title {
        font-size: 22px;
        font-weight: 800;
        color: #111827;
        margin: 0;
    }
    .wt-view-all {
        font-size: 14px;
        color: #6b7280;
        font-weight: 600;
    }

    /* Thẻ truyện tranh 5 cột */
    .wt-card {
        margin-bottom: 8px;
    }
    .wt-cover-wrap {
        position: relative;
        width: 100%;
        aspect-ratio: 3 / 3.8;
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 3px 10px rgba(0,0,0,0.08);
        background-color: #1f2937;
    }
    .wt-cover-img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
    }
    .wt-cover-gradient {
        position: absolute;
        inset: 0;
        background: linear-gradient(to top, rgba(0,0,0,0.65) 0%, rgba(0,0,0,0.05) 45%, rgba(0,0,0,0) 100%);
    }
    .wt-rank-num {
        position: absolute;
        bottom: -6px;
        left: 10px;
        font-size: 52px;
        font-weight: 900;
        color: #FFFFFF;
        line-height: 1;
        text-shadow: 0 2px 8px rgba(0,0,0,0.55);
        font-family: 'Arial Black', sans-serif;
    }
    .wt-meta-row {
        display: flex;
        align-items: center;
        gap: 6px;
        margin-top: 6px;
        padding-left: 4px;
    }
    .wt-rank-up {
        color: #00B853;
        font-weight: 800;
        font-size: 12px;
    }
    .wt-card-title {
        font-size: 15px;
        font-weight: 700;
        color: #111827;
        margin: 2px 0 0 0;
        line-height: 1.3;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .wt-card-genre {
        font-size: 12.5px;
        color: #6b7280;
        margin: 2px 0 8px 0;
    }

    /* Viền khung tranh ở trang đọc */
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


# ================= CÁC HÀM XỬ LÝ DỮ LIỆU & HÌNH ẢNH =================
@st.cache_data
def load_stories(filepath: str = "stories.json"):
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def find_local_image(base_path: str) -> str | None:
    target_name = os.path.basename(base_path).lower()
    search_dirs = [os.path.dirname(base_path), "assets", "assets/tap_1"]
    valid_exts = (".webp", ".png", ".jpg", ".jpeg", ".jfif")

    for folder in search_dirs:
        if folder and os.path.exists(folder) and os.path.isdir(folder):
            for fname in os.listdir(folder):
                name_no_ext, ext = os.path.splitext(fname)
                if name_no_ext.lower() == target_name and ext.lower() in valid_exts:
                    return os.path.join(folder, fname)
    return None


def image_to_base64(img_path: str) -> str:
    with open(img_path, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")
    ext = os.path.splitext(img_path)[1].lower().replace(".", "")
    if ext == "jpg":
        ext = "jpeg"
    return f"data:image/{ext};base64,{data}"


def make_placeholder_cover(title: str, subtitle: str, bg_hex: str) -> str:
    """Tạo ảnh bìa dọc mẫu cho các series sắp ra mắt để đủ lưới 5 cột."""
    img = Image.new("RGB", (450, 570), color=bg_hex)
    draw = ImageDraw.Draw(img)
    # Vẽ họa tiết trang trí nhẹ ở nền
    draw.rectangle([24, 24, 426, 546], outline="#FFFFFF", width=2)
    font_big = get_comic_font(34)
    font_small = get_comic_font(20)

    lines = textwrap.wrap(title, width=16)
    y = 180
    for line in lines:
        draw.text((48, y), line, fill="#FFFFFF", font=font_big)
        y += 44
    draw.text((48, y + 16), subtitle, fill="#D1FAE5", font=font_small)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{b64}"


@st.cache_resource
def get_comic_font(size: int = 22):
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

    for sys_font in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "arial.ttf"]:
        if os.path.exists(sys_font):
            return ImageFont.truetype(sys_font, max(14, size - 2))
    return ImageFont.load_default()


@st.cache_data(show_spinner=False)
def generate_ai_panel_bytes(prompt: str, seed: int) -> bytes | None:
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=800&height=800&nologo=true&seed={seed}"
    try:
        resp = requests.get(url, timeout=45)
        if resp.status_code == 200 and resp.content:
            return resp.content
    except Exception:
        pass
    return None


def draw_speech_bubbles(img: Image.Image, bubbles: list) -> Image.Image:
    img = img.convert("RGBA")
    width, height = img.size
    draw = ImageDraw.Draw(img)

    font_text = get_comic_font(size=max(20, int(width * 0.03)))
    font_speaker = get_comic_font(size=max(18, int(width * 0.026)))

    for bubble in bubbles:
        speaker = bubble.get("speaker", "")
        text = bubble.get("text", "")
        pos = bubble.get("position", "top-left")

        if pos == "top-banner":
            lines = textwrap.wrap(text, width=42)
            padding = 14
            line_h = font_text.size + 6
            box_w = min(width - 40, max(260, max(len(l) for l in lines) * int(font_text.size * 0.52) + padding * 2))
            box_h = len(lines) * line_h + padding * 2
            x1, y1 = 20, 20
            draw.rectangle([x1, y1, x1 + box_w, y1 + box_h], fill="#FEF08A", outline="#111827", width=3)
            curr_y = y1 + padding
            for line in lines:
                draw.text((x1 + padding, curr_y), line, fill="#111827", font=font_text)
                curr_y += line_h
            continue

        lines = textwrap.wrap(text, width=30)
        padding_x, padding_y = 20, 14
        line_h = font_text.size + 6
        speaker_h = font_speaker.size + 6 if speaker else 0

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
        else:
            x1, y1 = width - box_w - margin, height - box_h - margin - 18
            tail_points = [(x1 + box_w - 85, y1 + 2), (x1 + box_w - 55, y1 + 2), (x1 + box_w - 65, y1 - 22)]

        x2, y2 = x1 + box_w, y1 + box_h
        draw.polygon(tail_points, fill="#FFFFFF", outline="#111827")
        draw.rounded_rectangle([x1, y1, x2, y2], radius=24, fill="#FFFFFF", outline="#111827", width=3)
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


# ================= GIAO DIỆN THANH ĐIỀU HƯỚNG (NAVBAR) =================
def render_navbar():
    st.markdown(
        """
        <div class="wt-navbar">
            <div class="wt-nav-left">
                <div class="wt-logo">AUDIT<br>TOON</div>
                <span class="wt-menu-item">TRUYỆN GỐC</span>
                <span class="wt-menu-item">THỂ LOẠI</span>
                <span class="wt-menu-item">BẢNG XẾP HẠNG</span>
                <span class="wt-menu-item">GÓC SÁNG TÁC</span>
            </div>
            <div class="wt-nav-right">
                <span class="wt-sub-link">AUDIT SHOP</span>
                <span class="wt-sub-link">CREATORS</span>
                <span class="wt-btn-dark">DASHBOARD</span>
                <span class="wt-btn-light">Log In</span>
                <span style="font-size:18px; cursor:pointer;">🔍</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ================= TRANG CHỦ GIỐNG WEBTOON =================
def render_home_page(stories: list):
    if "filter_tab" not in st.session_state:
        st.session_state.filter_tab = "Trending"

    # Tiêu đề mục Trending & Popular Series
    st.markdown(
        """
        <div class="wt-section-header">
            <h2 class="wt-section-title">Trending & Popular Series</h2>
            <span class="wt-view-all">View all &gt;</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Hai nút lọc dạng viên thuốc (Trending / Popular)
    col_t1, col_t2, _ = st.columns([1.2, 1.2, 8])
    with col_t1:
        if st.button(
            "Trending",
            type="primary" if st.session_state.filter_tab == "Trending" else "secondary",
            use_container_width=True,
        ):
            st.session_state.filter_tab = "Trending"
            st.rerun()
    with col_t2:
        if st.button(
            "Popular",
            type="primary" if st.session_state.filter_tab == "Popular" else "secondary",
            use_container_width=True,
        ):
            st.session_state.filter_tab = "Popular"
            st.rerun()

    st.write("")

    # Tự động lấy ảnh panel_1 làm ảnh bìa cho bộ truyện đầu tiên nếu chưa có cover riêng
    cover_1_path = find_local_image("assets/tap_1/cover") or find_local_image("assets/tap_1/panel_1")
    cover_1_src = (
        image_to_base64(cover_1_path)
        if cover_1_path
        else make_placeholder_cover("NHẬT KÝ MÙA BẬN", "Tập 1 đã lên sóng", "#1E3A8A")
    )

    series_catalog = [
        {
            "id": "tap_1",
            "title": "Nhật Ký Mùa Bận",
            "genre": "Hài công sở",
            "rank_delta": "▲ 8",
            "cover": cover_1_src,
            "available": True,
        },
        {
            "id": "tham_tu",
            "title": "Thám Tử Kiểm Toán",
            "genre": "Trinh thám BCTC",
            "rank_delta": "▲ 10",
            "cover": make_placeholder_cover("THÁM TỬ KIỂM TOÁN", "Sắp ra mắt", "#065F46"),
            "available": False,
        },
        {
            "id": "no_co",
            "title": "Vương Quốc Nợ - Có",
            "genre": "Chuẩn mực VAS/IFRS",
            "rank_delta": "▲ 5",
            "cover": make_placeholder_cover("VƯƠNG QUỐC NỢ - CÓ", "Sắp ra mắt", "#7C2D12"),
            "available": False,
        },
        {
            "id": "kho_dong",
            "title": "Bí Mật Kho Đông Lạnh",
            "genre": "Kiểm kê thực tế",
            "rank_delta": "▲ 12",
            "cover": make_placeholder_cover("BÍ MẬT KHO ĐÔNG LẠNH", "Sắp ra mắt", "#312E81"),
            "available": False,
        },
        {
            "id": "hop_dong",
            "title": "Hợp Đồng Nghìn Tỷ",
            "genre": "Kiểm soát nội bộ",
            "rank_delta": "▲ 3",
            "cover": make_placeholder_cover("HỢP ĐỒNG NGHÌN TỶ", "Sắp ra mắt", "#831843"),
            "available": False,
        },
    ]

    # Đảo thứ tự nhẹ khi người dùng bấm tab Popular để tạo hiệu ứng tương tác thật
    if st.session_state.filter_tab == "Popular":
        series_catalog = [series_catalog[0], series_catalog[2], series_catalog[1], series_catalog[4], series_catalog[3]]

    # Hiển thị lưới 5 cột y hệt WEBTOON
    cols = st.columns(5, gap="medium")
    for idx, item in enumerate(series_catalog):
        rank_number = idx + 1
        with cols[idx]:
            st.markdown(
                f"""
                <div class="wt-card">
                    <div class="wt-cover-wrap">
                        <img src="{item['cover']}" class="wt-cover-img" />
                        <div class="wt-cover-gradient"></div>
                        <div class="wt-rank-num">{rank_number}</div>
                    </div>
                    <div class="wt-meta-row">
                        <span class="wt-rank-up">{item['rank_delta']}</span>
                    </div>
                    <p class="wt-card-title" title="{item['title']}">{item['title']}</p>
                    <p class="wt-card-genre">{item['genre']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if item["available"]:
                if st.button("📖 Đọc ngay", key=f"read_{item['id']}", use_container_width=True):
                    st.session_state.view = "reader"
                    st.rerun()
            else:
                st.button("🔒 Sắp ra mắt", key=f"soon_{item['id']}", disabled=True, use_container_width=True)

    st.divider()
    st.markdown('<h3 class="wt-section-title" style="font-size:19px;">Now on AUDIT TOON</h3>', unsafe_allow_html=True)
    st.caption("Cập nhật tập mới mỗi tối thứ 6 hàng tuần • Dành riêng cho cộng đồng Kế toán – Kiểm toán Việt Nam.")


# ================= TRANG ĐỌC TRUYỆN CHI TIẾT =================
def render_reader_page(stories: list):
    col_back, col_title = st.columns([1.5, 6])
    with col_back:
        if st.button("← Trang chủ", use_container_width=True):
            st.session_state.view = "home"
            st.rerun()

    if not stories:
        st.error("Chưa tìm thấy dữ liệu trong file stories.json.")
        return

    episode_titles = [ep["title"] for ep in stories]
    selected_title = st.selectbox("📖 Chọn tập muốn đọc:", episode_titles)
    current_ep = next(ep for ep in stories if ep["title"] == selected_title)

    add_bubbles = st.toggle("💬 Hiển thị bong bóng lời thoại trên tranh", value=True)
    st.divider()

    # Căn giữa khung truyện dọc chuẩn Webtoon
    _, center_col, _ = st.columns([1, 2.2, 1])
    with center_col:
        for idx, panel in enumerate(current_ep["panels"]):
            local_file = find_local_image(panel["image"])
            img = None

            if local_file:
                img = Image.open(local_file)
            else:
                with st.spinner(f"🎨 AI đang vẽ Khung #{panel['panel_number']}..."):
                    img_bytes = generate_ai_panel_bytes(panel["prompt"], seed=100 + idx)
                    if img_bytes:
                        img = Image.open(io.BytesIO(img_bytes))

            if img is not None:
                img = img.resize((800, 800))
                if add_bubbles and panel.get("bubbles"):
                    img = draw_speech_bubbles(img, panel["bubbles"])
                st.image(img, use_container_width=True)

        st.divider()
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


# ================= ĐIỀU HƯỚNG CHÍNH =================
def main():
    if "view" not in st.session_state:
        st.session_state.view = "home"

    stories = load_stories()
    render_navbar()

    if st.session_state.view == "home":
        render_home_page(stories)
    else:
        render_reader_page(stories)


if __name__ == "__main__":
    main()
