import cv2, numpy as np, streamlit as st
from card_expiry_checker import extract_expiry, is_expired

st.title("Card Expiry Checker")
file = st.file_uploader("Upload card image", type=["jpg", "jpeg", "png"])

if file:
    img = cv2.imdecode(np.frombuffer(file.read(), np.uint8), cv2.IMREAD_COLOR)
    st.image(img, channels="BGR")
    result = extract_expiry(img)
    if result is None:
        st.warning("No expiry date found. Try a clearer photo.")
    else:
        month, year = result
        st.write(f"Detected expiry: **{month:02d}/{year % 100:02d}**")
        if is_expired(month, year):
            st.error("EXPIRED")
        else:
            st.success("VALID")