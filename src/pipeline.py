"""거래·상품·이미지 데이터를 불러와 전처리, 피처 생성, 통계, RFM 계산을 수행하는 DataAnalyzer 클래스."""

from pathlib import Path

import matplotlib.image as mpimg
import numpy as np
import pandas as pd

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class DataAnalyzer:
    def __init__(self, data_dir=DEFAULT_DATA_DIR):
        self.data_dir = Path(data_dir)
        self.df = None  # 거래 1행 = 상품 1개 구매. 상품 정보가 article_id로 붙어 있다.
        self.images = None  # (상품 수, 높이, 너비, 3) uint8 배열
        self.image_ids = None  # self.images의 각 이미지에 해당하는 article_id
        self.rfm = None  # 고객 1행 = 고객 1명. calculate_rfm()이 채운다.

    def load_data(self, image_step=10):
        """거래와 상품 정보를 합쳐 self.df에, 상품 이미지를 self.images에 불러온다.

        image_step: 이미지를 arr[::step, ::step]으로 줄이는 간격. 원본(1750x1166) 200장은 약 1.2GB라 줄여서 쓴다.
        """
        transactions = pd.read_csv(self.data_dir / "transactions.csv", dtype={"article_id": str})
        articles = pd.read_csv(self.data_dir / "articles.csv", dtype={"article_id": str})
        self.df = transactions.merge(articles, on="article_id", how="left", validate="many_to_one")
        self.df["t_dat"] = pd.to_datetime(self.df["t_dat"])

        self.image_ids = articles["article_id"].to_numpy()
        images = [mpimg.imread(self.data_dir / "images" / f"{article_id}.jpg")[::image_step, ::image_step]
                  for article_id in self.image_ids]
        # 원본 중 너비가 1픽셀 다른 이미지가 있어, 가장 작은 크기에 맞춰 잘라야 한 배열로 쌓을 수 있다.
        height = min(image.shape[0] for image in images)
        width = min(image.shape[1] for image in images)
        self.images = np.stack([image[:height, :width] for image in images])
        return self.df

    def handle_missing_values(self, columns, group_col, strategy="mode", missing_markers=("Unknown", -1)):
        """columns의 결측치를 group_col 그룹별 통계(strategy)로 채우고, 열별 처리 전후 결측치 수를 반환한다.

        columns: 채울 열 목록
        group_col: 그룹 기준 열. 같은 그룹 안의 값으로 채운다.
        strategy: "mode"(최빈값, 범주 열), "mean"/"median"(수치 열)
        missing_markers: 원본이 빈칸 대신 넣어 둔 값. 결측치(NaN)로 바꾼 뒤 채운다.
        """
        group_stat = {
            "mode": lambda values: values.mode().iloc[0] if values.notna().any() else np.nan,
            "mean": "mean",
            "median": "median",
        }[strategy]

        counts = {}
        for col in columns:
            original_dtype = self.df[col].dtype
            values = self.df[col].mask(self.df[col].isin(missing_markers))
            before = values.isna().sum()

            filled = values.fillna(values.groupby(self.df[group_col]).transform(group_stat))
            # -1을 NaN으로 바꾸면 정수 열이 실수가 되므로, 모두 채워졌으면 원래 자료형으로 되돌린다.
            if filled.notna().all():
                filled = filled.astype(original_dtype)
            self.df[col] = filled
            counts[col] = {"before": before, "after": filled.isna().sum()}
        return pd.DataFrame(counts).T

    def detect_outliers(self, column, threshold=1.5, action="clip"):
        """IQR 방식으로 column의 이상치 행을 찾아 반환하고, action에 따라 self.df를 처리한다.

        threshold: 경계 = Q1 - threshold*IQR, Q3 + threshold*IQR
        action: "clip"(경계값으로 맞춤, 행 수 유지), "remove"(이상치 행 제거), None(찾기만 함)
        """
        q1 = self.df[column].quantile(0.25)
        q3 = self.df[column].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - threshold * iqr
        upper = q3 + threshold * iqr
        outliers = self.df[(self.df[column] < lower) | (self.df[column] > upper)]

        if action == "clip":
            self.df[column] = self.df[column].clip(lower, upper)
        elif action == "remove":
            self.df = self.df.drop(outliers.index).reset_index(drop=True)
        elif action is not None:
            raise ValueError(f"알 수 없는 action: {action}")
        return outliers

    def add_image_features(self):
        """상품 이미지의 밝기 평균(image_mean)과 표준편차(image_std)를 계산해 self.df에 열로 추가한다.

        (상품 수, 높이, 너비, 3) 배열에서 상품 축만 남기고 나머지 축으로 한 번에 계산한다. (반복문 없음)
        """
        features = pd.DataFrame({
            "image_mean": self.images.mean(axis=(1, 2, 3)),
            "image_std": self.images.std(axis=(1, 2, 3)),
        }, index=self.image_ids)
        self.df = self.df.join(features, on="article_id")
        return features

    def add_text_features(self, column="prod_name"):
        """column 문자열의 글자 수를 {column}_length 열로 추가한다."""
        self.df[f"{column}_length"] = self.df[column].str.len()
        return self.df[f"{column}_length"]

    def summary_statistics(self, columns, group_col=None, method="pearson"):
        """columns의 요약 통계(평균, 중앙값, 표준편차, 사분위수)와 상관행렬을 반환한다.

        group_col: 주면 그룹별 평균으로 먼저 줄인 뒤 계산한다.
            예) 이미지·텍스트 피처는 상품마다 하나인 값이라, 거래 단위로 계산하면 많이 팔린 상품이 중복으로 세어진다.
        method: 상관계수 종류 ("pearson", "spearman")
        """
        data = self.df[columns] if group_col is None else self.df.groupby(group_col)[columns].mean()
        stats = pd.DataFrame({
            "mean": data.mean(),
            "median": data.median(),
            "std": data.std(),
            "q1": data.quantile(0.25),
            "q3": data.quantile(0.75),
        })
        return stats, data.corr(method=method)

    def calculate_rfm(self, customer_col, date_col, amount_col, n_scores=4, reference_date=None):
        """고객별 Recency, Frequency, Monetary 값과 1~n_scores 점수를 계산해 self.rfm에 저장하고 반환한다.

        recency: 기준일 - 마지막 구매일 (일). 작을수록 최근
        frequency: 구매한 날짜 수. 주문 번호가 없어 같은 날 구매는 한 번의 방문으로 본다.
        monetary: 총 구매액
        reference_date: Recency 기준일. 없으면 데이터의 마지막 거래일
        """
        if reference_date is None:
            reference_date = self.df[date_col].max()
        customers = self.df.groupby(customer_col)
        rfm = pd.DataFrame({
            "recency": (pd.Timestamp(reference_date) - customers[date_col].max()).dt.days,
            "frequency": customers[date_col].nunique(),
            "monetary": customers[amount_col].sum(),
        })

        scores = list(range(1, n_scores + 1))
        # R은 최근(작은 값)일수록 높은 점수가 되도록 점수를 뒤집는다.
        rfm["R_score"] = pd.qcut(rfm["recency"], n_scores, labels=scores[::-1]).astype(int)
        # F는 구매일 수가 1~2일에 몰려 분위수 경계가 겹치므로, 구매일 수를 그대로 쓰고 n_scores에서 자른다.
        rfm["F_score"] = rfm["frequency"].clip(upper=n_scores)
        rfm["M_score"] = pd.qcut(rfm["monetary"], n_scores, labels=scores).astype(int)
        self.rfm = rfm
        return rfm

    def segment_customers(self, high_score=3):
        """RFM 점수로 고객을 5개 세그먼트로 나눠 self.rfm["segment"]에 저장하고, 세그먼트별 요약표를 반환한다.

        high_score: 이 점수 이상이면 "높다"고 본다. 규칙은 위에서부터 적용되어 모든 고객이 한 그룹에만 속한다.
            VIP     : R, F, M 모두 높음 (최근에 자주, 많이 구매)
            Loyal   : R 높음, 2일 이상 구매 (최근에도 재구매)
            At Risk : R 낮음, 2일 이상 구매 (재구매 고객이었지만 최근 방문 없음)
            New     : R 높음, 1일 구매 (최근 한 번 구매)
            Churned : R 낮음, 1일 구매 (오래전 한 번 구매 후 방문 없음)
        """
        rfm = self.rfm
        recent = rfm["R_score"] >= high_score
        repeat = rfm["frequency"] >= 2
        vip = recent & (rfm["F_score"] >= high_score) & (rfm["M_score"] >= high_score)
        rfm["segment"] = np.select(
            [vip, recent & repeat, ~recent & repeat, recent],
            ["VIP", "Loyal", "At Risk", "New"],
            default="Churned",
        )

        summary = rfm.groupby("segment").agg(
            customers=("recency", "size"),
            avg_recency=("recency", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean"),
            total_monetary=("monetary", "sum"),
        )
        summary["customer_share"] = summary["customers"] / summary["customers"].sum()
        summary["revenue_share"] = summary["total_monetary"] / summary["total_monetary"].sum()
        return summary.drop(columns="total_monetary").loc[["VIP", "Loyal", "At Risk", "New", "Churned"]]
