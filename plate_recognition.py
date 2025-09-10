import keras_ocr
import sys
import cv2

# Initialize OCR
pipeline = keras_ocr.pipeline.Pipeline()

def detect_plate(image_path):
    image = keras_ocr.tools.read(image_path)
    prediction_groups = pipeline.recognize([image])

    # Return the recognized text
    return prediction_groups[0]  # Modify based on how you want to return results

if __name__ == '__main__':
    image_path = sys.argv[1]
    print(detect_plate(image_path))
