import pandas as pd
import unicodedata


def _canonical(col_name: str) -> str:
    base = unicodedata.normalize("NFKD", str(col_name))
    base = base.encode("ascii", "ignore").decode("ascii")
    for ch in [" ", ".", "-", "_", "/", "\\"]:
        base = base.replace(ch, "")
    return base.lower().strip()


def read_company_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, sep="|", encoding="latin1", dtype=str)
    if "Unnamed: 19" in df.columns:
        df = df.drop(columns=["Unnamed: 19"])

    canonical_aliases = {
        "item_code": {"itemcode", "codart", "codarticulo", "codigo"},
        "description": {"description", "descripcion"},
        "brand": {"brand", "marca"},
        "unit": {"unit", "um", "unidad"},
        "transit": {"transit", "stktransito", "transito"},
        "stock": {"stock"},
        "cost_final": {"costfinal", "costofinal"},
        "price_sale": {"pricesale", "preciovta", "precioventa"},
        "per3": {"perant3", "per3"},
        "per2": {"perant2", "per2"},
        "per1": {"perant1", "per1"},
        "last": {"ultper", "ultimoper", "last"},
        "vta_media": {"vtamedia", "promedio"},
    }

    rename_map = {}
    for original in df.columns:
        key = _canonical(original)
        for target, candidates in canonical_aliases.items():
            if key in candidates:
                rename_map[original] = target
                break

    df = df.rename(columns=rename_map)

    required = list(canonical_aliases.keys())
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Faltan columnas requeridas: {', '.join(missing)}")

    num_cols = ["transit", "stock", "cost_final", "price_sale", "per3", "per2", "per1", "last", "vta_media"]
    for c in num_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0)

    df["item_code"] = df["item_code"].astype(str).str.strip()
    return df
