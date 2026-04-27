from pathlib import Path


def load_dataset(dataset_path: str) -> list[str]:
    path = Path(dataset_path)
    if not path.exists():
        raise ValueError(f"invalid dataset path: {dataset_path}")
    return [str(item) for item in path.iterdir()]


def main() -> None:
    config = {"data": "./missing-dataset"}
    load_dataset(config["data"])
