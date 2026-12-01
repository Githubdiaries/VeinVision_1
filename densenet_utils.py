import numpy as np
import cv2


def preprocess_image(image, size=(224, 224)):
    """Preprocess image for DenseNet inference."""
    return cv2.dnn.blobFromImage(
        image, scalefactor=1.0, size=size,
        mean=(104, 117, 123), swapRB=True, crop=False
    )


def visualize_veins(original, mask, alpha=0.6):
    """Overlay the predicted mask on the original at its native dimensions."""
    height, width = original.shape[:2]
    if mask.shape[:2] != (height, width):
        mask = cv2.resize(mask, (width, height), interpolation=cv2.INTER_LINEAR)
    if mask.dtype != np.uint8:
        mask = cv2.normalize(mask, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    colored_mask = cv2.applyColorMap(mask, cv2.COLORMAP_JET)
    return cv2.addWeighted(original, 1 - alpha, colored_mask, alpha, 0)
