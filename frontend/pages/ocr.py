import streamlit as st
import requests
from PIL import Image, ImageDraw

def confidence_color(conf):
    if conf > 0.95:
        return "green"
    elif conf > 0.80:
        return "orange"
    else:
        return "red"


def show():
    st.header("OCR (Text Recognition)")

    uploaded_file = st.file_uploader("Upload an image", type=["jpg","jpeg","png"])

    if uploaded_file is not None:

        image = Image.open(uploaded_file).convert("RGB")

        st.image(image, caption="Uploaded Image", use_container_width=True)

        if st.button("Process"):

            files = {"file": uploaded_file.getvalue()}
            response = requests.post("http://backend:8000/ocr", files=files)

            if response.ok:

                data = response.json()
                api_data = data.get("data_from_api", {})

                st.subheader("Recognized Text")

                st.text_area(
                    "OCR Output",
                    data.get("text", ""),
                    height=200
                )

                draw = ImageDraw.Draw(image)

                pages = api_data["analyzeResult"]["readResults"]

                for page in pages:
                    for line in page["lines"]:
                        for word in line["words"]:

                            box = word["boundingBox"]

                            points = [
                                (box[0], box[1]),
                                (box[2], box[3]),
                                (box[4], box[5]),
                                (box[6], box[7])
                            ]

                            confidence = word.get("confidence",0)
                            color = confidence_color(confidence)

                            draw.polygon(points, outline=color, width=3)

                            draw.text(
                                (box[0], box[1]-12),
                                f'{word["text"]} ({confidence:.2f})',
                                fill=color
                            )

                st.subheader("OCR Visualization")

                st.image(image, use_container_width=True)

                with st.expander("Full Azure OCR JSON"):
                    st.json(api_data)

            else:
                st.error("Error processing image")
