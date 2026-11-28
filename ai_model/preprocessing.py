from PIL import Image


def preprocess_image(file_path):
    with Image.open(file_path) as image:
        return image.convert("RGB")