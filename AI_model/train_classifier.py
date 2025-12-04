import os
import sys
import numpy as np
from sklearn.svm import SVC
from sklearn.preprocessing import LabelEncoder
import joblib

# Define consistent model directory (relative to this file)
MODEL_DIR = os.path.join(os.path.dirname(__file__), 'model')
os.makedirs(MODEL_DIR, exist_ok=True)

# Paths
embeddings_path = os.path.join(MODEL_DIR, 'embeddings.npy')
labels_path = os.path.join(MODEL_DIR, 'labels.npy')
classifier_path = os.path.join(MODEL_DIR, 'svm_classifier.joblib')
label_encoder_path = os.path.join(MODEL_DIR, 'label_encoder.joblib')
fallback_path = os.path.join(MODEL_DIR, 'fallback_classifier.joblib')

# Ensure embeddings and labels exist
if not os.path.exists(embeddings_path) or not os.path.exists(labels_path):
    raise FileNotFoundError("❌ Embeddings or labels not found! Run extract_embeddings.py first.")

# Load
embeddings = np.load(embeddings_path)
labels = np.load(labels_path)

# Basic sanity prints
print("Loaded embeddings shape:", getattr(embeddings, 'shape', None))
print("Loaded labels shape:", getattr(labels, 'shape', None))
try:
    unique_labels, counts = np.unique(labels, return_counts=True)
    print("Unique labels:", unique_labels)
    print("Counts per label:", counts)
except Exception as e:
    print("Warning: Could not compute unique labels:", e)

# Encode string labels to integers (works for single or multiple classes)
le = LabelEncoder()
integer_labels = le.fit_transform(labels)

# Save label encoder regardless (so you can decode integers later)
joblib.dump(le, label_encoder_path)
print(f"Saved label encoder -> {label_encoder_path}")

# Check number of distinct classes
num_classes = len(np.unique(integer_labels))
if num_classes < 2:
    # Cannot train SVC with < 2 classes. Save a fallback object instead.
    single_label = int(np.unique(integer_labels)[0]) if num_classes == 1 else None
    print("⚠️  Only one class detected. Skipping SVC training.")
    fallback = {
        "type": "single_class_fallback",
        "label_int": single_label,
        "label_str": le.inverse_transform([single_label])[0] if single_label is not None else None,
        "embeddings": embeddings.tolist()  # optional: saved for nearest-neighbor checks
    }
    joblib.dump(fallback, fallback_path)
    # Remove old classifier if exists to avoid confusion
    if os.path.exists(classifier_path):
        try:
            os.remove(classifier_path)
            print(f"Removed previous classifier at {classifier_path}")
        except Exception:
            pass
    print(f"Saved fallback classifier -> {fallback_path}")
    print("Add at least one more distinct labeled person (different label) and re-run training.")
    sys.exit(0)
else:
    # Train SVC classifier
    try:
        classifier = SVC(kernel='linear', probability=True)
        classifier.fit(embeddings, integer_labels)
        joblib.dump(classifier, classifier_path)
        print(f"✅ SVC classifier trained and saved -> {classifier_path}")
    except Exception as e:
        # If training unexpectedly fails, save a helpful error file and re-raise
        error_path = os.path.join(MODEL_DIR, 'train_error.txt')
        with open(error_path, 'w') as ef:
            ef.write(str(e))
        print(f"❌ Training failed, wrote error to {error_path}")
        raise
