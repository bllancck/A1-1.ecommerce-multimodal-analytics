"""H&M Kaggle 대회 데이터를 내려받아 과제용 서브셋(거래, 상품, 이미지)을 data/에 만든다.

대회 규칙상 데이터를 재배포할 수 없어 data/는 저장소에 올리지 않는다. 대신 이 스크립트로 각자 받는다.
원본(data/raw/)은 거래 약 3,200만 행, 이미지 10만 장 이상이라 그대로 분석하기에 너무 크다.
최근 6개월 동안 많이 팔린 상품 중 이미지가 있는 상품만 고르고, 그 상품을 산 고객 일부의 거래만 남긴다.

실행 전 준비: Kaggle 대회 규칙 동의, ~/.kaggle/kaggle.json
실행: python scripts/prepare_data.py
"""

import zipfile
from pathlib import Path

import pandas as pd
from kaggle.api.kaggle_api_extended import KaggleApi
from requests.exceptions import HTTPError

COMPETITION = "h-and-m-personalized-fashion-recommendations"
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RAW_DIR = DATA_DIR / "raw"
IMAGE_DIR = DATA_DIR / "images"

START_DATE = "2020-03-23"  # 원본 마지막 거래일(2020-09-22) 기준 최근 6개월
N_ARTICLES = 200
N_CUSTOMERS = 5000
SEED = 42


def download_raw_csvs(api):
    """원본 CSV가 없으면 받는다. Kaggle은 zip 파일을 .csv 이름으로 저장하므로 풀어서 바꿔 둔다."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for name in ["articles.csv", "transactions_train.csv"]:
        path = RAW_DIR / name
        if not path.exists():
            api.competition_download_file(COMPETITION, name, path=RAW_DIR)
        if zipfile.is_zipfile(path):
            zip_path = path.rename(path.with_suffix(".zip"))
            with zipfile.ZipFile(zip_path) as archive:
                archive.extract(name, RAW_DIR)  # 3.5GB 파일도 메모리에 다 올리지 않고 디스크로 바로 푼다.
            zip_path.unlink()


def load_recent_transactions():
    # 원본 전체를 한 번에 읽으면 메모리가 부족하므로 나눠 읽으면서 기간을 거른다.
    chunks = pd.read_csv(RAW_DIR / "transactions_train.csv", dtype={"article_id": str}, chunksize=2_000_000)
    return pd.concat(chunk[chunk["t_dat"] >= START_DATE] for chunk in chunks)


def download_top_images(api, ranked_article_ids):
    """판매량 순서대로 이미지를 받아, 이미지가 있는 상품 N_ARTICLES개의 ID를 반환한다."""
    IMAGE_DIR.mkdir(exist_ok=True)

    selected = []
    for article_id in ranked_article_ids:
        if not (IMAGE_DIR / f"{article_id}.jpg").exists():
            try:
                api.competition_download_file(
                    COMPETITION, f"images/{article_id[:3]}/{article_id}.jpg", path=IMAGE_DIR, quiet=True
                )
            except HTTPError:  # 원본에 이미지가 없는 상품은 건너뛴다.
                continue
        selected.append(article_id)
        if len(selected) == N_ARTICLES:
            return selected
    raise RuntimeError(f"이미지가 있는 상품이 {N_ARTICLES}개보다 적습니다: {len(selected)}개")


def main():
    api = KaggleApi()
    api.authenticate()
    download_raw_csvs(api)

    transactions = load_recent_transactions()
    ranked = transactions["article_id"].value_counts().index
    article_ids = download_top_images(api, ranked)

    transactions = transactions[transactions["article_id"].isin(article_ids)]
    customers = transactions["customer_id"].drop_duplicates().sample(n=N_CUSTOMERS, random_state=SEED)
    transactions = transactions[transactions["customer_id"].isin(customers)]
    transactions.to_csv(DATA_DIR / "transactions.csv", index=False)

    articles = pd.read_csv(RAW_DIR / "articles.csv", dtype={"article_id": str})
    articles = articles[articles["article_id"].isin(article_ids)]
    articles.to_csv(DATA_DIR / "articles.csv", index=False)

    print(f"transactions.csv: {len(transactions)}행, 고객 {transactions['customer_id'].nunique()}명")
    print(f"articles.csv: {len(articles)}행, 이미지 {len(article_ids)}장")


if __name__ == "__main__":
    main()
