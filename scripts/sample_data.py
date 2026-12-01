"""전체 거래 CSV에서 재현 가능한 균등 무작위 표본을 추출한다."""

from pathlib import Path

import numpy as np
import pandas as pd


def sample_transactions(source, *, size=10_000, seed=42, chunksize=500_000):
    """각 거래 행에 난수 키를 한 번 부여하고 가장 작은 키의 행만 유지한다."""
    rng = np.random.default_rng(seed)
    selected = None
    with pd.read_csv(
        source,
        dtype={"customer_id": "string", "article_id": "string", "price": "string"},
        chunksize=chunksize,
    ) as chunks:
        for chunk in chunks:
            chunk["_sample_key"] = rng.bit_generator.random_raw(len(chunk))
            candidates = chunk.nsmallest(size, "_sample_key")
            if selected is None:
                selected = candidates
            else:
                selected = pd.concat([selected, candidates]).nsmallest(size, "_sample_key")
    if selected is None or len(selected) != size:
        raise ValueError(f"표본 추출에 필요한 거래 행이 {size:,}개보다 적습니다.")
    return selected.sort_index().drop(columns="_sample_key")


if __name__ == "__main__":
    data_dir = Path(__file__).resolve().parents[1] / "data"
    output = data_dir / "processed" / "transactions_sample.csv"
    sample = sample_transactions(data_dir / "raw" / "transactions_train.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    sample.to_csv(output, index=False)
    print(f"{len(sample):,} rows (seed=42) → {output.relative_to(data_dir.parent)}")
