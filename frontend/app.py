import streamlit as st
from pages import face_count, ocr

def main():
    st.title("Azure Cognitive Services Demo")
    option = st.sidebar.selectbox("Select Capability", ("Count Faces", "OCR"))
    if option == "Count Faces":
        face_count.show()
    elif option == "OCR":
        ocr.show()

if __name__ == "__main__":
    main()
