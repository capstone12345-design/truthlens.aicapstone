"""
TruthLensAI - Python/Streamlit version

Run:
    pip install streamlit pillow numpy
    streamlit run app.py

Important:
This is a prototype that reports basic image statistics. Pixel variance and
noise patterns alone cannot reliably determine whether an image is AI-generated
or manipulated. This app does NOT contain a trained AI/deepfake detection model.
"""

import io
import numpy as np
import streamlit as st
from PIL import Image, ImageStat

st.set_page_config(
    page_title="TruthLensAI",
    page_icon="🔎",
    layout="centered",
)

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #080c14 0%, #11172a 55%, #17102b 100%);
        color: #f3f4f6;
    }
    [data-testid="stHeader"] { background: transparent; }
    .hero { text-align: center; padding: 1.5rem 0 1rem; }
    .hero h1 { font-size: 2.8rem; font-weight: 800; color: white; }
    .hero p { color: #aab4c8; font-size: 1rem; }
    .panel {
        background: rgba(25, 35, 58, .72);
        border: 1px solid rgba(150, 160, 200, .18);
        border-radius: 18px;
        padding: 1.2rem;
        margin: .6rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <p>🔵 SYNTHETIC MEDIA INSPECTION PROTOTYPE</p>
      <h1>Truth<span style="color:#818cf8">LensAI</span></h1>
      <p>Explore image properties and basic pixel-level statistics.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="panel">', unsafe_allow_html=True)
st.subheader("Upload an image")
uploaded_file = st.file_uploader(
    "Choose a JPG, JPEG, PNG or WEBP image",
    type=["jpg", "jpeg", "png", "webp"],
)
st.caption("For this prototype, use an image smaller than 25 MB.")
st.markdown("</div>", unsafe_allow_html=True)


def calculate_image_statistics(image: Image.Image) -> dict:
    """Calculate descriptive image statistics; not an AI detector."""
    rgb = image.convert("RGB")
    pixels = np.asarray(rgb, dtype=np.float32)

    brightness = pixels.mean(axis=2)
    mean_brightness = float(np.mean(brightness))
    pixel_std = float(np.std(brightness))

    # Difference between neighboring pixels as a simple texture/noise indicator.
    horizontal_diff = np.abs(np.diff(brightness, axis=1))
    vertical_diff = np.abs(np.diff(brightness, axis=0))
    average_neighbor_difference = float(
        (horizontal_diff.mean() + vertical_diff.mean()) / 2
    )

    # Image file metadata and format are descriptive, not proof of manipulation.
    return {
        "width": image.width,
        "height": image.height,
        "format": image.format or "Unknown",
        "mean_brightness": mean_brightness,
        "pixel_standard_deviation": pixel_std,
        "neighbor_difference": average_neighbor_difference,
    }


if uploaded_file is not None:
    raw_bytes = uploaded_file.getvalue()

    if len(raw_bytes) > 25 * 1024 * 1024:
        st.error("The image is larger than 25 MB. Please choose a smaller file.")
        st.stop()

    try:
        image = Image.open(io.BytesIO(raw_bytes))
        st.image(image, caption=uploaded_file.name, use_container_width=True)

        if st.button("Analyze Image Properties", type="primary", use_container_width=True):
            with st.spinner("Calculating image statistics..."):
                stats = calculate_image_statistics(image)

            st.markdown('<div class="panel">', unsafe_allow_html=True)
            st.subheader("Image analysis")
            col1, col2 = st.columns(2)
            col1.metric("Image dimensions", f'{stats["width"]} × {stats["height"]}')
            col2.metric("File format", stats["format"])
            col1.metric("Average brightness", f'{stats["mean_brightness"]:.2f} / 255')
            col2.metric(
                "Pixel standard deviation",
                f'{stats["pixel_standard_deviation"]:.2f}',
            )
            st.metric(
                "Average neighboring-pixel difference",
                f'{stats["neighbor_difference"]:.2f}',
            )
            st.markdown("</div>", unsafe_allow_html=True)

            st.warning(
                "These measurements describe the image only. They cannot confirm "
                "whether an image is real, AI-generated, or manipulated. A reliable "
                "verdict requires a trained and independently evaluated detection model."
            )

    except Exception as exc:
        st.error(f"Could not open this image: {exc}")

st.markdown("---")
st.caption(
    "TruthLensAI prototype • Statistical image inspection only • "
    "Results should not be treated as proof of authenticity."
)
