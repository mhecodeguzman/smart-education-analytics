from app.config import RAW_DATA_PATH, CLEAN_DATA_PATH, MODEL_PATH
from scripts.generate_data import generate_data
from scripts.process_data import process_data
from scripts.train_model import train_model


def main():
    print("[1/3] Generating synthetic Batangas City education data...")
    generate_data(RAW_DATA_PATH)
    print(f"Saved raw data to: {RAW_DATA_PATH}")

    print("[2/3] Cleaning data and loading into SQLite...")
    process_data(RAW_DATA_PATH, CLEAN_DATA_PATH)
    print(f"Saved clean data to: {CLEAN_DATA_PATH}")

    print("[3/3] Training student risk prediction model...")
    metrics = train_model(CLEAN_DATA_PATH, MODEL_PATH)
    print(f"Saved model to: {MODEL_PATH}")
    print(f"Model accuracy: {metrics['accuracy']:.4f}")
    print("Pipeline completed successfully.")


if __name__ == "__main__":
    main()
