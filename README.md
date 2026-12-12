# 쇼핑몰 단골 고객 찾기 (RFM 분석)

## 프로젝트 개요

이커머스 데이터를 바탕으로 자주 오고 많이 사는 고객이 누구인지 찾는 데이터 분석 프로젝트입니다.

- 상품명(텍스트), 가격(수치), 카테고리(범주), 날짜, 상품 이미지(배열)를 하나의 분석 흐름으로 처리합니다.
- 분석 로직은 `DataAnalyzer` 클래스(`src/pipeline.py`)로 모듈화합니다.
- 결측치·이상치 처리, 이미지·텍스트 피처 생성, 통계 분석, 시각화 후 RFM 기법으로 고객을 5개 세그먼트(VIP, Loyal, At Risk, New, Churned)로 나눕니다.
- 세그먼트 결과를 근거로 비즈니스 전략을 제안합니다.

## 프로젝트 구조

```
.
├── src/
│   └── pipeline.py              # DataAnalyzer 클래스: 로드, 전처리, 피처 생성, 요약 통계, RFM 계산
├── notebooks/
│   └── analysis_report.ipynb    # DataAnalyzer를 사용한 분석 과정, 시각화, 해석
├── data/                        # 저장소에 포함되지 않음. scripts/prepare_data.py가 생성
│   ├── raw/                     # Kaggle 원본 CSV
│   ├── transactions.csv         # 고객별 구매 기록
│   ├── articles.csv             # 상품 정보 (상품명, 카테고리 등)
│   └── images/                  # 상품 이미지 (<article_id>.jpg)
├── scripts/
│   └── prepare_data.py          # Kaggle에서 원본을 받아 data/ 서브셋을 만드는 스크립트
├── requirements.txt             # 설치할 패키지 목록
└── README.md
```

### DataAnalyzer 주요 메서드

| 메서드 | 역할 | 주요 인자 |
|---|---|---|
| `load_data()` | 거래와 상품 정보를 `article_id`로 합쳐 `self.df`에, 상품 이미지를 `self.images`(상품 수, 높이, 너비, 3) 배열에 불러옴 | `image_step`: 이미지를 `arr[::step, ::step]`으로 줄이는 간격 (기본 10) |
| `handle_missing_values()` | 원본이 빈칸 대신 넣은 값(`-1`, `"Unknown"`)을 결측치로 바꾸고, 그룹별 통계로 채운 뒤 열별 처리 전후 결측치 수를 반환 | `columns`: 채울 열, `group_col`: 그룹 기준 열, `strategy`: `"mode"`/`"mean"`/`"median"`, `missing_markers`: 결측치로 볼 값 |
| `detect_outliers()` | IQR 방식으로 이상치 행을 찾아 반환하고, 선택한 방식으로 처리 | `column`: 대상 열, `threshold`: IQR 배수 (기본 1.5), `action`: `"clip"`(경계값으로 맞춤)/`"remove"`(제거)/`None`(찾기만) |
| `add_image_features()` | 이미지 배열에서 상품별 밝기 평균(`image_mean`)과 표준편차(`image_std`)를 반복문 없이 계산해 열로 추가 | |
| `add_text_features()` | 문자열 열의 글자 수를 `{column}_length` 열로 추가 | `column`: 대상 열 (기본 `prod_name`) |
| `summary_statistics()` | 평균, 중앙값, 표준편차, 사분위수(Q1, Q3)와 상관행렬 계산 | `columns`: 대상 열, `group_col`: 주면 그룹별 평균으로 줄인 뒤 계산 (예: 상품 단위), `method`: 상관계수 종류 |
| `calculate_rfm()` | 고객별 Recency(기준일 − 마지막 구매일), Frequency(구매한 날짜 수), Monetary(총 구매액)와 1~n점 점수를 계산해 `self.rfm`에 저장 | `customer_col`, `date_col`, `amount_col`: 고객·날짜·금액 열, `n_scores`: 점수 단계 수 (기본 4), `reference_date`: 기준일 (기본 마지막 거래일) |
| `segment_customers()` | RFM 점수로 고객을 VIP, Loyal, At Risk, New, Churned로 나눠 `self.rfm["segment"]`에 저장하고 세그먼트별 요약표 반환 | `high_score`: 이 점수 이상을 "높다"로 봄 (기본 3) |

## 데이터 설명

- 출처: Kaggle [H&M Personalized Fashion Recommendations](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations)
- 이용 조건: CC-BY·MIT 같은 공개 라이선스가 아니라 [Kaggle 대회 규칙](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/rules)을 따릅니다. 데이터는 비상업적 목적과 학술 연구·교육에만 쓸 수 있고, 대회에 참가하지 않은 사람과 공유할 수 없습니다.
- 그래서 이 저장소에는 데이터 파일(CSV, 이미지)이 들어 있지 않습니다. 각자 Kaggle에서 규칙에 동의한 뒤 [데이터 받기](#데이터-받기) 절차로 받아야 합니다.
- 규모: 원본 중 일부만 사용합니다.
  - 기간: 2020-03-23 ~ 2020-09-22 (원본의 마지막 6개월)
  - 상품: 해당 기간 판매량 상위 상품 중 이미지가 있는 200개
  - 고객: 이 상품을 산 고객 중 무작위 5,000명 (seed 42)
  - 결과: 거래 12,872행, 상품 200개, 이미지 200장. 거래와 상품을 `article_id`로 합치면 29열입니다.

### 주요 컬럼

| 컬럼 | 파일 | 유형 | 설명 |
|---|---|---|---|
| `customer_id` | transactions | 범주 | 고객 ID (익명화된 해시값) |
| `t_dat` | transactions | 날짜 | 구매일 |
| `article_id` | 둘 다 | 범주 | 상품 ID. 두 파일과 이미지 파일명을 잇는 키 |
| `price` | transactions | 수치 | 구매 가격. 실제 통화가 아닌 원본 제공자가 정규화한 값 |
| `sales_channel_id` | transactions | 범주 | 판매 채널 (1, 2) |
| `prod_name` | articles | 텍스트 | 상품명 |
| `product_group_name` 등 | articles | 범주 | 상품군, 유형, 색상, 부서 등 상품 분류 |
| `detail_desc` | articles | 텍스트 | 상품 설명 |
| `images/<article_id>.jpg` | images | 이미지 | 상품 사진 (1750×1166 RGB) |

거래 데이터에는 주문 번호가 없고, 한 행이 상품 1개 구매를 뜻합니다.

## 실행 환경

- Python 3.9 이상 (Python 3.9.6에서 확인). `requirements.txt`에 고정한 NumPy·Pandas 버전이 3.9 이상을 요구합니다.
- 분석 라이브러리: NumPy, Pandas, Matplotlib, Seaborn
- Jupyter Notebook
- Kaggle API (`kaggle` 패키지): 데이터를 받을 때만 사용
- 설치할 패키지와 버전은 `requirements.txt`에 정리되어 있습니다.

과제 제약에 따라 OpenCV, Pillow, Scikit-learn, NLTK, 자동 EDA 도구는 사용하지 않습니다.

## 실행 방법

프로젝트 폴더에서 가상환경을 만들고 패키지를 설치합니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 데이터 받기

분석 전에 한 번 데이터를 받아야 합니다.

1. Kaggle에 로그인해 [대회 규칙 페이지](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/rules)에서 규칙에 동의합니다.
2. Kaggle **Settings → API → Create New Token**으로 받은 `kaggle.json`을 `~/.kaggle/`에 둡니다.
   ```bash
   mkdir -p ~/.kaggle
   mv ~/Downloads/kaggle.json ~/.kaggle/
   chmod 600 ~/.kaggle/kaggle.json
   ```
3. 가상환경을 켠 상태에서 스크립트를 실행합니다.
   ```bash
   python scripts/prepare_data.py
   ```
   - 원본 CSV(압축 약 600MB, 해제 후 약 3.5GB)를 `data/raw/`에 받습니다.
   - 같은 서브셋(거래 12,872행, 상품 200개, 이미지 200장)을 `data/`에 만듭니다.
   - 몇 분 정도 걸립니다. 이미 받은 파일은 다시 받지 않습니다.

### 분석 실행

Jupyter를 실행한 뒤 `notebooks/analysis_report.ipynb`를 열고, 메뉴의 **Run → Run All Cells**로 처음부터 끝까지 실행합니다. 셀이 앞 단계 결과를 이어서 쓰므로 순서대로 실행해야 합니다.

```bash
jupyter notebook
```

## 분석 결과

### RFM 세그먼트

- R: 기준일(2020-09-22) − 마지막 구매일. F: 구매한 날짜 수 (주문 번호가 없어 같은 날 구매는 1회로 봄). M: 총 구매액.
- 점수: R·M은 4분위로 1~4점. F는 고객의 65.7%가 1일 구매라 분위수 경계가 겹쳐, 구매일 수를 그대로 점수로 씀 (4일 이상 = 4점).
- 분류 규칙: 위에서부터 적용해 모든 고객이 한 그룹에만 속합니다. "높음" = 3점 이상.
  1. VIP: R·F·M 모두 높음
  2. Loyal: R 높음, 2일 이상 구매
  3. At Risk: R 낮음, 2일 이상 구매
  4. New: R 높음, 1일 구매
  5. Churned: R 낮음, 1일 구매

| 세그먼트 | 고객 수 (비율) | 평균 구매금액 | 매출 비중 | 특징 |
|---|---|---|---|---|
| VIP | 520 (10.4%) | 0.139 | 26.4% | 최근 평균 40일 전 구매, 평균 3.8일 구매 |
| Loyal | 666 (13.3%) | 0.065 | 15.8% | 최근에도 재구매, 대부분 2일 구매 |
| At Risk | 531 (10.6%) | 0.090 | 17.4% | 재구매 고객이지만 마지막 구매가 평균 116일 전 |
| New | 1,320 (26.4%) | 0.031 | 15.1% | 최근(평균 50일 전) 한 번 구매 |
| Churned | 1,963 (39.3%) | 0.035 | 25.2% | 오래전(평균 132일 전) 한 번 구매 후 방문 없음 |

구매금액은 원본 제공자가 정규화한 가격의 합이라 실제 통화 단위가 아닙니다.

### 멀티모달 피처

- 이미지와 상품명을 숫자로 바꿔 가격과 함께 통계·상관 분석에 씁니다. 상품마다 하나인 값이라 상품 200개 기준으로 계산합니다.
- 피처: `image_mean`(사진 전체 밝기, 0~255), `image_std`(사진 안 밝기 차이), `prod_name_length`(상품명 글자 수)
- 결과:
  - `image_mean`은 실제 옷 색을 반영합니다. 원본 색 명도 분류가 Dark인 상품은 평균 179.0, Light인 상품은 222.3입니다.
  - `image_mean`과 `image_std`의 상관계수는 −0.893입니다. 흰 배경 사진이라 옷이 어두울수록 사진은 어둡고 대비는 커집니다. 두 피처는 사실상 같은 정보(옷의 어둡기)입니다.
  - 가격과의 상관은 약합니다. `prod_name_length` 0.272, `image_mean` −0.165로, 이미지 밝기나 상품명 길이로 가격을 설명하기 어렵습니다.
- 한계: 옷의 밝기만 나타내는 단순한 피처라 무늬·모양·종류는 반영하지 못합니다. RFM 세그먼트 분류에는 쓰지 않았습니다.

## 비즈니스 인사이트

근거의 수치와 그래프는 모두 `notebooks/analysis_report.ipynb`의 실행 결과입니다.

### 인사이트 1. 고객 10%의 VIP가 매출의 4분의 1을 만든다

- (근거) VIP 520명(고객의 10.4%)이 매출의 26.4%를 차지합니다. VIP의 1인당 평균 구매액(0.139)은 Churned(0.035)의 약 4배입니다. VIP와 Loyal을 합치면 고객 23.7%가 매출 42.2%를 냅니다. (노트북 "고객 세그먼트 분류"의 요약표, 세그먼트별 고객 수·매출 비중 막대그래프)
- (실행) **VIP 520명 대상** → 신상품 먼저 안내, 무료 배송 같은 전용 혜택으로 방문 주기를 유지합니다. → 매출의 26.4%를 내는 그룹이 At Risk로 내려가는 것을 막습니다.
- (검증) 이 분석은 판매량 상위 상품 200개와 6개월 거래만 포함합니다. VIP가 다른 상품에도 많이 쓰는지, 혹은 이 200개 상품에만 집중된 고객인지 확인하려면 전체 상품의 구매 데이터가 필요합니다.

### 인사이트 2. At Risk는 구매액이 높은데 넉 달 가까이 오지 않았다

- (근거) At Risk 531명(10.6%)은 1인당 평균 구매액이 0.090으로 VIP 다음으로 높습니다(Loyal 0.065의 약 1.4배). 그런데 마지막 구매가 평균 115.6일 전입니다. 이 그룹이 매출의 17.4%를 차지합니다. (노트북 세그먼트 요약표)
- (실행) **At Risk 531명 대상** → 과거에 산 상품군을 바탕으로 다음 시즌 신상품을 개인화해 안내하고, 재방문 혜택을 제공합니다. → 이미 두 번 이상 산 고객을 이탈 전에 다시 데려와 매출 17.4%를 유지합니다.
- (검증) 월별 매출이 6월 58.4에서 8월 35.2로 줄었고, 수영복 거래는 6월 927건에서 8월 336건으로 줄었습니다(노트북 라인차트와 상품군별 월 거래 수 표). 따라서 At Risk 중 일부는 이탈한 것이 아니라 여름 상품을 사고 시즌이 끝나 쉬는 고객일 수 있습니다. 가을·겨울 시즌의 구매 데이터로 실제 재방문 여부를 확인해야 합니다.

### 인사이트 3. 한 번만 산 고객이 65.7%, 두 번째 구매가 핵심이다

- (근거) 고객 5,000명 중 3,283명(65.7%)이 하루만 구매했습니다(노트북 "RFM 계산"). 그중 최근에 구매한 New가 1,320명(26.4%)입니다. 재구매한 Loyal의 1인당 평균 구매액(0.065)은 New(0.031)의 약 2.1배입니다. (노트북 세그먼트 요약표)
- (실행) **New 1,320명 대상** → 첫 구매 상품과 어울리는 상품을 추천하고, 정해진 기간 안에 두 번째로 구매하면 혜택을 줍니다. → New가 Churned로 넘어가기 전에 Loyal로 전환시켜, 1인당 구매액이 약 2배인 그룹으로 옮깁니다.
- (검증) Loyal과 New의 구매액 차이는 관찰된 차이일 뿐, 두 번째 구매가 구매액을 2배로 만든다는 인과관계는 아닙니다. 원래 많이 사는 고객이 재구매도 했을 수 있습니다. 또 이 데이터는 2020-03-23 이후만 포함해서, New가 정말 신규 고객인지 알려면 그 이전 구매 이력이 필요합니다.

## 검증 방법

| 확인&nbsp;항목 | 확인 방법 | 결과 |
|---|---|---|
| 결측치&nbsp;처리 | 처리 전후 결측치 개수 비교 | 숨은 결측치(`-1`, `"Unknown"`) 6개 열 216행 → 0행 |
| 이상치&nbsp;처리 | IQR 기준 이상치 개수 출력<br>처리 전후 박스플롯 비교<br>처리 전 가격으로 세그먼트 다시 계산 | `price` 이상치 476행(3.7%)을 위쪽 경계 0.0432로 맞춤<br>처리 후 이상치 0행, 행 수 그대로<br>세그먼트가 바뀐 고객 0명 |
| 사진·상품명&nbsp;수치화 | 사진 밝기(`image_mean`), 밝기 차이(`image_std`), 상품명 글자 수(`prod_name_length`) 열이 추가됐는지 확인<br>사진 밝기를 원본의 색 분류(Dark/Light)와 비교 | 3개 열 추가, 빈 값 0개<br>Dark 상품 평균 밝기 179.0, Light 상품 222.3으로 실제 옷 색과 같은 방향 |
| 시각화&nbsp;6종 | 노트북의 그래프마다 제목·축 이름 확인 | 히스토그램, 박스플롯, 막대그래프, 히트맵, 산점도, 라인차트 모두 제목·축 이름 있음 |
| RFM&nbsp;계산 | 결과 행 수와 고객 수 비교<br>Recency 범위 확인<br>고객 2명의 값을 원본 거래에서 직접 계산해 비교 | 5,000행 = 고객 5,000명<br>Recency 0~183일 (음수 없음)<br>2명 모두 R·F·M 값 일치 |
| 세그먼트&nbsp;분류 | 그룹 수 확인<br>모든 고객이 한 그룹에만 속하는지 확인 | 5개 그룹<br>고객 5,000명이 빠짐없이 한 그룹에만 속하고, 각 그룹이 분류 규칙과 일치 |
