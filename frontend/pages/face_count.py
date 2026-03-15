import streamlit as st
import requests
import json
from PIL import Image, ImageDraw


def show():

    st.header("Face Detection with Landmarks")

    uploaded_file = st.file_uploader(
        "Upload an image",
        type=["jpg", "jpeg", "png"]
    )

    if uploaded_file is not None:

        image = Image.open(uploaded_file).convert("RGB")

        st.image(image, caption="Uploaded Image", use_container_width=True)

        if st.button("Detect Faces"):

            files = {"file": uploaded_file.getvalue()}

            response = requests.post(
                "http://backend:8000/count-faces",
                files=files
            )

            if response.ok:

                data = response.json()
                faces = data.get("data_from_api", [])

                st.success(f"Faces detected: {data['face_count']}")

                draw = ImageDraw.Draw(image)

                for face in faces:

                    rect = face["faceRectangle"]

                    left = rect["left"]
                    top = rect["top"]
                    right = left + rect["width"]
                    bottom = top + rect["height"]

                    # Draw face bounding box
                    draw.rectangle(
                        [(left, top), (right, bottom)],
                        outline="green",
                        width=3
                    )

                    landmarks = face.get("faceLandmarks", {})

                    for point in landmarks.values():

                        x = point["x"]
                        y = point["y"]

                        r = 3

                        draw.ellipse(
                            [(x-r, y-r), (x+r, y+r)],
                            fill="red"
                        )

                st.subheader("Face Detection Result")

                st.image(image, use_container_width=True)

                with st.expander("Show Full JSON Response"):
                    st.json(faces)

            else:
                st.error("Error processing image.")
