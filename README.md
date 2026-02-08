# ✂️ AI Background Remover

A production-ready background removal application built with Python and Streamlit.

## Features

- **Automated Background Removal**: Uses state-of-the-art AI (`rembg` / `U²-Net`) to remove backgrounds instantly.
- **Background Options**:
  - **Transparent**: Default output for PNGs.
  - **White**: Ideal for e-commerce.
  - **Custom Color**: Pick any global color for the background.
- **Batch Processing**: Upload multiple images and process them all at once.
- **Comparison Slider**: Interactively compare the original and processed images.
- **Download**:
  - Single processed images (PNG).
  - Batch results as a ZIP archive.

## Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/your-repo/background-removal-app.git
    cd background-removal-app
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  Run the application:
    ```bash
    streamlit run app.py
    ```

2.  Open your browser at `http://localhost:8501`.

3.  **Single Image Mode**:
    - Upload an image.
    - Select background settings in the sidebar.
    - Click "Generate Preview".
    - Use the slider to compare.
    - Click "Download Result".

4.  **Batch Processing Mode**:
    - Switch to "Batch Processing" in the sidebar.
    - Upload multiple images.
    - Click "Process Batch".
    - Download all results as a single ZIP file.

## Technologies Used

- **Streamlit**: For the interactive web interface.
- **Rembg**: For the AI-powered background removal.
- **Pillow**: For image processing and compositing.
- **NumPy**: For numerical operations.

## Deploying to Streamlit Cloud

1.  Push your code to GitHub.
2.  Log in to [Streamlit Cloud](https://streamlit.io/cloud).
3.  Click "New App" and select your repository.
4.  Set the main file path to `app.py`.
5.  Click "Deploy".
