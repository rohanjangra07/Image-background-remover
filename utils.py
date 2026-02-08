import io
import zipfile
from typing import List, Tuple, Optional

import numpy as np
from PIL import Image, ImageColor
from rembg import remove
import streamlit as st

MAX_IMAGE_SIZE = 2048  # Max width/height to resize to for performance

def load_image(image_file):
    """
    Loads an image from a file-like object and validates it.
    Returns a PIL Image object or None if invalid.
    """
    try:
        image = Image.open(image_file)
        # Fix orientation if needed (exif)
        # image = ImageOps.exif_transpose(image) # Optional but good practice
        return image
    except Exception as e:
        st.error(f"Error loading image: {e}")
        return None

def resize_image(image: Image.Image, max_size: int = MAX_IMAGE_SIZE) -> Image.Image:
    """
    Resizes image if it exceeds max_size, maintaining aspect ratio.
    """
    if max(image.size) > max_size:
        image.thumbnail((max_size, max_size), Image.LANCZOS)
    return image

@st.cache_data(show_spinner=False)
def remove_background(image_bytes: bytes) -> bytes:
    """
    Removes background using rembg.
    Cached for performance on same image inputs.
    Input/Output are bytes to be hashable and compatible with rembg.
    """
    return remove(image_bytes)

def process_image(image: Image.Image, bg_type: str = "Transparent", custom_color: str = "#ffffff") -> Image.Image:
    """
    Orchestrates the background removal and compositing.
    Args:
        image: PIL Image input
        bg_type: "Transparent", "White", or "Custom"
        custom_color: Hex color string
    Returns:
        PIL Image with background removed/replaced
    """
    # 1. Resize if needed for performance
    image = resize_image(image)

    # 2. Convert to bytes for rembg
    img_byte_arr = io.BytesIO()
    image.save(img_byte_arr, format=image.format if image.format else 'PNG')
    img_bytes = img_byte_arr.getvalue()

    # 3. Remove background
    try:
        output_bytes = remove_background(img_bytes)
        result_image = Image.open(io.BytesIO(output_bytes)).convert("RGBA")
    except Exception as e:
        st.error(f"Error checking background removal: {e}")
        return image # Return original on failure

    # 4. Composite Background
    if bg_type == "Transparent":
        return result_image
    
    # Create background layer
    bg_color_tuple = (255, 255, 255, 255) # Default white
    
    if bg_type == "White":
        bg_color_tuple = (255, 255, 255, 255)
    elif bg_type == "Custom":
        c = ImageColor.getrgb(custom_color)
        bg_color_tuple = (c[0], c[1], c[2], 255)

    # Create solid color background
    background = Image.new("RGBA", result_image.size, bg_color_tuple)
    # Paste processed image over background (using alpha channel as mask)
    background.alpha_composite(result_image)
    
    return background.convert("RGB") if bg_type != "Transparent" else background

def convert_image_to_bytes(image: Image.Image, format: str = "PNG") -> bytes:
    buf = io.BytesIO()
    image.save(buf, format=format)
    return buf.getvalue()

def create_zip_archive(images: List[Tuple[str, Image.Image]]) -> bytes:
    """
    Creates a ZIP archive of processed images.
    Args:
        images: List of (filename, PIL Image) tuples
    Returns:
        Bytes of the ZIP file
    """
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for filename, img in images:
            # Ensure unique filenames or handle duplicates if needed (simple assumption here)
            img_bytes = convert_image_to_bytes(img)
            # Change extension to .png if transparent, or keep original if composited? 
            # Usually output is PNG for transparency compatibility.
            name_no_ext = filename.rsplit('.', 1)[0]
            zip_file.writestr(f"{name_no_ext}_processed.png", img_bytes)
    
    return zip_buffer.getvalue()
