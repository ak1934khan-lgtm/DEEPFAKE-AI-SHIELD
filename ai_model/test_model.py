
from pathlib import Path
from ai_model.detector import detect_deepfake

root = Path(__file__).resolve().parents[1]
test_folder = root / "test_images"

total = 0
correct = 0
errors = 0

print("\nDEEPFAKE AI SHIELD - MODEL TESTING")
print("=" * 55)

for expected in ["real", "fake"]:
    folder = test_folder / expected

    for image in sorted(folder.glob("*")):
        if image.suffix.lower() not in [".jpg", ".jpeg", ".png", ".webp"]:
            continue

        total += 1

        try:
            result = detect_deepfake(str(image))
            prediction = result["prediction"]
            confidence = result["confidence"] * 100

            if prediction == expected:
                correct += 1
                status = "CORRECT"
            else:
                status = "WRONG"

            print(f"\nImage: {image.name}")
            print(f"Expected: {expected}")
            print(f"Prediction: {prediction}")
            print(f"Confidence: {confidence:.2f}%")
            print(f"Result: {status}")

        except Exception as error:
            errors += 1
            print(f"\nError in {image.name}: {error}")

print("\n" + "=" * 55)
print("FINAL TEST REPORT")
print("=" * 55)

print(f"Total Images: {total}")
print(f"Correct Predictions: {correct}")
print(f"Incorrect Predictions: {total - correct - errors}")
print(f"Processing Errors: {errors}")

if total > 0:
    print(f"Test Accuracy: {correct / total * 100:.2f}%")
else:
    print("No test images found.")
