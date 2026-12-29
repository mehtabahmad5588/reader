"""Downloads and loads the OCR models once, so the first real request is not slow.

    python -m tools.warmup
"""
from app.config import Settings
from app.engine import PROFILES, PaddleOcrEngine

if __name__ == "__main__":
    engine = PaddleOcrEngine(Settings(api_key="warmup-warmup-warmup-warmup-1234"))
    for name, profile in PROFILES.items():
        print(f"loading {name}: {profile.detection_model} + {profile.recognition_model}")
    engine.warm_up()
    print("ready:", ", ".join(engine.loaded_profiles()))