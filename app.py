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

# ================= CSS TÙY CHỈNH GIAO DIỆN =================
st.markdown(
    """
    <style>
    header[data-testid="stHeader"] { display: none; }
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 3rem !important;
        max-width: 1200px !important;
    }

    /* Thanh Navbar */
    .wt-navbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 0 16px 0;
        border-bottom: 1px solid #e5e7eb;
        margin-bottom: 22px;
        flex-wrap: wrap;
        gap: 12px;
    }
    .wt-nav-left {
        display: flex;
        align-items: center;
        gap: 24px;
        flex-wrap: wrap;
    }
    .wt-logo {
        background-color: #00DC64;
        color: #FFFFFF;
        font-weight: 900;
        font-size: 16px;
        line-height: 1.05;
        padding: 10px;
        border-radius: 6px;
        transform: rotate(-4deg);
        letter-spacing: 0.5px;
        text-align: center;
        box-shadow: 0 2px 6px rgba(0, 220, 100, 0.35);
    }
    .wt-menu-item {
        font-weight: 800;
        font-size: 14.5px;
        color: #111827;
    }
    .wt-nav-right {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .wt-btn-dark {
        background-color: #111827;
        color: #FFFFFF;
        font-weight: 700;
        font-size: 13px;
        padding: 6px 15px;
        border-radius: 999px;
    }

    /* Thẻ truyện 5 cột trang chủ */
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
    .wt-cover-wrap {
        position: relative;
        width: 100%;
        aspect-ratio: 3 / 3.8;
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 3px 10px rgba(0,0,0,0.1);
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
        font-size: 50px;
        font-weight: 900;
        color: #FFFFFF;
        line-height: 1;
        text-shadow: 0 2px 8px rgba(0,0,0,0.55);
        font-family: 'Arial Black', sans-serif;
    }
    .wt-rank-up {
        color: #00B853;
        font-weight: 800;
        font-size: 12px;
        display: inline-block;
        margin-top: 6px;
    }
    .wt-card-title {
        font-size: 15px;
        font-weight: 700;
        color: #111827;
        margin: 2px 0 0 0;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .wt-card-genre {
        font-size: 12.5px;
        color: #6b7280;
        margin: 2px 0 8px 0;
    }

    /* Trang chi tiết truyện */
    .detail-cover-box {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 6px 18px rgba(0,0,0,0.15);
        aspect-ratio: 3 / 4;
        background: #111827;
    }
    .detail-cover-box img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
    }
    .detail-title {
        font-size: 26px;
        font-weight: 800;
        color: #111827;
        margin: 0 0 14px 0;
    }
    .meta-table {
        width: 100%;
        border-collapse: collapse;
        margin-bottom: 14px;
        font-size: 14.5px;
    }
    .meta-table td {
        padding: 5px 4px;
        vertical-align: middle;
    }
    .meta-label {
        color: #4b5563;
        width: 170px;
        font-weight: 500;
    }
    .meta-value {
        color: #111827;
        font-weight: 600;
    }
    .tag-row {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-bottom: 16px;
    }
    .genre-tag {
        border: 1px solid #f59e0b;
        color: #d97706;
        background-color: #fffbeb;
        padding: 3px 12px;
        border-radius: 6px;
        font-size: 13px;
        font-weight: 600;
    }

    /* Tô màu 3 nút Đọc từ đầu (Xanh lá), Theo dõi (Hồng), Thích (Tím) */
    div[data-testid="stElementContainer"]:has(.btn-read-start) + div[data-testid="stElementContainer"] button {
        background-color: #84cc16 !important;
        color: #ffffff !important;
        border: none !important;
        font-weight: 700 !important;
        border-radius: 6px !important;
    }
    div[data-testid="stElementContainer"]:has(.btn-read-start) + div[data-testid="stElementContainer"] button:hover {
        background-color: #65a30d !important;
    }
    div[data-testid="stElementContainer"]:has(.btn-follow) + div[data-testid="stElementContainer"] button {
        background-color: #f43f5e !important;
        color: #ffffff !important;
        border: none !important;
        font-weight: 700 !important;
        border-radius: 6px !important;
    }
    div[data-testid="stElementContainer"]:has(.btn-follow) + div[data-testid="stElementContainer"] button:hover {
        background-color: #e11d48 !important;
    }
    div[data-testid="stElementContainer"]:has(.btn-like) + div[data-testid="stElementContainer"] button {
        background-color: #a855f7 !important;
        color: #ffffff !important;
        border: none !important;
        font-weight: 700 !important;
        border-radius: 6px !important;
    }
    div[data-testid="stElementContainer"]:has(.btn-like) + div[data-testid="stElementContainer"] button:hover {
        background-color: #9333ea !important;
    }

    .detail-subhead {
        font-size: 17px;
        font-weight: 800;
        color: #111827;
        margin: 18px 0 8px 0;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    .synopsis-text {
        font-size: 14.5px;
        line-height: 1.65;
        color: #374151;
        margin-bottom: 10px;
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
def load_series_episodes(series_id: str) -> list:
    filename = "tham_tu.json" if series_id == "tham_tu" else "stories.json"
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            st.error(f"Lỗi cú pháp trong file {filename}: {e}")
    return []


def find_local_image(base_path: str) -> str | None:
    """Tìm ảnh chính xác trong thư mục của tập truyện đó (không phân biệt chữ hoa/thường)."""
    folder = os.path.dirname(base_path)
    target_name = os.path.basename(base_path).lower()
    valid_exts = (".webp", ".png", ".jpg", ".jpeg", ".jfif")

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


def make_placeholder_cover(title: str, subtitle: str, bg_hex: str) -> str:
    img = Image.new("RGB", (450, 570), color=bg_hex)
    draw = ImageDraw.Draw(img)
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
            speaker_color = "#1D4ED8" if any(k in speaker for k in ["Minh", "Ji-hoon", "Tae-hyun"]) else "#B91C1C"
            draw.text((x1 + padding_x, curr_y), f"{speaker}:", fill=speaker_color, font=font_speaker)
            curr_y += speaker_h
        for line in lines:
            draw.text((x1 + padding_x, curr_y), line, fill="#111827", font=font_text)
            curr_y += line_h

    return img.convert("RGB")


def get_series_metadata(series_id: str) -> dict:
    """Thông tin chi tiết riêng cho từng đầu truyện."""
    if series_id == "tham_tu":
        cover_path = (
            find_local_image("assets/tham_tu_1/cover")
            or find_local_image("assets/tham_tu_1/panel_19")
            or find_local_image("assets/tham_tu_1/panel_1")
        )
        cover_src = (
            image_to_base64(cover_path)
            if cover_path
            else make_placeholder_cover("THÁM TỬ KIỂM TOÁN", "Korean BL Manhwa", "#065F46")
        )
        return {
            "id": "tham_tu",
            "title": "Thám Tử Kiểm Toán (Audit Detective)",
            "short_title": "Thám Tử Kiểm Toán",
            "genre_short": "Korean BL • Trinh thám BCTC",
            "cover": cover_src,
            "created_date": "02/12/2026",
            "author": "Kế Kiểm Studio AI",
            "status": "Đang ra (20 khung/chương)",
            "age": "16+ (Công sở & Boy Love)",
            "tags": ["Boy Love", "Korean Manhwa", "Trinh thám BCTC", "Kiểm toán", "Lãng mạn công sở"],
            "synopsis_full": (
                "<strong>Thám Tử Kiểm Toán</strong> lấy bối cảnh tại một hãng kiểm toán hàng đầu ở Gangnam, Seoul. "
                "<strong>Seo Ji-hoon</strong> — chàng Senior Auditor thông minh, nhạy bén với từng con số nhưng lại cực kỳ dễ đỏ mặt — "
                "cùng <strong>Kang Tae-hyun</strong>, vị Senior Audit Manager lạnh lùng, sắc sảo và luôn ngầm che chở cho cậu qua những đêm tăng ca xuyên màn đêm.<br><br>"
                "Đằng sau những bản Báo cáo tài chính hào nhoáng chuẩn bị lên sàn chứng khoán là hàng loạt thủ thuật gian lận tinh vi: "
                "doanh thu ma ghi nhận sai kỳ (Cut-off), hàng tồn kho ảo hay các giao dịch bên liên quan đầy mờ ám. "
                "Giữa những pha đấu trí căng thẳng với các tập đoàn lớn là những khoảnh khắc rung động ngọt ngào dưới ánh đèn đêm Seoul."
            ),
            "synopsis_short": (
                "<strong>Thám Tử Kiểm Toán</strong> xoay quanh màn hợp tác phá giải các vụ gian lận Báo cáo tài chính tại Seoul của "
                "Senior Auditor Seo Ji-hoon và Manager lạnh lùng Kang Tae-hyun..."
            ),
            "default_likes": 412,
            "default_follows": 2890,
            "default_views": 31450,
            "default_comments": [
                {"user": "Hủ Nữ Ngành Kiểm", "time": "1 giờ trước", "text": "Trưởng phòng Kang khoác áo vest lên vai Ji-hoon lúc nửa đêm xỉu ngang luôn á trời 😍"},
                {"user": "Auditor Gangnam", "time": "5 giờ trước", "text": "Vừa có hint BL ngọt lịm vừa soi lỗi Cut-off chuẩn IFRS 15, đọc cuốn không dứt ra được!"},
            ],
        }

    # Mặc định: Nhật Ký Mùa Bận
    cover_path = find_local_image("assets/tap_1/cover") or find_local_image("assets/tap_1/panel_1")
    cover_src = (
        image_to_base64(cover_path)
        if cover_path
        else make_placeholder_cover("NHẬT KÝ MÙA BẬN", "Webtoon Kế - Kiểm", "#1E3A8A")
    )
    return {
        "id": "nhat_ky_mua_ban",
        "title": "Nhật Ký Mùa Bận (Audit Season Diaries)",
        "short_title": "Nhật Ký Mùa Bận",
        "genre_short": "Hài công sở • Kế - Kiểm",
        "cover": cover_src,
        "created_date": "28/11/2026",
        "author": "Kế Kiểm Studio AI",
        "status": "Đang ra (Cập nhật hàng tuần)",
        "age": "Mọi lứa tuổi (Đặc biệt dân Kế - Kiểm)",
        "tags": ["Hài công sở", "Kế toán - Kiểm toán", "Đời thường", "Webtoon AI"],
        "synopsis_full": (
            "<strong>Nhật Ký Mùa Bận</strong> là series webtoon hài hước, chân thực xoay quanh hành trình sinh tồn qua mùa quyết toán của "
            "<strong>Minh</strong> — chàng Junior Auditor mới ra trường đầy nhiệt huyết nhưng luôn ám ảnh bởi những con số lệch 1 đồng lúc 2 giờ sáng — "
            "cùng <strong>Chị Lan</strong>, nữ Kế toán trưởng 'thép' với khả năng liếc mắt bắt lỗi chuẩn mực VAS/IFRS nhanh hơn cả hàm Excel.<br><br>"
            "Từ những đêm thức trắng đối chiếu sổ phụ ngân hàng cho tới các chuyến đi kiểm kê kho đông lạnh -20°C ngay chiều 31/12, "
            "mỗi chương truyện không chỉ mang lại tiếng cười giải tỏa áp lực mùa bận mà còn lồng ghép các tình huống nghiệp vụ thực tế."
        ),
        "synopsis_short": (
            "<strong>Nhật Ký Mùa Bận</strong> là series webtoon hài hước xoay quanh hành trình sinh tồn qua mùa quyết toán của Junior Auditor Minh và Kế toán trưởng Lan..."
        ),
        "default_likes": 248,
        "default_follows": 1420,
        "default_views": 18540,
        "default_comments": [
            {"user": "Junior Auditor Mất Ngủ", "time": "2 giờ trước", "text": "Chương 1 lệch 1 đồng lúc 2h sáng chạm đúng nỗi đau nghề nghiệp luôn á trời 😂"},
            {"user": "Kế Toán Tổng Hợp 99", "time": "1 ngày trước", "text": "Chị Lan ngầu đét! Đúng chuẩn Kế toán trưởng nhà người ta, liếc phát ra ngay dòng sai."},
        ],
    }


# ================= THANH ĐIỀU HƯỚNG =================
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
                <span class="wt-btn-dark">KẾ KIỂM STUDIO</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ================= 1. TRANG CHỦ =================
def render_home_page():
    if "filter_tab" not in st.session_state:
        st.session_state.filter_tab = "Trending"

    st.markdown(
        """
        <div class="wt-section-header">
            <h2 class="wt-section-title">Trending & Popular Series</h2>
            <span style="font-size:14px; color:#6b7280; font-weight:600;">View all &gt;</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_t1, col_t2, _ = st.columns([1.2, 1.2, 8])
    with col_t1:
        if st.button("Trending", type="primary" if st.session_state.filter_tab == "Trending" else "secondary", use_container_width=True):
            st.session_state.filter_tab = "Trending"
            st.rerun()
    with col_t2:
        if st.button("Popular", type="primary" if st.session_state.filter_tab == "Popular" else "secondary", use_container_width=True):
            st.session_state.filter_tab = "Popular"
            st.rerun()

    st.write("")

    meta_1 = get_series_metadata("nhat_ky_mua_ban")
    meta_2 = get_series_metadata("tham_tu")
    eps_1 = load_series_episodes("nhat_ky_mua_ban")
    eps_2 = load_series_episodes("tham_tu")

    series_catalog = [
        {
            "id": "nhat_ky_mua_ban",
            "title": meta_1["short_title"],
            "genre": f"{meta_1['genre_short']} ({len(eps_1)} Chap)",
            "rank_delta": "▲ 8",
            "cover": meta_1["cover"],
            "available": True,
        },
        {
            "id": "tham_tu",
            "title": meta_2["short_title"],
            "genre": f"{meta_2['genre_short']} ({len(eps_2)} Chap)",
            "rank_delta": "▲ 15",
            "cover": meta_2["cover"],
            "available": True,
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

    if st.session_state.filter_tab == "Popular":
        series_catalog = [series_catalog[1], series_catalog[0], series_catalog[2], series_catalog[4], series_catalog[3]]

    cols = st.columns(5, gap="medium")
    for idx, item in enumerate(series_catalog):
        with cols[idx]:
            st.markdown(
                f"""
                <div>
                    <div class="wt-cover-wrap">
                        <img src="{item['cover']}" class="wt-cover-img" />
                        <div class="wt-cover-gradient"></div>
                        <div class="wt-rank-num">{idx + 1}</div>
                    </div>
                    <span class="wt-rank-up">{item['rank_delta']}</span>
                    <p class="wt-card-title" title="{item['title']}">{item['title']}</p>
                    <p class="wt-card-genre">{item['genre']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if item["available"]:
                if st.button("📖 Xem chi tiết", key=f"open_{item['id']}", use_container_width=True):
                    st.session_state.selected_series_id = item["id"]
                    st.session_state.view = "detail"
                    st.rerun()
            else:
                st.button("🔒 Sắp ra mắt", key=f"soon_{item['id']}", disabled=True, use_container_width=True)


# ================= 2. TRANG CHI TIẾT TRUYỆN =================
def render_detail_page():
    series_id = st.session_state.get("selected_series_id", "nhat_ky_mua_ban")
    meta = get_series_metadata(series_id)
    stories = load_series_episodes(series_id)

    # Khởi tạo state tương tác riêng cho từng bộ truyện
    likes_key = f"likes_{series_id}"
    liked_key = f"liked_{series_id}"
    follows_key = f"follows_{series_id}"
    followed_key = f"followed_{series_id}"
    views_key = f"views_{series_id}"
    cmts_key = f"comments_{series_id}"

    if likes_key not in st.session_state:
        st.session_state[likes_key] = meta["default_likes"]
    if liked_key not in st.session_state:
        st.session_state[liked_key] = False
    if follows_key not in st.session_state:
        st.session_state[follows_key] = meta["default_follows"]
    if followed_key not in st.session_state:
        st.session_state[followed_key] = False
    if views_key not in st.session_state:
        st.session_state[views_key] = meta["default_views"]
    if cmts_key not in st.session_state:
        st.session_state[cmts_key] = list(meta["default_comments"])
    if "expand_synopsis" not in st.session_state:
        st.session_state.expand_synopsis = True

    col_back, _ = st.columns([1.6, 8])
    with col_back:
        if st.button("← Quay lại Trang chủ", use_container_width=True):
            st.session_state.view = "home"
            st.rerun()

    st.write("")
    col_left, col_right = st.columns([1.05, 2.45], gap="large")

    with col_left:
        st.markdown(
            f"""
            <div class="detail-cover-box">
                <img src="{meta['cover']}" alt="{meta['title']}" />
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_right:
        st.markdown(f'<h1 class="detail-title">{meta["title"]}</h1>', unsafe_allow_html=True)

        tags_html = "".join([f'<span class="genre-tag">{t}</span>' for t in meta["tags"]])
        st.markdown(
            f"""
            <table class="meta-table">
                <tr>
                    <td class="meta-label">📅 Ngày tạo</td>
                    <td class="meta-value">{meta['created_date']}</td>
                </tr>
                <tr>
                    <td class="meta-label">👥 Nhóm sáng tác</td>
                    <td class="meta-value">{meta['author']}</td>
                </tr>
                <tr>
                    <td class="meta-label">📑 Tổng số chap</td>
                    <td class="meta-value">{len(stories)} Chương</td>
                </tr>
                <tr>
                    <td class="meta-label">📡 Tình trạng</td>
                    <td class="meta-value" style="color:#059669;">{meta['status']}</td>
                </tr>
                <tr>
                    <td class="meta-label">👤 Độ tuổi</td>
                    <td class="meta-value">{meta['age']}</td>
                </tr>
                <tr>
                    <td class="meta-label">👍 Lượt thích</td>
                    <td class="meta-value">{st.session_state[likes_key]:,}</td>
                </tr>
                <tr>
                    <td class="meta-label">❤️ Lượt theo dõi</td>
                    <td class="meta-value">{st.session_state[follows_key]:,}</td>
                </tr>
                <tr>
                    <td class="meta-label">👁️ Lượt xem</td>
                    <td class="meta-value">{st.session_state[views_key]:,}</td>
                </tr>
            </table>
            <div class="tag-row">{tags_html}</div>
            """,
            unsafe_allow_html=True,
        )

        b1, b2, b3, _ = st.columns([1.4, 1.4, 1.3, 1.5])
        with b1:
            st.markdown('<div class="btn-read-start"></div>', unsafe_allow_html=True)
            if st.button("📖 Đọc từ đầu", use_container_width=True, disabled=(len(stories) == 0)):
                st.session_state.selected_ep_idx = 0
                st.session_state[views_key] += 1
                st.session_state.view = "reader"
                st.rerun()

        with b2:
            st.markdown('<div class="btn-follow"></div>', unsafe_allow_html=True)
            follow_label = "💔 Đang theo dõi" if st.session_state[followed_key] else "❤️ Theo dõi"
            if st.button(follow_label, use_container_width=True):
                st.session_state[followed_key] = not st.session_state[followed_key]
                st.session_state[follows_key] += 1 if st.session_state[followed_key] else -1
                st.rerun()

        with b3:
            st.markdown('<div class="btn-like"></div>', unsafe_allow_html=True)
            like_label = "👍 Đã thích" if st.session_state[liked_key] else "👍 Thích"
            if st.button(like_label, use_container_width=True):
                st.session_state[liked_key] = not st.session_state[liked_key]
                st.session_state[likes_key] += 1 if st.session_state[liked_key] else -1
                st.rerun()

    st.divider()

    # Giới thiệu
    st.markdown('<div class="detail-subhead">ⓘ Giới Thiệu</div>', unsafe_allow_html=True)
    synopsis_html = meta["synopsis_full"] if st.session_state.expand_synopsis else meta["synopsis_short"]
    st.markdown(f'<div class="synopsis-text">{synopsis_html}</div>', unsafe_allow_html=True)

    _, mid_btn_col, _ = st.columns([4, 1.3, 4])
    with mid_btn_col:
        toggle_label = "Rút Gọn" if st.session_state.expand_synopsis else "Xem Thêm"
        if st.button(toggle_label, use_container_width=True):
            st.session_state.expand_synopsis = not st.session_state.expand_synopsis
            st.rerun()

    # Danh sách chương
    st.markdown('<div class="detail-subhead">📚 Danh Sách Chương</div>', unsafe_allow_html=True)
    if not stories:
        st.warning("Chưa tìm thấy chương nào. Hãy kiểm tra lại file JSON của bộ truyện này trên GitHub.")
    else:
        default_dates = ["28/11/2026", "02/12/2026", "04/12/2026", "11/12/2026"]
        with st.container(height=280, border=True):
            for rev_idx in range(len(stories) - 1, -1, -1):
                ep = stories[rev_idx]
                release_date = ep.get("release_date", default_dates[rev_idx % len(default_dates)])
                panel_count = len(ep.get("panels", []))
                clean_title = ep["title"].split(":", 1)[-1].strip()

                c_name, c_date, c_act = st.columns([5.5, 1.5, 1.2])
                with c_name:
                    st.markdown(
                        f"**Chương {rev_idx + 1}:** {clean_title} "
                        f"<span style='color:#6b7280; font-size:12.5px;'>({panel_count} trang)</span>",
                        unsafe_allow_html=True,
                    )
                with c_date:
                    st.markdown(f"<div style='text-align:right; color:#6b7280; padding-top:4px;'>{release_date}</div>", unsafe_allow_html=True)
                with c_act:
                    if st.button("Đọc", key=f"chap_{series_id}_{rev_idx}", use_container_width=True):
                        st.session_state.selected_ep_idx = rev_idx
                        st.session_state[views_key] += 1
                        st.session_state.view = "reader"
                        st.rerun()
                st.markdown("<hr style='margin:4px 0; border-top:1px solid #f3f4f6;'>", unsafe_allow_html=True)

    # Bình luận
    st.markdown(
        f'<div class="detail-subhead" style="color:#ea580c;">💬 Bình Luận ({len(st.session_state[cmts_key])})</div>',
        unsafe_allow_html=True,
    )
    with st.form(f"comment_form_{series_id}", clear_on_submit=True):
        c_user, c_text = st.columns([1.5, 4.5])
        with c_user:
            user_name = st.text_input("Tên hiển thị", placeholder="VD: Auditor tập sự")
        with c_text:
            user_cmt = st.text_input("Nội dung bình luận", placeholder="Chia sẻ cảm nghĩ của bạn về bộ truyện...")
        if st.form_submit_button("Gửi bình luận") and user_cmt.strip():
            st.session_state[cmts_key].insert(
                0,
                {
                    "user": user_name.strip() if user_name.strip() else "Độc giả ẩn danh",
                    "time": "Vừa xong",
                    "text": user_cmt.strip(),
                },
            )
            st.rerun()

    for cmt in st.session_state[cmts_key]:
        st.markdown(
            f"""
            <div style="background:#f9fafb; border:1px solid #e5e7eb; border-radius:8px; padding:10px 14px; margin-bottom:8px;">
                <div style="font-weight:700; font-size:13.5px; color:#111827;">
                    {cmt['user']} <span style="font-weight:400; color:#6b7280; font-size:12px;">• {cmt['time']}</span>
                </div>
                <div style="font-size:14px; color:#374151; margin-top:4px;">{cmt['text']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ================= 3. TRANG ĐỌC TRUYỆN CHI TIẾT =================
def render_reader_page():
    series_id = st.session_state.get("selected_series_id", "nhat_ky_mua_ban")
    stories = load_series_episodes(series_id)

    if not stories:
        st.error("Chưa có dữ liệu chương cho bộ truyện này.")
        if st.button("← Quay lại"):
            st.session_state.view = "detail"
            st.rerun()
        return

    ep_idx = max(0, min(st.session_state.get("selected_ep_idx", 0), len(stories) - 1))
    current_ep = stories[ep_idx]

    nav1, nav2, nav3, nav4 = st.columns([1.8, 3.2, 1.3, 1.3])
    with nav1:
        if st.button("← Danh sách chương", use_container_width=True):
            st.session_state.view = "detail"
            st.rerun()
    with nav2:
        episode_titles = [ep["title"] for ep in stories]
        chosen = st.selectbox("Chuyển nhanh chương:", episode_titles, index=ep_idx, label_visibility="collapsed")
        if episode_titles.index(chosen) != ep_idx:
            st.session_state.selected_ep_idx = episode_titles.index(chosen)
            st.rerun()
    with nav3:
        if st.button("⬅️ Chap trước", disabled=(ep_idx == 0), use_container_width=True):
            st.session_state.selected_ep_idx -= 1
            st.rerun()
    with nav4:
        if st.button("Chap sau ➡️", disabled=(ep_idx >= len(stories) - 1), use_container_width=True):
            st.session_state.selected_ep_idx += 1
            st.rerun()

    add_bubbles = st.toggle("💬 Hiển thị bong bóng lời thoại trên tranh", value=True)
    st.divider()

    _, center_col, _ = st.columns([1, 2.2, 1])
    with center_col:
        st.markdown(f"<h3 style='text-align:center; margin-bottom:16px;'>{current_ep['title']}</h3>", unsafe_allow_html=True)

        for idx, panel in enumerate(current_ep["panels"]):
            local_file = find_local_image(panel["image"])
            img = None

            if local_file:
                img = Image.open(local_file)
            else:
                with st.spinner(f"🎨 AI đang vẽ Trang #{panel['panel_number']}..."):
                    img_bytes = generate_ai_panel_bytes(panel["prompt"], seed=200 + idx)
                    if img_bytes:
                        img = Image.open(io.BytesIO(img_bytes))

            if img is not None:
                img = img.resize((800, 800))
                if add_bubbles and panel.get("bubbles"):
                    img = draw_speech_bubbles(img, panel["bubbles"])
                st.image(img, use_container_width=True)

        st.divider()
        st.subheader("🧠 Góc Nghiệp Vụ Cuối Chương")
        quiz = current_ep["quiz"]

        user_choice = st.radio(
            quiz["question"],
            quiz["options"],
            index=None,
            key=f"quiz_{series_id}_{current_ep['id']}",
        )

        if st.button("Kiểm tra đáp án", type="primary"):
            if user_choice is None:
                st.warning("Bạn hãy chọn một đáp án trước khi kiểm tra nhé!")
            elif quiz["options"].index(user_choice) == quiz["answer_index"]:
                st.success(quiz["explanation"])
                st.balloons()
            else:
                st.error("Chưa chuẩn rồi! Hãy đọc lại tình huống trong truyện và thử lại nhé.")

        st.divider()
        b_prev, b_list, b_next = st.columns([1.3, 1.5, 1.3])
        with b_prev:
            if st.button("⬅️ Chương trước", key="bot_prev", disabled=(ep_idx == 0), use_container_width=True):
                st.session_state.selected_ep_idx -= 1
                st.rerun()
        with b_list:
            if st.button("📚 Mục lục chương", key="bot_list", use_container_width=True):
                st.session_state.view = "detail"
                st.rerun()
        with b_next:
            if st.button("Chương sau ➡️", key="bot_next", disabled=(ep_idx >= len(stories) - 1), use_container_width=True):
                st.session_state.selected_ep_idx += 1
                st.rerun()


# ================= ĐIỀU HƯỚNG CHÍNH =================
def main():
    if "view" not in st.session_state:
        st.session_state.view = "home"
    if "selected_series_id" not in st.session_state:
        st.session_state.selected_series_id = "nhat_ky_mua_ban"

    render_navbar()

    if st.session_state.view == "home":
        render_home_page()
    elif st.session_state.view == "detail":
        render_detail_page()
    else:
        render_reader_page()


if __name__ == "__main__":
    main()
