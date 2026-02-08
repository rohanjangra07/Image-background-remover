import streamlit as st
from PIL import Image
from streamlit_image_comparison import image_comparison
import io

# Import backend logic
from utils import load_image, process_image, create_zip_archive, convert_image_to_bytes

# Page Config
st.set_page_config(
    page_title="Background Remover",
    page_icon="✂️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for "clean, minimal UI"
st.markdown("""
    <style>
    .main {
        padding-top: 2rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #ff4b4b;
        color: white;
    }
    div[data-testid="stFileUploader"] {
        width: 100%;
    }
    </style>
    """, unsafe_allow_html=True)

def main():
    # Sidebar
    st.sidebar.title("Settings ⚙️")
    
    st.sidebar.subheader("Upload Mode")
    mode = st.sidebar.radio("Choose mode:", ["Single Image", "Batch Processing"], index=0)
    
    st.sidebar.subheader("Background Options")
    bg_type = st.sidebar.radio("Background Type:", ["Transparent", "White", "Custom Color"])
    
    custom_color = "#ffffff"
    if bg_type == "Custom Color":
        custom_color = st.sidebar.color_picker("Pick a color", "#00ff00")

    # Main Content
    st.title("✂️ AI Background Remover")
    st.markdown("Upload your images below to automatically remove the background using AI.")

    if mode == "Single Image":
        handle_single_image(bg_type, custom_color)
    else:
        handle_batch_processing(bg_type, custom_color)

def handle_single_image(bg_type: str, custom_color: str):
    uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"], key="single_uploader")

    if uploaded_file is not None:
        image = load_image(uploaded_file)
        
        if image:
            # Layout
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Original")
                st.image(image, use_container_width=True)

            # Process Button
            # Use session state to store processed image for this file
            file_id = f"{uploaded_file.name}-{uploaded_file.size}"
            
            if "processed_image" not in st.session_state or st.session_state.get("current_file_id") != file_id:
                # Reset state if new file
                if st.button("Generate Preview & Remove Background"):
                    with st.spinner("Removing background..."):
                        try:
                            processed_image = process_image(image, bg_type, custom_color)
                            st.session_state["processed_image"] = processed_image
                            st.session_state["current_file_id"] = file_id
                            st.rerun() # Rerun to show result
                        except Exception as e:
                            st.error(f"An error occurred: {e}")
            
            # If processed image exists for current file
            if "processed_image" in st.session_state and st.session_state.get("current_file_id") == file_id:
                processed_image = st.session_state["processed_image"]
                
                with col2:
                    st.subheader("Result")
                    st.image(processed_image, use_container_width=True)
                
                # Bonus: Comparison Slider
                st.markdown("### 🔍 Before / After Comparison")
                image_comparison(
                    img1=image,
                    img2=processed_image,
                    label1="Original",
                    label2="Result",
                    width=700,
                    show_labels=True,
                    make_responsive=True,
                    in_memory=True
                )

                # Download Button
                st.markdown("### 📥 Download")
                buf = io.BytesIO()
                processed_image.save(buf, format="PNG")
                byte_im = buf.getvalue()
                
                file_name = f"processed_{uploaded_file.name.rsplit('.', 1)[0]}.png"
                
                st.download_button(
                    label="Download Result",
                    data=byte_im,
                    file_name=file_name,
                    mime="image/png"
                )
                
                # Option to clear
                if st.button("Clear & Process New Image"):
                    del st.session_state["processed_image"]
                    del st.session_state["current_file_id"]
                    st.rerun()

def handle_batch_processing(bg_type: str, custom_color: str):
    uploaded_files = st.file_uploader("Upload images", type=["jpg", "jpeg", "png"], accept_multiple_files=True, key="batch_uploader")
    
    if uploaded_files:
        st.info(f"Loaded {len(uploaded_files)} images.")
        
        # Check if we already processed these specific files
        # A simple way is to use a specific key for batch results
        
        if st.button("Process Batch"):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            processed_images = []
            
            for i, uploaded_file in enumerate(uploaded_files):
                status_text.text(f"Processing {uploaded_file.name}...")
                
                image = load_image(uploaded_file)
                if image:
                    processed = process_image(image, bg_type, custom_color)
                    image_name = uploaded_file.name
                    processed_images.append((image_name, processed))
                
                # Update progress
                progress_bar.progress((i + 1) / len(uploaded_files))
            
            status_text.text("Processing complete!")
            progress_bar.empty()
            
            # Store in session state
            st.session_state["batch_results"] = processed_images
            st.rerun()

    # Display Batch Results
    if "batch_results" in st.session_state and uploaded_files:
         # Verify length matches or simple existence check
         # (If user removes files, we might want to clear, but simple check is okay)
         
         processed_images = st.session_state["batch_results"]
         
         if processed_images:
            # Show Gallery
            st.subheader("Processed Images")
            
            # Create a flexible grid
            cols = st.columns(4)
            for idx, (name, img) in enumerate(processed_images):
                with cols[idx % 4]:
                    st.image(img, caption=name, use_container_width=True)
            
            # Create ZIP
            zip_bytes = create_zip_archive(processed_images)
            
            st.markdown("### 📦 Download All")
            st.download_button(
                label="Download ZIP",
                data=zip_bytes,
                file_name="processed_images_batch.zip",
                mime="application/zip"
            )

if __name__ == "__main__":
    main()
