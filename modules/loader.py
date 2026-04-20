from pathlib import Path
import io
import pandas as pd


def load_file(uploaded_file) -> pd.DataFrame:
    ext = Path(uploaded_file.name).suffix.lower()
    if ext == ".csv":
        try:
            return pd.read_csv(uploaded_file, encoding="utf-8")
        except UnicodeDecodeError:
            uploaded_file.seek(0)
            return pd.read_csv(uploaded_file, encoding="latin-1")
    elif ext in (".xlsx", ".xlsm"):
        return pd.read_excel(uploaded_file, engine="openpyxl")
    elif ext == ".xls":
        return pd.read_excel(uploaded_file, engine="xlrd")
    else:
        raise ValueError(f"Unsupported file format: {ext}")


def detect_and_parse_datetimes(df: pd.DataFrame, threshold: float = 0.8) -> pd.DataFrame:
    df = df.copy()
    for col in df.select_dtypes(include=["object"]).columns:
        sample = df[col].dropna().head(200)
        if len(sample) == 0:
            continue
        try:
            parsed = pd.to_datetime(sample, errors="coerce", utc=True)
            parse_rate = parsed.notna().mean()
            if parse_rate >= threshold:
                df[col] = pd.to_datetime(df[col], errors="coerce", utc=True)
        except Exception:
            pass
    return df


def classify_columns(df: pd.DataFrame) -> dict:
    numeric, categorical, datetime_cols = [], [], []
    n = len(df)

    for col in df.columns:
        dtype = df[col].dtype
        if pd.api.types.is_datetime64_any_dtype(dtype) or isinstance(dtype, pd.DatetimeTZDtype):
            datetime_cols.append(col)
        elif pd.api.types.is_numeric_dtype(dtype):
            numeric.append(col)
        else:
            categorical.append(col)

    return {"numeric": numeric, "categorical": categorical, "datetime": datetime_cols}
