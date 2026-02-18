# import cv2
# import numpy as np

# # Load image
# img = cv2.imread("a.jpg")

# # 1. Convert to grayscale
# gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# # 2. Strong Gaussian blur (important!)
# blur = cv2.GaussianBlur(gray, (7,7), 0)

# # 3. Increase contrast
# contrast = cv2.addWeighted(blur, 1.8, blur, 0, -80)

# # 4. Canny edge detection (LOW thresholds)
# edges = cv2.Canny(contrast, 30, 90)

# # 5. Dilate edges to make lines solid
# kernel = np.ones((2,2), np.uint8)
# edges = cv2.dilate(edges, kernel, iterations=1)

# # 6. Invert for stencil look
# stencil = cv2.bitwise_not(edges)

# cv2.imwrite("stencil_canny.png", stencil)
# print("Saved stencil_canny.png")


# import cv2
# import numpy as np
# import replicate
# import os
# from dotenv import load_dotenv
# from PIL import Image
# from io import BytesIO

# # ===============================
# # ENV SETUP
# # ===============================
# load_dotenv()

# REPLICATE_API_KEY = os.environ.get("REPLICATE_API_TOKEN")
# if not REPLICATE_API_KEY:
#     raise Exception("REPLICATE_API_TOKEN not found in .env")

# # ===============================
# # PATHS
# # ===============================
# INPUT_IMAGE = "a.jpg"            # input image
# PREP_IMAGE = "prep.png"           # OpenCV output
# AI_OUTPUT = "ai_line.png"         # AI output
# FINAL_OUTPUT = "final_stencil.png"

# # ===============================
# # STEP 1 — OPENCV PREPROCESS
# # ===============================
# def preprocess_opencv(input_path, out_path=PREP_IMAGE):
#     print("▶ OpenCV preprocessing...")

#     img = cv2.imread(input_path)
#     if img is None:
#         raise Exception("Input image not found")

#     gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

#     # remove paper texture / noise
#     blur = cv2.GaussianBlur(gray, (5, 5), 0)

#     # improve contrast
#     prep = cv2.normalize(blur, None, 0, 255, cv2.NORM_MINMAX)

#     cv2.imwrite(out_path, prep)
#     return out_path

# # ===============================
# # STEP 2 — AI LINE ART (REPLICATE)
# # ===============================
# def ai_lineart(prep_path, out_path=AI_OUTPUT):
#     print("▶ AI line art (Replicate ControlNet Scribble)...")

#     client = replicate.Client(api_token=REPLICATE_API_KEY)

#     output = client.run(
#         "jagilley/controlnet-scribble:435061a1b5a4c1e26740464bf786efdfa9cb3a3ac488595a2de23e143fdb0117",
#         input={
#             "image": open(prep_path, "rb"),
#             "prompt": (
#                 "clean tattoo stencil, black ink line art, "
#                 "simple smooth outlines, no shading, white background"
#             )
#         }
#     )

#     # Replicate returns File objects (not URLs)
#     img_bytes = output[0].read()
#     img = Image.open(BytesIO(img_bytes)).convert("L")
#     img.save(out_path)

#     return out_path

# # ===============================
# # STEP 3 — OPENCV FINAL POLISH
# # ===============================
# def postprocess_opencv(ai_image_path, out_path=FINAL_OUTPUT):
#     print("▶ Final OpenCV polish...")

#     img = cv2.imread(ai_image_path, cv2.IMREAD_GRAYSCALE)

#     # pure black & white stencil
#     _, bw = cv2.threshold(img, 180, 255, cv2.THRESH_BINARY)

#     # remove micro noise
#     kernel = np.ones((2, 2), np.uint8)
#     bw = cv2.morphologyEx(bw, cv2.MORPH_OPEN, kernel)

#     # slightly bold lines for tattoo tracing
#     bw = cv2.dilate(bw, kernel, iterations=1)

#     cv2.imwrite(out_path, bw)
#     return out_path

# # ===============================
# # MAIN PIPELINE
# # ===============================
# if __name__ == "__main__":
#     print("🚀 Tattoo Stencil Pipeline Started")

#     prep = preprocess_opencv(INPUT_IMAGE)
#     ai_out = ai_lineart(prep)
#     final = postprocess_opencv(ai_out)

#     print("✅ DONE!")
#     print("Final stencil saved as:", final)

# import cv2
# import numpy as np

# img = cv2.imread("a.jpg")

# # 1. Gray
# gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# # 2. Remove texture (VERY IMPORTANT)
# blur = cv2.bilateralFilter(gray, d=9, sigmaColor=75, sigmaSpace=75)

# # 3. Normalize contrast gently
# norm = cv2.normalize(blur, None, 0, 255, cv2.NORM_MINMAX)

# # 4. Adaptive edge detection
# edges = cv2.Canny(norm, 40, 120)

# # 5. Remove small noise
# kernel = np.ones((2,2), np.uint8)
# edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

# # 6. Thin & smooth lines
# edges = cv2.GaussianBlur(edges, (3,3), 0)

# # 7. Invert
# stencil = cv2.bitwise_not(edges)

# cv2.imwrite("best_opencv_stencil.png", stencil)
# print("Saved best_opencv_stencil.png")

# import cv2
# import numpy as np
# import torch
# from PIL import Image
# from diffusers import StableDiffusionControlNetPipeline, ControlNetModel

# # ==============================
# # CONFIG
# # ==============================
# DEVICE = "cpu"
# INPUT_IMAGE = "input.jpg"
# PREP_IMAGE = "prep.png"
# AI_OUTPUT = "ai_line.png"
# FINAL_OUTPUT = "final_stencil.png"

# torch.set_num_threads(4)

# # ==============================
# # STEP 1 — OPENCV PREPROCESS
# # ==============================
# def preprocess_image(path):
#     print("▶ OpenCV preprocessing...")

#     img = cv2.imread(path)
#     if img is None:
#         raise Exception("Image not found")

#     gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

#     blur = cv2.GaussianBlur(gray, (5, 5), 0)

#     clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
#     enhanced = clahe.apply(blur)

#     cv2.imwrite(PREP_IMAGE, enhanced)
#     return PREP_IMAGE


# # ==============================
# # STEP 2 — AI LINE ART (CPU)
# # ==============================
# def ai_lineart(prep_path):
#     print("▶ AI line art (CPU – slow but accurate)...")

#     controlnet = ControlNetModel.from_pretrained(
#         "lllyasviel/control_v11p_sd15_lineart"
#     )

#     pipe = StableDiffusionControlNetPipeline.from_pretrained(
#         "runwayml/stable-diffusion-v1-5",
#         controlnet=con


# from dotenv import load_dotenv
# import os
# import replicate
# import requests
# import cv2

# load_dotenv()
# assert os.getenv("REPLICATE_API_TOKEN")

# MODEL = "adirik/t2i-adapter-sdxl-lineart:a3d3e0bdeea4925a873179e55701e1091e4b4d7ddeee9a205b932d9de1d9f181"

# output = replicate.run(
#     MODEL,
#     input={
#         "image": open("a.jpg", "rb"),
#         "prompt": "black ink line art on white background, tattoo stencil, simple outline"
#     }
# )

# # Download
# img_data = requests.get(output[0]).content
# with open("raw.png", "wb") as f:
#     f.write(img_data)

# # Post-process
# img = cv2.imread("raw.png", cv2.IMREAD_GRAYSCALE)
# img = cv2.bitwise_not(img)
# _, img = cv2.threshold(img, 200, 255, cv2.THRESH_BINARY)

# cv2.imwrite("final_tattoo_stencil_white_bg.png", img)

# print("✅ FINAL WHITE BACKGROUND STENCIL READY")

# import cv2
# import numpy as np

# img = cv2.imread("a.jpg", cv2.IMREAD_GRAYSCALE)

# # Line-preserving smoothing (BEST for drawings)
# img = cv2.bilateralFilter(img, d=9, sigmaColor=50, sigmaSpace=50)

# edges = cv2.Canny(img, 40, 120)

# kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2,2))
# edges = cv2.dilate(edges, kernel, iterations=1)

# num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(edges, 8)

# clean = np.zeros_like(edges)

# for i in range(1, num_labels):
#     area = stats[i, cv2.CC_STAT_AREA]
#     width = stats[i, cv2.CC_STAT_WIDTH]
#     height = stats[i, cv2.CC_STAT_HEIGHT]

#     # KEEP ONLY STRUCTURAL LINES
#     if area > 180 and (width > 20 or height > 20):
#         clean[labels == i] = 255

# clean = cv2.bitwise_not(clean)
# cv2.imwrite("final_stencil.png", clean)

# import cv2
# import numpy as np

# img = cv2.imread("a.jpg", cv2.IMREAD_GRAYSCALE)

# _, bw = cv2.threshold(img, 200, 255, cv2.THRESH_BINARY)

# kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3,3))
# healed = cv2.morphologyEx(bw, cv2.MORPH_CLOSE, kernel, iterations=2)

# kernel2 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2,2))
# clean = cv2.morphologyEx(healed, cv2.MORPH_OPEN, kernel2, iterations=1)

# edges = cv2.Canny(clean, 40, 120)
# edges = cv2.bitwise_not(edges)

# cv2.imwrite("final_tattoo_stencil.png", edges)


# import cv2
# import numpy as np

# # Load image
# img = cv2.imread("a.jpg")

# # Grayscale
# gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# # Blur (remove shading noise)
# blur = cv2.GaussianBlur(gray, (5,5), 0)

# # Threshold
# stencil = cv2.adaptiveThreshold(
#     blur,
#     255,
#     cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
#     cv2.THRESH_BINARY,
#     11,
#     2
# )

# # --- REMOVE SMALL DOTS ---
# kernel = np.ones((2,2), np.uint8)
# stencil = cv2.morphologyEx(stencil, cv2.MORPH_OPEN, kernel)

# # --- SMOOTH LINES ---
# stencil = cv2.medianBlur(stencil, 3)

# # --- OPTIONAL: MAKE LINES BOLDER ---
# stencil = cv2.dilate(stencil, kernel, iterations=1)

# # Save
# cv2.imwrite("tattoo_stencil_final.png", stencil)

# # Show
# cv2.imshow("Tattoo Stencil", stencil)
# cv2.waitKey(0)
# cv2.destroyAllWindows()

# import cv2
# import numpy as np
# from skimage.filters import threshold_local
# from PIL import Image

# # 1️⃣ Load image
# img = cv2.imread("a.jpg", cv2.IMREAD_GRAYSCALE)

# # 2️⃣ Normalize lighting (important)
# img = cv2.equalizeHist(img)

# # 3️⃣ Adaptive threshold (better than canny)
# thresh = threshold_local(img, block_size=31, offset=5)
# binary = (img < thresh).astype(np.uint8) * 255

# # 4️⃣ Remove small noise
# kernel = np.ones((3,3), np.uint8)
# binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)

# # 5️⃣ Remove black fills (KEY STEP)
# binary = cv2.morphologyEx(binary, cv2.MORPH_GRADIENT, kernel)

# # 6️⃣ Strengthen lines
# binary = cv2.dilate(binary, kernel, iterations=1)

# # 7️⃣ Ensure white background
# binary = cv2.bitwise_not(binary)

# # 8️⃣ Save result
# Image.fromarray(binary).save("stencil_1.png")

# print("✅ Tattoo stencil_1 generated successfully")

# import cv2
# import numpy as np
# import os

# def convert_to_tattoo_stencil(image_path, output_path):
#     """
#     Converts a color image into a black and white pencil sketch (tattoo stencil style).

#     Args:
#         image_path (str): Path to the input image file.
#         output_path (str): Path to save the output stencil image file.
#     """
#     if not os.path.exists(image_path):
#         print(f"Error: Input image not found at {image_path}")
#         return

#     # Step 1: Read the image in BGR format
#     img = cv2.imread(image_path)
#     if img is None:
#         print(f"Error: Could not read image from {image_path}")
#         return

#     # Step 2: Convert the image to grayscale
#     gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

#     # Step 3: Invert the grayscale image (create a negative)
#     invert_img = cv2.bitwise_not(gray_img) # or invert_img = 255 - gray_img

#     # Step 4: Apply a Gaussian blur to the inverted image
#     # The kernel size (e.g., (111, 111)) determines the blur intensity. 
#     # Larger values create a softer sketch; smaller values keep more detail.
#     blur_img = cv2.GaussianBlur(invert_img, (111, 111), 0)

#     # Step 5: Invert the blurred image back
#     invblur_img = cv2.bitwise_not(blur_img) # or invblur_img = 255 - blur_img

#     # Step 6: Create the sketch by performing bit-wise division (color dodge effect)
#     # This blends the grayscale image with the inverted blurred image to highlight edges.
#     sketch_img = cv2.divide(gray_img, invblur_img, scale=256.0)

#     # Step 7: Save the resulting sketch image
#     cv2.imwrite(output_path, sketch_img)
#     print(f"Success: Sketch image saved to {output_path}")

#     # Optional: Display the original and sketch images
#     cv2.imshow("Original Image", img)
#     cv2.imshow("Tattoo Stencil Sketch", sketch_img)
#     cv2.waitKey(0) # Wait indefinitely for a keypress to close windows
#     cv2.destroyAllWindows()

# if __name__ == "__main__":
#     # Define your input and output file names
#     input_file = '12.1.png'
#     output_file = 'tattoo_stencil.png'
    
#     convert_to_tattoo_stencil(input_file, output_file)


# import cv2
# import numpy as np
# from PIL import Image
# import matplotlib.pyplot as plt

# class TattooStencilConverter:
#     """
#     Convert photos to tattoo stencil line art
#     Similar to professional stencil software
#     """
    
#     def __init__(self):
#         self.original_image = None
#         self.processed_image = None
    
#     def load_image(self, image_path):
#         """Load image from file path"""
#         self.original_image = cv2.imread(image_path)
#         if self.original_image is None:
#             raise ValueError(f"Could not load image from {image_path}")
#         return self.original_image
    
#     def convert_to_stencil(self, 
#                           edge_threshold=50,
#                           blur_amount=3,
#                           line_thickness=2,
#                           contrast=1.5,
#                           add_hatching=False,
#                           hatching_density=10):
#         """
#         Main conversion function
        
#         Parameters:
#         -----------
#         edge_threshold : int (10-150)
#             Threshold for edge detection. Higher = fewer details
#         blur_amount : int (1-5)
#             Gaussian blur kernel size for noise reduction
#         line_thickness : int (1-4)
#             Thickness of detected lines
#         contrast : float (0.5-3.0)
#             Contrast enhancement factor
#         add_hatching : bool
#             Whether to add crosshatch shading
#         hatching_density : int (5-20)
#             Spacing between hatching lines
        
#         Returns:
#         --------
#         numpy.ndarray : Processed stencil image
#         """
        
#         if self.original_image is None:
#             raise ValueError("No image loaded. Use load_image() first.")
        
#         img = self.original_image.copy()
        
#         # Step 1: Convert to grayscale
#         gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
#         # Step 2: Enhance contrast
#         gray = self._adjust_contrast(gray, contrast)
        
#         # Step 3: Apply Gaussian blur for noise reduction
#         if blur_amount > 0:
#             kernel_size = blur_amount * 2 + 1
#             gray = cv2.GaussianBlur(gray, (kernel_size, kernel_size), 0)
        
#         # Step 4: Edge detection using Canny
#         edges = cv2.Canny(gray, edge_threshold, edge_threshold * 2)
        
#         # Step 5: Thicken lines using dilation
#         if line_thickness > 1:
#             kernel = np.ones((line_thickness, line_thickness), np.uint8)
#             edges = cv2.dilate(edges, kernel, iterations=1)
        
#         # Step 6: Add hatching for shadows (optional)
#         if add_hatching:
#             edges = self._add_hatching(edges, gray, hatching_density)
        
#         # Step 7: Invert to get black lines on white background
#         stencil = cv2.bitwise_not(edges)
        
#         self.processed_image = stencil
#         return stencil
    
#     def _adjust_contrast(self, image, contrast):
#         """Adjust image contrast"""
#         # Apply contrast using convertScaleAbs
#         alpha = contrast  # Contrast control
#         beta = 0  # Brightness control
#         adjusted = cv2.convertScaleAbs(image, alpha=alpha, beta=beta)
#         return adjusted
    
#     def _add_hatching(self, edges, gray, density):
#         """Add crosshatch pattern for shading"""
#         result = edges.copy()
#         h, w = gray.shape
        
#         # Create hatching in dark areas
#         # Horizontal lines
#         for y in range(0, h, density):
#             mask = gray[y, :] < 128
#             result[y, mask] = 255
        
#         # Vertical lines for very dark areas
#         for x in range(0, w, density):
#             mask = gray[:, x] < 100
#             result[mask, x] = 255
        
#         # Diagonal lines for darkest areas
#         for i in range(-h, w, density * 2):
#             for y in range(h):
#                 x = y + i
#                 if 0 <= x < w and gray[y, x] < 80:
#                     result[y, x] = 255
        
#         return result
    
#     def save_image(self, output_path):
#         """Save processed stencil image"""
#         if self.processed_image is None:
#             raise ValueError("No processed image. Run convert_to_stencil() first.")
        
#         cv2.imwrite(output_path, self.processed_image)
#         print(f"Stencil saved to: {output_path}")
    
#     def display_comparison(self):
#         """Display original and processed images side by side"""
#         if self.processed_image is None:
#             raise ValueError("No processed image. Run convert_to_stencil() first.")
        
#         fig, axes = plt.subplots(1, 2, figsize=(15, 7))
        
#         # Original
#         original_rgb = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2RGB)
#         axes[0].imshow(original_rgb)
#         axes[0].set_title('Original Image', fontsize=14, fontweight='bold')
#         axes[0].axis('off')
        
#         # Stencil
#         axes[1].imshow(self.processed_image, cmap='gray')
#         axes[1].set_title('Tattoo Stencil', fontsize=14, fontweight='bold')
#         axes[1].axis('off')
        
#         plt.tight_layout()
#         plt.show()


# # ==================== ADVANCED VERSION ====================

# class AdvancedTattooStencil(TattooStencilConverter):
#     """
#     Advanced version with additional features
#     """
    
#     def convert_to_stencil_advanced(self,
#                                    method='canny',
#                                    edge_threshold=50,
#                                    blur_amount=3,
#                                    line_thickness=2,
#                                    contrast=1.5,
#                                    add_hatching=False,
#                                    hatching_density=10,
#                                    morphology_iterations=1):
#         """
#         Advanced conversion with multiple edge detection methods
        
#         Parameters:
#         -----------
#         method : str
#             Edge detection method: 'canny', 'sobel', 'laplacian', 'xdog'
#         morphology_iterations : int
#             Number of morphological operations for cleanup
#         """
        
#         if self.original_image is None:
#             raise ValueError("No image loaded.")
        
#         img = self.original_image.copy()
#         gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
#         gray = self._adjust_contrast(gray, contrast)
        
#         if blur_amount > 0:
#             kernel_size = blur_amount * 2 + 1
#             gray = cv2.GaussianBlur(gray, (kernel_size, kernel_size), 0)
        
#         # Apply chosen edge detection method
#         if method == 'canny':
#             edges = cv2.Canny(gray, edge_threshold, edge_threshold * 2)
        
#         elif method == 'sobel':
#             sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
#             sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
#             edges = np.sqrt(sobelx**2 + sobely**2)
#             edges = np.uint8(edges / edges.max() * 255)
#             _, edges = cv2.threshold(edges, edge_threshold, 255, cv2.THRESH_BINARY)
        
#         elif method == 'laplacian':
#             edges = cv2.Laplacian(gray, cv2.CV_64F)
#             edges = np.uint8(np.absolute(edges))
#             _, edges = cv2.threshold(edges, edge_threshold, 255, cv2.THRESH_BINARY)
        
#         elif method == 'xdog':
#             # XDoG (Extended Difference of Gaussians) - artistic style
#             edges = self._xdog_edges(gray, edge_threshold)
        
#         else:
#             raise ValueError(f"Unknown method: {method}")
        
#         # Morphological operations for cleanup
#         if morphology_iterations > 0:
#             kernel = np.ones((3, 3), np.uint8)
#             edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, 
#                                     iterations=morphology_iterations)
        
#         # Thicken lines
#         if line_thickness > 1:
#             kernel = np.ones((line_thickness, line_thickness), np.uint8)
#             edges = cv2.dilate(edges, kernel, iterations=1)
        
#         # Add hatching
#         if add_hatching:
#             edges = self._add_hatching(edges, gray, hatching_density)
        
#         # Invert
#         stencil = cv2.bitwise_not(edges)
        
#         self.processed_image = stencil
#         return stencil
    
#     def _xdog_edges(self, gray, threshold):
#         """Extended Difference of Gaussians for artistic edges"""
#         # First Gaussian
#         sigma1 = 0.5
#         g1 = cv2.GaussianBlur(gray, (0, 0), sigma1)
        
#         # Second Gaussian
#         sigma2 = sigma1 * 1.6
#         g2 = cv2.GaussianBlur(gray, (0, 0), sigma2)
        
#         # Difference
#         dog = g1 - g2
        
#         # Threshold
#         dog = np.where(dog > threshold, 255, 0).astype(np.uint8)
        
#         return dog
    
#     def batch_process(self, input_folder, output_folder, **kwargs):
#         """Process multiple images in a folder"""
#         import os
#         from pathlib import Path
        
#         Path(output_folder).mkdir(parents=True, exist_ok=True)
        
#         for filename in os.listdir(input_folder):
#             if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
#                 input_path = os.path.join(input_folder, filename)
#                 output_path = os.path.join(output_folder, f"stencil_{filename}")
                
#                 print(f"Processing: {filename}")
#                 self.load_image(input_path)
#                 self.convert_to_stencil(**kwargs)
#                 self.save_image(output_path)
        
#         print(f"\nBatch processing complete! {len(os.listdir(output_folder))} images processed.")


# # ==================== USAGE EXAMPLES ====================

# def example_basic():
#     """Basic usage example"""
#     # Initialize converter
#     converter = TattooStencilConverter()
    
#     # Load image
#     converter.load_image('lioness.jpg')
    
#     # Convert to stencil with default settings
#     stencil = converter.convert_to_stencil(
#         edge_threshold=50,
#         blur_amount=3,
#         line_thickness=2,
#         contrast=1.5,
#         add_hatching=False
#     )
    
#     # Save result
#     converter.save_image('lioness_stencil.png')
    
#     # Display comparison
#     converter.display_comparison()


# def example_with_hatching():
#     """Example with hatching for shading"""
#     converter = TattooStencilConverter()
#     converter.load_image('lioness.jpg')
    
#     stencil = converter.convert_to_stencil(
#         edge_threshold=45,
#         blur_amount=2,
#         line_thickness=2,
#         contrast=1.8,
#         add_hatching=True,
#         hatching_density=8
#     )
    
#     converter.save_image('lioness_stencil_hatched.png')
#     converter.display_comparison()


# def example_advanced():
#     """Advanced example with different methods"""
#     converter = AdvancedTattooStencil()
#     converter.load_image('lioness.jpg')
    
#     # Try different edge detection methods
#     methods = ['canny', 'sobel', 'xdog']
    
#     fig, axes = plt.subplots(1, len(methods) + 1, figsize=(20, 5))
    
#     # Original
#     original_rgb = cv2.cvtColor(converter.original_image, cv2.COLOR_BGR2RGB)
#     axes[0].imshow(original_rgb)
#     axes[0].set_title('Original', fontsize=12, fontweight='bold')
#     axes[0].axis('off')
    
#     # Process with each method
#     for idx, method in enumerate(methods):
#         stencil = converter.convert_to_stencil_advanced(
#             method=method,
#             edge_threshold=50,
#             blur_amount=3,
#             line_thickness=2,
#             contrast=1.5
#         )
        
#         axes[idx + 1].imshow(stencil, cmap='gray')
#         axes[idx + 1].set_title(f'{method.upper()}', fontsize=12, fontweight='bold')
#         axes[idx + 1].axis('off')
    
#     plt.tight_layout()
#     plt.show()


# def example_batch_processing():
#     """Batch process multiple images"""
#     converter = AdvancedTattooStencil()
    
#     converter.batch_process(
#         input_folder='input_images',
#         output_folder='output_stencils',
#         edge_threshold=50,
#         blur_amount=3,
#         line_thickness=2,
#         contrast=1.5,
#         add_hatching=False
#     )


# def interactive_tuner():
#     """Interactive parameter tuning with trackbars"""
#     def nothing(x):
#         pass
    
#     # Load image
#     converter = TattooStencilConverter()
#     img_path = 'a.jpg'
#     converter.load_image(img_path)
    
#     # Create window and trackbars
#     cv2.namedWindow('Tattoo Stencil Tuner')
#     cv2.createTrackbar('Edge Threshold', 'Tattoo Stencil Tuner', 50, 150, nothing)
#     cv2.createTrackbar('Blur', 'Tattoo Stencil Tuner', 3, 5, nothing)
#     cv2.createTrackbar('Line Thickness', 'Tattoo Stencil Tuner', 2, 4, nothing)
#     cv2.createTrackbar('Contrast x10', 'Tattoo Stencil Tuner', 15, 30, nothing)
#     cv2.createTrackbar('Hatching (0=off)', 'Tattoo Stencil Tuner', 0, 1, nothing)
    
#     print("Adjust parameters using trackbars.")
#     print("Press 'S' to save current result.")
#     print("Press 'Q' to quit.")
    
#     while True:
#         # Get trackbar values
#         edge_threshold = cv2.getTrackbarPos('Edge Threshold', 'Tattoo Stencil Tuner')
#         blur_amount = cv2.getTrackbarPos('Blur', 'Tattoo Stencil Tuner')
#         line_thickness = cv2.getTrackbarPos('Line Thickness', 'Tattoo Stencil Tuner')
#         contrast = cv2.getTrackbarPos('Contrast x10', 'Tattoo Stencil Tuner') / 10.0
#         add_hatching = cv2.getTrackbarPos('Hatching (0=off)', 'Tattoo Stencil Tuner') == 1
        
#         # Process image
#         stencil = converter.convert_to_stencil(
#             edge_threshold=max(10, edge_threshold),
#             blur_amount=max(1, blur_amount),
#             line_thickness=max(1, line_thickness),
#             contrast=max(0.5, contrast),
#             add_hatching=add_hatching,
#             hatching_density=10
#         )
        
#         # Resize for display if too large
#         display = stencil.copy()
#         h, w = display.shape
#         if h > 800:
#             scale = 800 / h
#             display = cv2.resize(display, None, fx=scale, fy=scale)
        
#         cv2.imshow('Tattoo Stencil Tuner', display)
        
#         key = cv2.waitKey(1) & 0xFF
#         if key == ord('q'):
#             break
#         elif key == ord('s'):
#             converter.save_image('tuned_stencil.png')
#             print("Saved as 'tuned_stencil.png'")
    
#     cv2.destroyAllWindows()


# # ==================== MAIN ====================

# if __name__ == "__main__":
#     print("Tattoo Stencil Converter")
#     print("=" * 50)
#     print("\nChoose an example to run:")
#     print("1. Basic conversion")
#     print("2. With hatching/shading")
#     print("3. Compare different methods")
#     print("4. Interactive tuner (recommended)")
#     print("5. Batch processing")
    
#     choice = input("\nEnter choice (1-5): ")
    
#     if choice == '1':
#         example_basic()
#     elif choice == '2':
#         example_with_hatching()
#     elif choice == '3':
#         example_advanced()
#     elif choice == '4':
#         interactive_tuner()
#     elif choice == '5':
#         example_batch_processing()
#     else:
#         print("Invalid choice. Running interactive tuner...")
#         interactive_tuner()

# import cv2
# import numpy as np

# # -------------------------------
# # Tattoo Stencil Conversion Logic
# # -------------------------------
# def image_to_stencil(image):
#     # Convert to grayscale
#     gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

#     # Smooth image
#     blur = cv2.GaussianBlur(gray, (5, 5), 0)

#     # Increase contrast
#     contrast = cv2.addWeighted(
#         blur,
#         1.7,   # contrast
#         blur,
#         0,
#         -70    # brightness
#     )

#     # Edge detection
#     edges = cv2.Canny(contrast, 40, 120)

#     # Thicken lines
#     kernel = np.ones((2, 2), np.uint8)
#     edges = cv2.dilate(edges, kernel, iterations=1)

#     # Invert for stencil look
#     stencil = cv2.bitwise_not(edges)

#     return stencil


# # -------------------------------
# # MAIN
# # -------------------------------
# if __name__ == "__main__":

#     input_path = "1.jpg"     # <-- your image path
#     output_path = "tattoo_stencil.png"

#     img = cv2.imread(input_path)

#     if img is None:
#         raise FileNotFoundError("❌ Input image not found")

#     stencil = image_to_stencil(img)

#     cv2.imwrite(output_path, stencil)

#     print("✅ Tattoo stencil saved as:", output_path)

import cv2
import numpy as np

# -----------------------------
# LOAD IMAGE
# -----------------------------
img = cv2.imread("1.1.png")
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# -----------------------------
# STRONG PRE-CLEAN
# -----------------------------
gray = cv2.bilateralFilter(gray, 11, 90, 90)

# -----------------------------
# XDoG FUNCTION
# -----------------------------
def xdog(img, sigma=0.8, k=1.6, gamma=0.98, phi=200, eps=-0.08):
    g1 = cv2.GaussianBlur(img, (0, 0), sigma)
    g2 = cv2.GaussianBlur(img, (0, 0), sigma * k)
    dog = g1 - gamma * g2
    dog = dog / dog.max()
    xdog = np.where(dog < eps, 0, 1)
    return xdog

# -----------------------------
# APPLY XDoG
# -----------------------------
xd = xdog(gray.astype(np.float32) / 255.0)
xd = (xd * 255).astype(np.uint8)

# -----------------------------
# FORCE WHITE BACKGROUND
# -----------------------------
_, stencil = cv2.threshold(
    xd, 200, 255, cv2.THRESH_BINARY_INV
)

# -----------------------------
# CLEAN NOISE
# -----------------------------
kernel = np.ones((2, 2), np.uint8)
stencil = cv2.morphologyEx(stencil, cv2.MORPH_OPEN, kernel)
stencil = cv2.morphologyEx(stencil, cv2.MORPH_CLOSE, kernel)

# -----------------------------
# SAVE
# -----------------------------
cv2.imwrite("final_tattoo_stencil.png", stencil)
print("✅ FINAL stencil saved")

