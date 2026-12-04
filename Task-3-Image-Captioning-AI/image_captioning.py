import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import torch
import pytesseract

from transformers import (
    BlipProcessor,
    BlipForConditionalGeneration,
    CLIPProcessor,
    CLIPModel
)

# ==================================================
# CONFIGURATION
# ==================================================

BG = "#0F172A"
PANEL = "#1E293B"
PURPLE = "#8B5CF6"
GREEN = "#16A34A"
WHITE = "#FFFFFF"
LIGHT = "#CBD5E1"
CAPTION_BG = "#334155"

DEVICE = "cpu"

MODEL_BLIP = "Salesforce/blip-image-captioning-base"
MODEL_CLIP = "openai/clip-vit-base-patch32"

# Set the Tesseract executable path if required.
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

# ==================================================
# LOAD MODELS
# ==================================================

print("Loading BLIP model...")

blip_processor = BlipProcessor.from_pretrained(MODEL_BLIP)
blip_model = BlipForConditionalGeneration.from_pretrained(
    MODEL_BLIP
).to(DEVICE)

blip_model.eval()

print("Loading CLIP model...")

clip_processor = CLIPProcessor.from_pretrained(MODEL_CLIP)
clip_model = CLIPModel.from_pretrained(MODEL_CLIP).to(DEVICE)

clip_model.eval()

print("All AI models loaded successfully!")

# ==================================================
# IMAGE CATEGORIES
# ==================================================

CATEGORIES = [
    "an academic marksheet or examination result",
    "a college fee payment receipt",
    "a school or college identity card",
    "a passport or identification document",
    "a bank statement",
    "a handwritten document",
    "a printed document",
    "a portrait photograph of one person",
    "a group photograph of people",
    "a photograph of an animal",
    "a landscape photograph",
    "a photograph of a building",
    "a food photograph",
    "a vehicle photograph",
    "a screenshot of a computer or mobile screen"
]

selected_image = None
preview_image = None

# ==================================================
# IMAGE CLASSIFICATION
# ==================================================

def classify_image(image):

    inputs = clip_processor(
        text=CATEGORIES,
        images=image,
        return_tensors="pt",
        padding=True
    )

    inputs = {
        key: value.to(DEVICE)
        for key, value in inputs.items()
    }

    with torch.inference_mode():

        outputs = clip_model(**inputs)

        probabilities = outputs.logits_per_image.softmax(dim=1)

    scores = probabilities[0]

    best_index = scores.argmax().item()

    category = CATEGORIES[best_index]

    confidence = scores[best_index].item() * 100

    return category, confidence


# ==================================================
# GENERATE CAPTION
# ==================================================

def generate_image_caption(image):

    inputs = blip_processor(
        images=image,
        return_tensors="pt"
    )

    inputs = {
        key: value.to(DEVICE)
        for key, value in inputs.items()
    }

    with torch.inference_mode():

        output = blip_model.generate(
            **inputs,
            max_new_tokens=60,
            num_beams=5,
            repetition_penalty=1.2,
            no_repeat_ngram_size=2
        )

    caption = blip_processor.decode(
        output[0],
        skip_special_tokens=True
    )

    return caption.strip()


# ==================================================
# OCR TEXT EXTRACTION
# ==================================================

def extract_text(image):

    # Improve image readability
    gray_image = image.convert("L")

    extracted_text = pytesseract.image_to_string(
        gray_image,
        config="--psm 3"
    )

    extracted_text = extracted_text.strip()

    return extracted_text


# ==================================================
# UPLOAD IMAGE
# ==================================================

def upload_image():

    global selected_image, preview_image

    file_path = filedialog.askopenfilename(
        title="Select Image",
        filetypes=[
            ("Image Files", "*.jpg *.jpeg *.png *.bmp *.webp")
        ]
    )

    if not file_path:
        return

    try:

        selected_image = Image.open(file_path).convert("RGB")

        preview = selected_image.copy()

        preview.thumbnail((420, 260))

        preview_image = ImageTk.PhotoImage(preview)

        image_label.config(
            image=preview_image,
            text=""
        )

        category_label.config(
            text="Image uploaded successfully!"
        )

        caption_text.delete("1.0", tk.END)

        caption_text.insert(
            tk.END,
            "Click Generate Analysis to analyze your image."
        )

        ocr_text.delete("1.0", tk.END)

        ocr_text.insert(
            tk.END,
            "Extracted text will appear here."
        )

        analyze_button.config(state=tk.NORMAL)

    except Exception as error:

        messagebox.showerror(
            "Upload Error",
            str(error)
        )


# ==================================================
# ANALYZE IMAGE
# ==================================================

def analyze_image():

    if selected_image is None:
        messagebox.showwarning(
            "Warning",
            "Please upload an image first."
        )
        return

    analyze_button.config(state=tk.DISABLED)

    category_label.config(
        text="Analyzing image... Please wait."
    )

    caption_text.delete("1.0", tk.END)

    caption_text.insert(
        tk.END,
        "AI is generating a description..."
    )

    root.update_idletasks()

    try:

        # 1. Classification
        category, confidence = classify_image(selected_image)

        # 2. Caption generation
        caption = generate_image_caption(selected_image)

        # 3. OCR
        extracted = extract_text(selected_image)

        # Display category
        category_label.config(
            text=f"{category.title()}  |  Confidence: {confidence:.1f}%"
        )

        # Display caption
        caption_text.delete("1.0", tk.END)

        caption_text.insert(
            tk.END,
            caption
        )

        # Display OCR
        ocr_text.delete("1.0", tk.END)

        if extracted:

            ocr_text.insert(
                tk.END,
                extracted
            )

        else:

            ocr_text.insert(
                tk.END,
                "No readable text detected in this image."
            )

    except Exception as error:

        messagebox.showerror(
            "Analysis Error",
            str(error)
        )

        category_label.config(
            text="Analysis failed. Please try again."
        )

    finally:

        analyze_button.config(state=tk.NORMAL)


# ==================================================
# CLEAR IMAGE
# ==================================================

def clear_image():

    global selected_image, preview_image

    selected_image = None
    preview_image = None

    image_label.config(
        image="",
        text="Your image will appear here"
    )

    category_label.config(
        text="No image selected."
    )

    caption_text.delete("1.0", tk.END)

    caption_text.insert(
        tk.END,
        "Upload an image to get started."
    )

    ocr_text.delete("1.0", tk.END)

    ocr_text.insert(
        tk.END,
        "Extracted text will appear here."
    )

    analyze_button.config(state=tk.DISABLED)


# ==================================================
# GUI
# ==================================================

root = tk.Tk()

root.title("AI Image Understanding System")

root.geometry("850x900")

root.configure(bg=BG)

root.resizable(False, False)


# Heading

tk.Label(
    root,
    text="AI Image Understanding System",
    font=("Segoe UI", 24, "bold"),
    bg=BG,
    fg=PURPLE
).pack(pady=(20, 5))


tk.Label(
    root,
    text="Image Classification • Caption Generation • OCR",
    font=("Segoe UI", 11),
    bg=BG,
    fg=LIGHT
).pack(pady=(0, 15))


# Upload Button

tk.Button(
    root,
    text="📁 Upload Image",
    command=upload_image,
    font=("Segoe UI", 12, "bold"),
    bg=PURPLE,
    fg=WHITE,
    activebackground="#7C3AED",
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2",
    padx=25,
    pady=11
).pack(pady=10)


# Image Preview

image_panel = tk.Frame(
    root,
    bg=PANEL,
    width=500,
    height=280
)

image_panel.pack(pady=12)

image_panel.pack_propagate(False)


image_label = tk.Label(
    image_panel,
    text="Your image will appear here",
    font=("Segoe UI", 12),
    bg=PANEL,
    fg=LIGHT
)

image_label.pack(
    expand=True,
    fill="both"
)


# Action Buttons

button_frame = tk.Frame(
    root,
    bg=BG
)

button_frame.pack(pady=10)


analyze_button = tk.Button(
    button_frame,
    text="✨ Generate Analysis",
    command=analyze_image,
    font=("Segoe UI", 12, "bold"),
    bg=GREEN,
    fg=WHITE,
    activebackground="#15803D",
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2",
    padx=22,
    pady=12,
    state=tk.DISABLED
)

analyze_button.pack(side=tk.LEFT, padx=8)


tk.Button(
    button_frame,
    text="✕ Clear Image",
    command=clear_image,
    font=("Segoe UI", 12, "bold"),
    bg="#475569",
    fg=WHITE,
    activebackground="#334155",
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2",
    padx=22,
    pady=12
).pack(side=tk.LEFT, padx=8)


# Category

tk.Label(
    root,
    text="IMAGE CATEGORY",
    font=("Segoe UI", 11, "bold"),
    bg=BG,
    fg=PURPLE
).pack(pady=(12, 5))


category_label = tk.Label(
    root,
    text="No image selected.",
    font=("Segoe UI", 11),
    bg=BG,
    fg=WHITE,
    wraplength=780
)

category_label.pack(pady=5)


# Caption

tk.Label(
    root,
    text="GENERATED DESCRIPTION",
    font=("Segoe UI", 11, "bold"),
    bg=BG,
    fg=PURPLE
).pack(pady=(12, 5))


caption_text = tk.Text(
    root,
    height=4,
    width=85,
    font=("Segoe UI", 11),
    bg=CAPTION_BG,
    fg=WHITE,
    wrap=tk.WORD,
    relief="flat",
    padx=12,
    pady=10
)

caption_text.pack(padx=25, pady=5)

caption_text.insert(
    tk.END,
    "Upload an image to get started."
)


# OCR

tk.Label(
    root,
    text="EXTRACTED TEXT (OCR)",
    font=("Segoe UI", 11, "bold"),
    bg=BG,
    fg=PURPLE
).pack(pady=(12, 5))


ocr_text = tk.Text(
    root,
    height=6,
    width=85,
    font=("Consolas", 10),
    bg=CAPTION_BG,
    fg=WHITE,
    wrap=tk.WORD,
    relief="flat",
    padx=12,
    pady=10
)

ocr_text.pack(padx=25, pady=5)

ocr_text.insert(
    tk.END,
    "Extracted document text will appear here."
)


# Footer

tk.Label(
    root,
    text="Powered by BLIP • CLIP • Tesseract OCR",
    font=("Segoe UI", 9),
    bg=BG,
    fg="#94A3B8"
).pack(side=tk.BOTTOM, pady=10)


# Start Application

root.mainloop()