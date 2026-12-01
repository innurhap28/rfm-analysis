"""H&M 거래 데이터 전처리 및 고객 분석."""

import json
from decimal import Decimal
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd
from matplotlib.image import imread


class DataAnalyzer:
    def __init__(self, data_path):
        self.df = None
        self.data_path = Path(data_path)

    def load_data(self, nrows=None, *, transaction_path=None):
        """거래 행에 고객 및 상품 정보를 연결한다."""
        transactions = pd.read_csv(
            self.data_path / "transactions_train.csv" if transaction_path is None else transaction_path,
            dtype={"customer_id": "string", "article_id": "string"},
            parse_dates=["t_dat"],
            nrows=nrows,
        )
        customers = pd.read_csv(
            self.data_path / "customers.csv",
            usecols=["customer_id", "club_member_status", "age"],
            dtype={"customer_id": "string"},
        )
        articles = pd.read_csv(
            self.data_path / "articles.csv",
            usecols=["article_id", "prod_name", "product_group_name"],
            dtype={"article_id": "string"},
        )
        self.df = transactions.merge(
            customers, on="customer_id", how="left", validate="many_to_one"
        ).merge(articles, on="article_id", how="left", validate="many_to_one")
        return self.df

    def handle_missing_values(
        self, strategy="group_mean", group_col="club_member_status", column="age"
    ):
        """그룹 통계로 결측치를 채우고 통계가 없는 그룹은 전체 통계를 사용한다."""
        statistics = {"group_mean": "mean", "group_median": "median"}
        if strategy not in statistics:
            raise ValueError(f"지원하지 않는 결측치 대치 전략: {strategy}")
        statistic = statistics[strategy]
        values = self.df[column]
        by_group = self.df.groupby(group_col, dropna=False)[column].transform(statistic)
        self.df[column] = values.fillna(by_group).fillna(values.agg(statistic))
        return self.df

    def add_text_features(self, column="prod_name"):
        self.df["word_count"] = self.df[column].str.split().str.len().astype("Int64")
        return self.df

    @staticmethod
    def image_statistics(pixels):
        """이미지 배열 전체의 픽셀 평균과 모집단 표준편차를 계산한다."""
        return np.mean(pixels, dtype=np.float64), np.std(pixels, dtype=np.float64)

    def add_image_features(self, max_images=None, *, cache_path=None):
        """상품별 JPG의 픽셀 통계 두 개를 거래 행에 추가하고 미연결 행은 결측으로 둔다."""
        if self.df is None:
            raise ValueError("이미지 피처를 추가하려면 먼저 load_data()를 호출하세요.")
        if max_images is not None and max_images < 0:
            raise ValueError("max_images는 0 이상이어야 합니다.")

        article_ids = self.df["article_id"]
        image_dir = self.data_path / "images"
        cache_path = None if cache_path is None else Path(cache_path)
        cache = {}
        if cache_path is not None and cache_path.is_file():
            cache = json.loads(cache_path.read_text(encoding="utf-8"))
        cache_changed = False
        features = []
        if image_dir.is_dir():
            # 상품마다 이미지 크기가 다르므로 파일별로 읽고 픽셀은 배열 연산으로 집계한다.
            for article_id in article_ids.dropna().unique():
                if max_images is not None and len(features) >= max_images:
                    break
                path = image_dir / article_id[:3] / f"{article_id}.jpg"
                if not path.is_file():
                    continue
                if cache_path is None:
                    mean, std = self.image_statistics(imread(path))
                else:
                    info = path.stat()
                    signature = [str(path.resolve()), info.st_size, info.st_mtime_ns]
                    entry = cache.get(article_id)
                    if entry is not None and entry[:3] == signature:
                        mean, std = entry[3:]
                    else:
                        mean, std = self.image_statistics(imread(path))
                        cache[article_id] = signature + [float(mean), float(std)]
                        cache_changed = True
                features.append((article_id, mean, std))

        if cache_changed:
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=cache_path.parent, delete=False
            ) as handle:
                try:
                    json.dump(cache, handle, separators=(",", ":"))
                    handle.close()
                    Path(handle.name).replace(cache_path)
                finally:
                    Path(handle.name).unlink(missing_ok=True)

        by_article = pd.DataFrame(
            features, columns=["article_id", "image_mean", "image_std"]
        ).set_index("article_id").astype("float64")
        self.df["image_mean"] = article_ids.map(by_article["image_mean"])
        self.df["image_std"] = article_ids.map(by_article["image_std"])
        return self.df

    def detect_outliers(self, column, threshold=1.5):
        # IQR 기반 이상치 탐지
        q1 = self.df[column].quantile(0.25)
        q3 = self.df[column].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - threshold * iqr
        upper = q3 + threshold * iqr
        return self.df[(self.df[column] < lower) | (self.df[column] > upper)]

    def calculate_rfm(
        self,
        customer_col="customer_id",
        date_col="t_dat",
        amount_col="price",
        *,
        reference_date=None,
        chunksize=None,
    ):
        """현재 거래 데이터 또는 원본 CSV 전체에서 고객별 RFM을 집계한다."""
        columns = (customer_col, date_col, amount_col)
        if chunksize is None:
            if self.df is None:
                raise ValueError("현재 거래 데이터로 RFM을 계산하려면 먼저 load_data()를 호출하세요.")
            totals, precision = self._aggregate_rfm((self.df,), *columns)
        else:
            with pd.read_csv(
                self.data_path / "transactions_train.csv",
                usecols=list(columns),
                dtype={customer_col: "string", amount_col: "string"},
                parse_dates=[date_col],
                chunksize=chunksize,
            ) as batches:
                totals, precision = self._aggregate_rfm(batches, *columns)

        last_purchase = totals.pop("last_purchase")
        latest = last_purchase.max().normalize()
        reference = latest if reference_date is None else pd.Timestamp(reference_date).normalize()
        if reference < latest:
            raise ValueError("분석 기준일은 마지막 거래일보다 빠를 수 없습니다.")

        totals.insert(0, "recency", (reference - last_purchase.dt.normalize()).dt.days)
        for metric, score in (
            ("recency", "r_score"), ("frequency", "f_score"), ("monetary", "m_score")
        ):
            ranks = totals[metric].rank(pct=True, ascending=metric != "recency")
            totals[score] = np.ceil(ranks * 5).astype("int8")
        totals["monetary"] = totals["monetary"].map(lambda units: units / 10**precision)

        recent = totals["r_score"] >= 4
        frequent = totals["f_score"] >= 4
        high_spend = totals["m_score"] >= 4
        totals["segment"] = np.select(
            [recent & frequent & high_spend, frequent, recent & (totals["frequency"] == 1),
             totals["r_score"] <= 2],
            ["VIP", "Loyal", "New", "At Risk"],
            default="Regular",
        )
        totals.attrs["reference_date"] = reference
        return totals

    @staticmethod
    def _aggregate_rfm(batches, customer_col, date_col, amount_col):
        """분할 경계를 넘는 고객의 마지막 거래일, 거래 행 수, 가격 합계를 합친다."""
        totals = None
        precision = 0
        columns = [customer_col, date_col, amount_col]
        for batch in batches:
            valid = batch.loc[:, columns].dropna()
            if valid.empty:
                continue
            # H&M의 t_dat 및 price를 RFM의 거래일과 거래 행 금액으로 대응한다.
            valid.columns = ["customer_id", "order_date", "amount"]
            codes, labels = pd.factorize(valid["amount"].astype("string"))
            amounts = [Decimal(label) for label in labels]
            batch_precision = max(-amount.as_tuple().exponent for amount in amounts)
            if batch_precision > precision:
                if totals is not None:
                    totals["monetary"] *= 10 ** (batch_precision - precision)
                precision = batch_precision

            # 원본 소수 문자열을 공통 배율의 Python 정수로 바꿔 오버플로와 반올림을 피한다.
            scale = 10**precision
            units = np.empty(len(amounts), dtype=object)
            for index, amount in enumerate(amounts):
                numerator, denominator = amount.as_integer_ratio()
                units[index] = numerator * scale // denominator
            valid["amount"] = units[codes]
            partial = valid.groupby("customer_id", sort=False).agg(
                last_purchase=("order_date", "max"),
                frequency=("order_date", "size"),
                monetary=("amount", "sum"),
            )
            if totals is None:
                totals = partial
            else:
                totals = pd.concat([totals, partial]).groupby(level=0, sort=False).agg(
                    last_purchase=("last_purchase", "max"),
                    frequency=("frequency", "sum"),
                    monetary=("monetary", "sum"),
                )
        if totals is None or totals.empty:
            raise ValueError("RFM 계산에 사용할 유효 거래가 없습니다.")
        totals.index.name = customer_col
        return totals, precision
