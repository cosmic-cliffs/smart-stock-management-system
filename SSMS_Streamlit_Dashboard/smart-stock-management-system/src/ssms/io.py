"""CSV loading and output helpers."""
from pathlib import Path
import pandas as pd

def load_csv(path: str | Path, required_columns: set[str] | None = None) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if required_columns:
        missing = required_columns - set(frame.columns)
        if missing:
            raise ValueError(f"{path} is missing columns: {sorted(missing)}")
    return frame

def save_csv(frame: pd.DataFrame, path: str | Path) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(destination, index=False)
    return destination
