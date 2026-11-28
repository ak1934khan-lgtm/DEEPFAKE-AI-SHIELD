from PIL import Image
import cv2


MAX_IMAGE_PIXELS = 25_000_000


def validate_image(file_path, content_type):
    expected_formats = {
        "image/jpeg": "JPEG",
        "image/png": "PNG"
    }

    try:
        with Image.open(file_path) as image:
            if image.format != expected_formats.get(content_type):
                return False

            width, height = image.size

            if width * height > MAX_IMAGE_PIXELS:
                return False

            image.verify()

        with Image.open(file_path) as image:
            image.load()

        return True

    except Exception:
        return False


def validate_video(file_path):
    video = None

    try:
        with open(file_path, "rb") as file:
            header = file.read(12)

        if header[4:8] != b"ftyp":
            return False

        video = cv2.VideoCapture(str(file_path))

        if not video.isOpened():
            return False

        success, frame = video.read()

        return (
            success
            and frame is not None
            and frame.size > 0
        )

    except Exception:
        return False

    finally:
        if video is not None:
            video.release()


def validate_media(file_path, content_type):

    if content_type in ("image/jpeg", "image/png"):
        return validate_image(file_path, content_type)

    if content_type == "video/mp4":
        return validate_video(file_path)

    return False
