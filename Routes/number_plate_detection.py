import cv2
import numpy as np
import easyocr
import sys
import os
import imghdr

try:
    
    # Get image path from the command line arguments
    if len(sys.argv) < 2:
        raise ValueError("No image path provided")

    image_path = os.path.abspath(sys.argv[1])  # Normalize the path
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"File not found: {image_path}")

    print(f"Processing image at: {image_path}")

    # Load the image
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Failed to read image from {image_path}")

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Apply bilateral filtering
    filtered = cv2.bilateralFilter(gray, 11, 17, 17)

    # Edge detection
    edges = cv2.Canny(filtered, 30, 200)

    # Find contours
    contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]

    # Locate the license plate contour
    license_plate_contour = None
    for contour in contours:
        approx = cv2.approxPolyDP(contour, 10, True)
        if len(approx) == 4:  # Look for a rectangular shape
            license_plate_contour = approx
            break

    if license_plate_contour is None:
        print("No plate detected")
        sys.exit(0)

    # Masking the license plate region
    mask = np.zeros(gray.shape, dtype=np.uint8)
    cv2.drawContours(mask, [license_plate_contour], -1, 255, -1)
    x, y = np.where(mask == 255)
    cropped = gray[np.min(x):np.max(x)+1, np.min(y):np.max(y)+1]

    # OCR using EasyOCR
    reader = easyocr.Reader(['en'])
    results = reader.readtext(cropped)

    # Extract detected text
    if results:
        detected_text = results[0][-2]
        print(detected_text)
    else:
        print("No plate detected")

except Exception as e:
    print(f"Error: {str(e)}")
    sys.exit(1)
