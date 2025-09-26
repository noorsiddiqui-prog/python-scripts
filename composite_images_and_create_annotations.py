import os
import random
from PIL import Image
import json

# ---------------- SETTINGS ----------------
DATASET_DIR = '/path/to/your/dataset'  # ⬅️ Update this path
OUTPUT_DIR = './multi_food_dataset_500'
IMAGE_SIZE = (224, 224)
NUM_COMPOSITES = 500
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --------------- STEP 1: Load Images ----------------
class_folders = [d for d in os.listdir(DATASET_DIR) if os.path.isdir(os.path.join(DATASET_DIR, d))]
class_to_images = {}

for class_name in class_folders:
    folder_path = os.path.join(DATASET_DIR, class_name)
    images = [os.path.join(folder_path, f) for f in os.listdir(folder_path)
              if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    if images:
        class_to_images[class_name] = images

if len(class_to_images) < 5:
    raise Exception("Need at least 5 different classes with images to create composites.")

# ------------- STEP 2: Composite Image Generator -------------
def create_composite_image(image_paths, class_names):
    images = [Image.open(p).convert("RGB").resize(IMAGE_SIZE) for p in image_paths]
    num = len(images)

    # Layout decision
    if num == 4:
        grid_size = (2, 2)
    else:  # num == 5
        grid_size = (3, 2)

    grid_w = IMAGE_SIZE[0] * grid_size[0]
    grid_h = IMAGE_SIZE[1] * grid_size[1]
    composite = Image.new("RGB", (grid_w, grid_h), color=(255, 255, 255))

    annotations = []
    for idx, img in enumerate(images):
        row = idx // grid_size[0]
        col = idx % grid_size[0]
        x = col * IMAGE_SIZE[0]
        y = row * IMAGE_SIZE[1]

        composite.paste(img, (x, y))

        label = class_names[idx]
        bbox = [x, y, x + IMAGE_SIZE[0], y + IMAGE_SIZE[1]]
        annotations.append({"label": label, "bbox": bbox})

    return composite, annotations

# ------------- STEP 3: Generate & Save Images + Annotations -------------
all_annotations = set()
used_filenames = set()
final_annotations = []

for i in range(NUM_COMPOSITES):
    while True:
        num_items = random.randint(4, 5)
        selected_classes = random.sample(list(class_to_images.keys()), k=num_items)
        selected_paths = [random.choice(class_to_images[cls]) for cls in selected_classes]

        composite_img, annotations = create_composite_image(selected_paths, selected_classes)

        # Build filename from class names
        base_name = "_".join(selected_classes).lower().replace(" ", "_")
        filename = f"{base_name}.jpg"

        # Avoid duplicates
        if filename in used_filenames:
            continue
        used_filenames.add(filename)
        break

    # Save image
    image_path = os.path.join(OUTPUT_DIR, filename)
    composite_img.save(image_path)

    # Save annotations
    final_annotations.append({
        "image": filename,
        "objects": annotations
    })

    if (i + 1) % 50 == 0:
        print(f"✅ Created {i+1}/{NUM_COMPOSITES} images...")

# ------------- STEP 4: Save Final Annotation File -------------
annotations_path = os.path.join(OUTPUT_DIR, 'annotations.json')
with open(annotations_path, 'w') as f:
    json.dump(final_annotations, f, indent=2)

print(f"\n🎉 Done! Created {NUM_COMPOSITES} images with filenames like 'fishes_salad_daal_rice.jpg'")
print(f"📁 Annotations saved to: {annotations_path}")
