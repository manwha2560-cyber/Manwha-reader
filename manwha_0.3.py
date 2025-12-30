import streamlit as st
from pathlib import Path
from PIL import Image, ImageFile
import shutil

# ✅ ป้องกัน image file is truncated
ImageFile.LOAD_TRUNCATED_IMAGES = True

# ================= CONFIG =================
BASE_DIR = Path("episodes")
BASE_DIR.mkdir(exist_ok=True)

MAX_WIDTH = 900  # resize เฉพาะความกว้าง (ไม่ crop)

st.set_page_config(page_title="Comic Reader", layout="wide")

# ================= STYLE (NO GAP, NO SEAM) =================
st.markdown("""
<style>
html, body {
    background-color: #000;
}

/* main container */
div[data-testid="stMainBlockContainer"] {
    max-width: 1500px;
    margin: auto;
    padding: 0;
}

/* reader area */
.reader {
    width: 900px;
    margin: auto;
    padding: 0;
    line-height: 0;
}

/* ลบช่องว่างของรูปทั้งหมด */
.reader img {
    display: block;
    margin: 0 !important;
    padding: 0 !important;
    border: 0;
}

/* ลบ margin ของ st.image */
div[data-testid="stImage"] {
    margin: 0 !important;
    padding: 0 !important;
}

/* 🔥 ปิด gap ที่ Streamlit แอบใส่ */
div[data-testid="stVerticalBlock"] {
    gap: 0 !important;
}

div[data-testid="stElementContainer"] {
    margin: 0 !important;
    padding: 0 !important;
}

/* ปิด spacing ของ figure */
figure {
    margin: 0 !important;
    padding: 0 !important;
}

/* story card */
.story-card {
    border: 1px solid #333;
    border-radius: 16px;
    padding: 18px;
    margin-bottom: 20px;
}
            
.story-title {
    font-size: 1.6rem;
    font-weight: bold;
}

/* 🔽 เว้นระยะปุ่มเปิดเรื่องจากชื่อ */
.open-story-btn {
    margin-top: 12px;
}

/* 🔽 เว้นระยะปุ่มลบเรื่องจากปุ่มเปิด */
.delete-story-btn {
    margin-top: 8px;
}

/* 🔽 ปุ่มย้อนกลับด้านล่าง */
.bottom-back {
    width: 900px;
    margin: 24px auto 40px auto;
}
</style>
""", unsafe_allow_html=True)

# ================= STATE =================
st.session_state.setdefault("page", "home")
st.session_state.setdefault("story", None)
st.session_state.setdefault("episode", None)
st.session_state.setdefault("edit_episode", None)
st.session_state.setdefault("delete_target", None)

# ================= IMAGE PROCESS (NO CROP) =================
def resize_if_needed(img: Image.Image, max_width=MAX_WIDTH) -> Image.Image:
    img = img.convert("RGB")
    w, h = img.size
    if w > max_width:
        new_h = int(h * max_width / w)
        img = img.resize((max_width, new_h), Image.LANCZOS)
    return img

# ================= DELETE DIALOG =================
@st.dialog("⚠️ ยืนยันการลบเรื่อง")
def confirm_delete_story():
    story = st.session_state.delete_target
    st.warning(f"คุณต้องการลบเรื่อง **{story.name}** ใช่หรือไม่?")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("🗑️ ลบ", use_container_width=True):
            shutil.rmtree(story)
            st.session_state.page = "home"
            st.session_state.delete_target = None
            st.rerun()
    with c2:
        if st.button("ยกเลิก", use_container_width=True):
            st.session_state.delete_target = None
            st.rerun()

# ================= HOME =================
if st.session_state.page == "home":
    st.title("📚 Comic Library")

    stories = sorted([p for p in BASE_DIR.iterdir() if p.is_dir()])

    for story in stories:
        cover = story / "cover.jpg"

        st.markdown("<div class='story-card'>", unsafe_allow_html=True)
        col1, col2 = st.columns([1, 4])

        with col1:
            if cover.exists():
                try:
                    st.image(Image.open(cover), use_container_width=True)
                except Exception:
                    st.warning("⚠️ รูปปกเสีย")
            else:
                st.markdown("📘 ไม่มีรูปปก")

        with col2:
            st.markdown(
                f"<div class='story-title'>📖 {story.name}</div>",
                unsafe_allow_html=True
            )

            # 🔽 ปุ่มเปิดเรื่อง
            st.markdown("<div class='open-story-btn'>", unsafe_allow_html=True)
            if st.button("📖 เปิดเรื่อง", key=f"open_{story.name}"):
                st.session_state.story = story.name
                st.session_state.page = "story"
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

            # 🔽 ปุ่มลบเรื่อง
            st.markdown("<div class='delete-story-btn'>", unsafe_allow_html=True)
            if st.button("🗑️ ลบเรื่อง", key=f"del_{story.name}"):
                st.session_state.delete_target = story
                confirm_delete_story()
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    st.divider()

    new_story = st.text_input("➕ เพิ่มเรื่องใหม่")
    if st.button("สร้างเรื่อง"):
        if new_story and not (BASE_DIR / new_story).exists():
            (BASE_DIR / new_story).mkdir()
            st.rerun()

# ================= STORY PAGE =================
elif st.session_state.page == "story":
    story_dir = BASE_DIR / st.session_state.story
    st.title(f"📘 {st.session_state.story}")

    if st.button("⬅ กลับหน้า Home"):
        st.session_state.page = "home"
        st.rerun()

    st.subheader("✏️ แก้ไขชื่อเรื่อง")
    new_name = st.text_input("ชื่อใหม่", value=st.session_state.story)
    if st.button("💾 บันทึกชื่อ"):
        new_path = BASE_DIR / new_name
        if new_name and not new_path.exists():
            shutil.move(story_dir, new_path)
            st.session_state.story = new_name
            st.rerun()

    st.subheader("🖼️ รูปปก")
    cover_path = story_dir / "cover.jpg"
    if cover_path.exists():
        st.image(Image.open(cover_path), width=250)

    cover_upload = st.file_uploader(
        "อัปโหลดรูปปกใหม่",
        type=["jpg", "png", "jpeg", "webp"]
    )
    if cover_upload:
        Image.open(cover_upload).convert("RGB").save(cover_path, quality=90)
        st.rerun()

    st.divider()

    st.subheader("📂 ตอนทั้งหมด")
    episodes = sorted([p for p in story_dir.iterdir() if p.is_dir()])

    for ep in episodes:
        c1, c2, c3 = st.columns([4, 1, 1])
        with c1:
            if st.button(f"📖 {ep.name}", key=f"read_{ep.name}"):
                st.session_state.episode = ep.name
                st.session_state.page = "reader"
                st.rerun()
        with c2:
            if st.button("✏️", key=f"edit_{ep.name}"):
                st.session_state.edit_episode = ep.name
        with c3:
            if st.button("🗑️", key=f"del_{ep.name}"):
                shutil.rmtree(ep)
                st.rerun()

    if st.session_state.edit_episode:
        ep_dir = story_dir / st.session_state.edit_episode
        st.divider()
        st.subheader(f"✏️ แก้ไขตอน: {ep_dir.name}")

        for img_path in sorted(ep_dir.glob("*")):
            st.image(Image.open(img_path), width=200)

        files = st.file_uploader(
            "เพิ่มรูป",
            accept_multiple_files=True,
            type=["jpg", "png", "jpeg", "webp"]
        )

        if st.button("💾 เพิ่มรูป"):
            if files:
                start = len(list(ep_dir.glob("*")))
                for i, f in enumerate(files, start=start):
                    resize_if_needed(Image.open(f)).save(
                        ep_dir / f"{i:03}.jpg", quality=90
                    )
                st.session_state.edit_episode = None
                st.rerun()

        if st.button("ยกเลิก"):
            st.session_state.edit_episode = None
            st.rerun()

    st.divider()

    st.subheader("➕ เพิ่มตอน")
    new_ep = st.text_input("ชื่อตอนใหม่")
    new_files = st.file_uploader(
        "อัปโหลดภาพ",
        accept_multiple_files=True,
        type=["jpg", "png", "jpeg", "webp"]
    )

    if st.button("บันทึกตอน"):
        if new_ep and new_files:
            ep_dir = story_dir / new_ep
            ep_dir.mkdir(exist_ok=True)
            for i, f in enumerate(new_files):
                resize_if_needed(Image.open(f)).save(
                    ep_dir / f"{i:03}.jpg", quality=90
                )
            st.session_state.episode = new_ep
            st.session_state.page = "reader"
            st.rerun()

# ================= READER =================
elif st.session_state.page == "reader":
    ep_dir = BASE_DIR / st.session_state.story / st.session_state.episode
    st.title(f"{st.session_state.story} — {st.session_state.episode}")

    if st.button("⬅ กลับ"):
        st.session_state.page = "story"
        st.rerun()

    st.markdown("<div class='reader'>", unsafe_allow_html=True)
    for img_path in sorted(ep_dir.glob("*")):
        st.image(Image.open(img_path), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='bottom-back'>", unsafe_allow_html=True)
    if st.button("⬅ ย้อนกลับไปหน้าตอน", use_container_width=True):
        st.session_state.page = "story"
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
