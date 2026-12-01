import cv2
import os

# Folder containing matching original and filtered images
folder = "samples"

# Display size for every comparison panel (width, height).
# Each image is fitted without stretching; any unused space is black.
PANEL_SIZE = (640, 480)


def fit_to_panel(image, panel_size=PANEL_SIZE):
    """Scale proportionally and letterbox to a fixed panel size."""
    target_w, target_h = panel_size
    height, width = image.shape[:2]
    if width <= 0 or height <= 0:
        raise ValueError("Image dimensions must be positive")
    scale = min(target_w / width, target_h / height)
    resized_w = max(1, min(target_w, round(width * scale)))
    resized_h = max(1, min(target_h, round(height * scale)))
    interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
    resized = cv2.resize(image, (resized_w, resized_h), interpolation=interpolation)
    top = (target_h - resized_h) // 2
    bottom = target_h - resized_h - top
    left = (target_w - resized_w) // 2
    right = target_w - resized_w - left
    return cv2.copyMakeBorder(
        resized, top, bottom, left, right, cv2.BORDER_CONSTANT, value=(0, 0, 0)
    )


def main():
    if not os.path.isdir(folder):
        print(f"Missing image folder: {folder}")
        return

    files = os.listdir(folder)
    originals = {name[len("original_"):-4]: name for name in files
                 if name.startswith("original_") and name.lower().endswith(".png")}
    veins = {name[len("veins_"):-4]: name for name in files
             if name.startswith("veins_") and name.lower().endswith(".png")}
    common_indices = sorted(originals.keys() & veins.keys())
    rows = []

    for idx in common_indices:
        img1 = cv2.imread(os.path.join(folder, originals[idx]), cv2.IMREAD_COLOR)
        img2 = cv2.imread(os.path.join(folder, veins[idx]), cv2.IMREAD_COLOR)
        if img1 is None or img2 is None:
            print(f"Skipping {idx}: could not read one of the images")
            continue

        # Render both captures at the same panel size without distorting either.
        combined = cv2.hconcat([fit_to_panel(img1), fit_to_panel(img2)])
        rows.append(combined)

    if rows:
        output = cv2.vconcat(rows)
        out_path = os.path.join(folder, "all_combined.png")
        cv2.imwrite(out_path, output)
        print(f"Saved {out_path} with {len(rows)} pairs")
    else:
        print("No matching original/veins pairs found!")


if __name__ == "__main__":
    main()
