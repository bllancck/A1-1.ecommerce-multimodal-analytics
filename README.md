# 쇼핑몰 단골 고객 찾기 (RFM 분석)

## 프로젝트 개요

이커머스 데이터를 바탕으로 자주 오고 많이 사는 고객이 누구인지 찾는 데이터 분석 프로젝트입니다.

- 상품명(텍스트), 가격(수치), 카테고리(범주), 날짜, 상품 이미지(배열)를 하나의 분석 흐름으로 처리합니다.
- 결측치·이상치 처리 → 이미지·텍스트 피처 생성 → 통계 분석·시각화 → RFM 기법으로 고객을 5개 세그먼트로 분류하는 순서로 진행합니다.
- 세그먼트 결과를 근거로 비즈니스 전략을 제안합니다.

## 데이터

### 출처와 이용 조건

- 출처: Kaggle [H&M Personalized Fashion Recommendations](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations)
- 이용 조건: CC-BY·MIT 같은 공개 라이선스가 아니라 [Kaggle 대회 규칙](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/rules)을 따릅니다. 데이터는 비상업적 목적과 학술 연구·교육에만 쓸 수 있고, 대회에 참가하지 않은 사람과 공유할 수 없습니다.
- 그래서 이 저장소에는 데이터 파일(CSV, 이미지)이 들어 있지 않습니다. 각자 [데이터 받기](#데이터-받기) 절차로 받아야 합니다.

### 사용 범위

원본 중 일부만 사용합니다.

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

- Python 3.9 이상 (Python 3.9.6에서 확인)
- 분석 라이브러리: NumPy, Pandas, Matplotlib, Seaborn
- Jupyter Notebook
- Kaggle API (`kaggle` 패키지): 데이터를 받을 때만 사용

설치할 패키지와 버전은 `requirements.txt`에 고정되어 있으며, 이 NumPy·Pandas 버전이 Python 3.9 이상을 요구합니다.
과제 제약에 따라 OpenCV, Pillow, Scikit-learn, NLTK, 자동 EDA 도구는 사용하지 않습니다.

## 실행 방법

### 패키지 설치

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
   - 원본 CSV(압축 약 600MB, 해제 후 약 3.5GB)를 `data/raw/`에 받고, [사용 범위](#사용-범위)의 서브셋을 `data/`에 만듭니다.
   - 몇 분 정도 걸립니다. 이미 받은 파일은 다시 받지 않습니다.

### 분석 실행

Jupyter를 실행한 뒤 `notebooks/analysis_report.ipynb`를 열고, 메뉴의 **Run → Run All Cells**로 처음부터 끝까지 실행합니다. 셀이 앞 단계 결과를 이어서 쓰므로 순서대로 실행해야 합니다.

```bash
jupyter notebook
```

## 프로젝트 구조

```
.
├── src/
│   └── pipeline.py                  # DataAnalyzer 클래스: 로드, 전처리, 피처 생성, 요약 통계, RFM 계산
├── notebooks/
│   └── analysis_report.ipynb        # DataAnalyzer를 사용한 분석 과정, 시각화, 해석
├── scripts/
│   └── prepare_data.py              # Kaggle에서 원본을 받아 data/ 서브셋을 만드는 스크립트
├── data/                            # 저장소에 포함되지 않음. scripts/prepare_data.py가 생성
│   ├── raw/                         # Kaggle 원본 CSV
│   ├── transactions.csv             # 고객별 구매 기록
│   ├── articles.csv                 # 상품 정보 (상품명, 카테고리 등)
│   └── images/                      # 상품 이미지 (<article_id>.jpg)
├── docs/
│   ├── visualizations.md            # 시각화 6종 그래프와 각 그래프 설명
│   ├── numpy_axis_vectorization.md  # 이미지 피처 계산에 쓴 축 지정 계산과 벡터 연산 설명
│   └── images/                      # visualizations.md와 README에 쓰는 그래프 이미지 (노트북 실행 결과)
├── requirements.txt                 # 설치할 패키지 목록
└── README.md
```

### DataAnalyzer 주요 메서드

분석 로직은 `src/pipeline.py`의 `DataAnalyzer` 클래스에 모여 있고, 노트북은 아래 순서로 메서드를 호출합니다.
IQR 배수, RFM 점수 단계 수, "높은 점수" 기준 같은 주요 기준값은 메서드 인자로 바꿀 수 있습니다. 인자별 설명은 각 메서드의 docstring에 있습니다.

| 메서드 | 역할 |
|---|---|
| `load_data()` | 거래·상품 정보와 상품 이미지 불러오기 |
| `handle_missing_values()` | 숨은 결측치를 찾아 그룹별 통계로 채우기 |
| `detect_outliers()` | IQR로 이상치 찾고 처리 |
| `add_image_features()` | 이미지 밝기 평균·표준편차 피처 추가 |
| `add_text_features()` | 상품명 글자 수 피처 추가 |
| `summary_statistics()` | 요약 통계와 상관행렬 계산 |
| `calculate_rfm()` | 고객별 RFM 값과 점수 계산 |
| `segment_customers()` | RFM 점수로 고객 세그먼트 분류 |

## 분석 과정과 결과

### 멀티모달 피처

- **목적**: 이미지와 상품명을 숫자로 바꿔 가격과 함께 통계·상관 분석에 씁니다.
- **피처**: `image_mean`(사진 전체 밝기, 0~255), `image_std`(사진 안 밝기 차이), `prod_name_length`(상품명 글자 수)
- **계산 방법**: 상품마다 하나인 값이라 상품 200개 기준으로 계산합니다. 이미지 피처는 축(axis)을 지정한 벡터 연산으로 반복문 없이 계산합니다. 원리는 [NumPy 축 지정 계산과 벡터 연산](docs/numpy_axis_vectorization.md)에 정리했습니다.
- **결과**:
  - `image_mean`은 실제 옷 색을 반영합니다. 원본 색 명도 분류가 Dark인 상품은 평균 179.0, Light인 상품은 222.3입니다.
  - `image_mean`과 `image_std`의 상관계수는 −0.893입니다. 흰 배경 사진이라 옷이 어두울수록 사진은 어둡고 대비는 커집니다. 두 피처는 사실상 같은 정보(옷의 어둡기)입니다.
  - 가격과의 상관은 약합니다. `prod_name_length` 0.272, `image_mean` −0.165로, 이미지 밝기나 상품명 길이로 가격을 설명하기 어렵습니다.
- **한계**: 옷의 밝기만 나타내는 단순한 피처라 무늬·모양·종류는 반영하지 못합니다. RFM 세그먼트 분류에는 쓰지 않았습니다.

### 시각화

- **목적**: 전처리와 피처 생성이 제대로 됐는지 확인하고, RFM 분석 전에 가격 분포·상품군별 판매·피처 간 관계·월별 매출 추이를 살펴봅니다. 이 그래프들은 비즈니스 인사이트의 근거로도 쓰입니다.
- **종류**: 히스토그램(거래별 가격 분포), 박스플롯(가격 이상치 처리 전후), 막대그래프(상품군별 거래 수), 히트맵(상품 피처 상관행렬), 산점도(이미지 밝기 평균과 표준편차), 라인차트(월별 매출 추이) 6종
- **그래프와 해석**: [docs/visualizations.md](docs/visualizations.md)에 정리했습니다.

### RFM 점수

- **정의**:
  - R(Recency): 기준일(2020-09-22) − 마지막 구매일
  - F(Frequency): 구매한 날짜 수. 주문 번호가 없어 같은 날 구매는 1회로 봅니다.
  - M(Monetary): 총 구매액 (정규화된 `price`의 합)
- **점수 방법**: R·M은 4분위로 1~4점을 매깁니다. F는 구매일 수를 그대로 점수로 쓰고, 4일 이상은 4점으로 묶었습니다(`frequency.clip(upper=4)`).

  | F 점수 | 구매일 수 | 고객 수 (비율) |
  |---|---|---|
  | 1 | 1일 | 3,283 (65.7%) |
  | 2 | 2일 | 1,058 (21.2%) |
  | 3 | 3일 | 393 (7.9%) |
  | 4 | 4일 이상 | 266 (5.3%) |

- **F를 분위수로 나누지 않은 이유**: 고객의 65.7%가 하루만 구매해서 F의 하위 25%, 50% 경계가 모두 1일로 같아지고, 4분위 구간을 만들 수 없습니다(`pd.qcut`이 경계 중복으로 실패). 동점을 순위로 억지로 나누면 똑같이 하루 구매한 고객이 1점과 2점으로 갈립니다.
- **결과**: 같은 구매일 수는 항상 같은 점수를 받고, 점수만 보고도 "몇 번 왔는지" 바로 알 수 있습니다. 점수별 고객 수는 고르지 않지만, 대부분이 한 번만 산 실제 분포를 그대로 보여 줍니다.

### 고객 세그먼트

- **분류 축**: R·F·M을 모두 같은 무게로 조합하지 않고, 데이터에서 확인한 관계를 바탕으로 R과 F 두 축을 골랐습니다.
  - R: 최근에 왔는가? → 3점 이상을 "최근"으로 봅니다.
    - R 값은 마지막 구매 후 지난 날짜 수라 작을수록 최근입니다. 그래서 점수는 거꾸로 매겨, 가장 최근에 산 25%가 4점, 가장 오래전에 산 25%가 1점을 받습니다.
    - 3점 이상은 최근에 구매한 순서로 앞쪽 절반(2,506명, 50.1%)입니다. 이 절반을 가르는 경계(중앙값)가 87일이라, 마지막 구매가 87일(약 3개월) 이내인 고객이 "최근"에 들어갑니다.
  - F: 다시 왔는가? → 2일 이상 구매를 "재구매"로 봅니다. 고객 대부분이 하루만 구매해서, 가장 큰 차이는 다시 왔는지에서 생깁니다.
- **M을 축에서 뺀 이유**: M은 F를 거의 그대로 따라갑니다. 하루만 산 고객 중 M 4점은 280명뿐이고, 4일 이상 산 고객 중 M 3점 미만은 0명입니다. 그래서 M으로 따로 나누면 F와 겹치는 그룹이 생깁니다. 대신 M은 VIP 조건에만 더해, 최근에 자주 오는 고객 중 구매액까지 높은 고객을 매출 기여가 가장 큰 그룹으로 구분합니다.
- **분류 규칙**: VIP 조건(R·F·M 모두 3점 이상)을 먼저 확인하고, 해당하지 않으면 R과 F의 2×2 조합으로 나머지 4개 그룹에 넣습니다. 그래서 모든 고객이 빠짐없이 한 그룹에만 속합니다.

| | 2일 이상 구매 | 1일 구매 |
|---|---|---|
| **최근 (R ≥ 3)** | Loyal (VIP 조건이면 VIP) | New |
| **오래됨 (R ≤ 2)** | At Risk | Churned |

- **결과**:

| 세그먼트 | 고객 수 (비율) | 평균 구매금액 | 매출 비중 | 특징 |
|---|---|---|---|---|
| VIP | 520 (10.4%) | 0.139 | **26.4%** | 최근 평균 40일 전 구매, 평균 3.8일 구매 |
| Loyal | 666 (13.3%) | 0.065 | 15.8% | 최근에도 재구매, 대부분 2일 구매 |
| At Risk | 531 (10.6%) | 0.090 | 17.4% | 재구매 고객이지만 마지막 구매가 평균 116일 전 |
| New | 1,320 (26.4%) | 0.031 | 15.1% | 최근(평균 50일 전) 한 번 구매 |
| Churned | 1,963 (39.3%) | 0.035 | 25.2% | 오래전(평균 132일 전) 한 번 구매 후 방문 없음 |

## 검증 방법

결측치·이상치 처리, 피처 생성, 시각화, RFM 계산, 세그먼트 분류를 각각 처리 전후 비교와 직접 계산으로 확인했고, 모두 기대한 결과와 일치했습니다.

<details>
<summary>항목별 확인 방법과 결과 보기</summary>

| 확인&nbsp;항목 | 확인 방법 | 결과 |
|---|---|---|
| 결측치&nbsp;처리 | 처리 전후 결측치 개수 비교 | 숨은 결측치(`-1`, `"Unknown"`) 6개 열 216행 → 0행 |
| 이상치&nbsp;처리 | IQR 기준 이상치 개수 출력<br>처리 전후 박스플롯 비교<br>처리 전 가격으로 세그먼트 다시 계산 | `price` 이상치 476행(3.7%)을 위쪽 경계 0.0432로 맞춤<br>처리 후 이상치 0행, 행 수 그대로<br>세그먼트가 바뀐 고객 0명 (분류 결과가 이상치 처리 방식에 흔들리지 않음) |
| 사진·상품명&nbsp;수치화 | 사진 밝기(`image_mean`), 밝기 차이(`image_std`), 상품명 글자 수(`prod_name_length`) 열이 추가됐는지 확인<br>사진 밝기를 원본의 색 분류(Dark/Light)와 비교 | 3개 열 추가, 빈 값 0개<br>Dark 상품이 Light 상품보다 어두워 실제 옷 색과 같은 방향 |
| 시각화&nbsp;6종 | 노트북의 그래프마다 제목·축 이름 확인 | 히스토그램, 박스플롯, 막대그래프, 히트맵, 산점도, 라인차트 모두 제목·축 이름 있음 |
| RFM&nbsp;계산 | 결과 행 수와 고객 수 비교<br>Recency 범위 확인<br>고객 2명의 값을 원본 거래에서 직접 계산해 비교 | 5,000행 = 고객 5,000명<br>Recency 0~183일 (음수 없음)<br>2명 모두 R·F·M 값 일치 |
| 세그먼트&nbsp;분류 | 그룹 수 확인<br>모든 고객이 한 그룹에만 속하는지 확인 | 5개 그룹<br>고객 5,000명이 빠짐없이 한 그룹에만 속하고, 각 그룹이 분류 규칙과 일치 |

</details>

## 비즈니스 인사이트

근거의 수치와 그래프는 모두 [`notebooks/analysis_report.ipynb`](notebooks/analysis_report.ipynb)의 실행 결과입니다.

### 인사이트 1. 고객 10%의 VIP가 매출의 4분의 1을 만든다

**(근거)**

- VIP 520명(고객의 10.4%)이 매출의 26.4%를 차지합니다.
- VIP의 1인당 평균 구매액(0.139)은 Churned(0.035)의 약 4배입니다.
- VIP와 Loyal을 합치면 고객 23.7%가 매출 42.2%를 냅니다.
- VIP는 보통 26일 만에 다시 구매하고, 구매 간격의 75%가 52일 이내입니다. 그런데 마지막 구매 후 52일이 지난 VIP가 178명(전체 매출의 8.8%)입니다.
- 출처: 노트북 "고객 세그먼트 분류"의 [요약표](https://nbviewer.org/github/bllancck/A1-1.ecommerce-multimodal-analytics/blob/ac73791bd09c1c96c007a8d0f6f51229d26e50a4/notebooks/analysis_report.ipynb#%EA%B3%A0%EA%B0%9D-%EC%84%B8%EA%B7%B8%EB%A8%BC%ED%8A%B8-%EB%B6%84%EB%A5%98), [세그먼트별 고객 수·매출 비중 막대그래프](docs/images/bar_segment.png), [VIP 구매 간격 계산](https://nbviewer.org/github/bllancck/A1-1.ecommerce-multimodal-analytics/blob/ac73791bd09c1c96c007a8d0f6f51229d26e50a4/notebooks/analysis_report.ipynb#VIP-%EA%B5%AC%EB%A7%A4-%EA%B0%84%EA%B2%A9)

![세그먼트별 고객 수와 매출 비중 막대그래프](docs/images/bar_segment.png)

**(실행)**

- **대상**: VIP 중 마지막 구매 후 52일이 지난 178명
- **방법**: 과거 구매 상품군의 신상품 선공개와 재방문 혜택을 보내고, 나머지 VIP에게는 할인 없이 신상품 선공개만 유지합니다. 효과는 혜택을 보내지 않은 비교군과 재구매율을 비교해 확인합니다.
- **기대 효과**: R 점수가 떨어지는 87일을 넘기기 전에 붙잡아, 전체 매출의 8.8%를 내는 고객이 At Risk로 내려가는 것을 막습니다.

**(검증)** 이 분석은 판매량 상위 상품 200개와 6개월 거래만 포함하므로, VIP가 이 상품들에만 집중된 고객인지 전체 상품에서도 많이 쓰는 고객인지는 전체 상품의 구매 데이터로 확인해야 합니다.

### 인사이트 2. At Risk는 구매액이 높은데 넉 달 가까이 오지 않았다

**(근거)**

- At Risk 531명(10.6%)은 1인당 평균 구매액이 0.090으로 VIP 다음으로 높습니다(Loyal 0.065의 약 1.4배).
- 그런데 마지막 구매가 평균 115.6일 전입니다.
- 이 그룹이 매출의 17.4%를 차지합니다.
- 출처: 노트북 "고객 세그먼트 분류"의 [요약표](https://nbviewer.org/github/bllancck/A1-1.ecommerce-multimodal-analytics/blob/ac73791bd09c1c96c007a8d0f6f51229d26e50a4/notebooks/analysis_report.ipynb#%EA%B3%A0%EA%B0%9D-%EC%84%B8%EA%B7%B8%EB%A8%BC%ED%8A%B8-%EB%B6%84%EB%A5%98)

**(실행)**

- **대상**: At Risk 531명
- **방법**: 과거에 산 상품군을 바탕으로 다음 시즌 신상품을 개인화해 안내하고, 재방문 혜택을 제공합니다.
- **기대 효과**: 이미 두 번 이상 산 고객을 다시 데려와, 매출의 17.4%를 냈던 그룹이 Churned처럼 완전히 끊기는 것을 막습니다.

**(검증)** 수영복 거래가 6월 927건에서 8월 336건으로 줄어든 것을 보면(노트북 "시각화"의 [상품군별 월 거래 수 표](https://nbviewer.org/github/bllancck/A1-1.ecommerce-multimodal-analytics/blob/ac73791bd09c1c96c007a8d0f6f51229d26e50a4/notebooks/analysis_report.ipynb#%EB%9D%BC%EC%9D%B8%EC%B0%A8%ED%8A%B8:-%EC%9B%94%EB%B3%84-%EB%A7%A4%EC%B6%9C-%EC%B6%94%EC%9D%B4)), At Risk 중 일부는 이탈한 것이 아니라 여름 상품을 사고 시즌이 끝나 쉬는 고객일 수 있으므로, 가을·겨울 구매 데이터로 실제 재방문 여부를 확인해야 합니다.

### 인사이트 3. 한 번만 산 고객이 65.7%, 두 번째 구매가 핵심이다

**(근거)**

- 고객 5,000명 중 3,283명(65.7%)이 하루만 구매했습니다.
- 그중 최근에 구매한 New가 1,320명(전체 고객의 26.4%)입니다.
- 재구매한 Loyal의 1인당 평균 구매액(0.065)은 New(0.031)의 약 2.1배입니다.
- 반면 첫 방문 구매액은 Loyal(평균 0.035)과 New(0.031)가 거의 같습니다. 2배 차이는 처음부터 많이 사서가 아니라 대부분 다시 와서 생긴 것입니다.
- 출처: 노트북 "RFM 계산"의 [점수별 고객 수](https://nbviewer.org/github/bllancck/A1-1.ecommerce-multimodal-analytics/blob/ac73791bd09c1c96c007a8d0f6f51229d26e50a4/notebooks/analysis_report.ipynb#RFM-%EA%B3%84%EC%82%B0), 노트북 "고객 세그먼트 분류"의 [요약표](https://nbviewer.org/github/bllancck/A1-1.ecommerce-multimodal-analytics/blob/ac73791bd09c1c96c007a8d0f6f51229d26e50a4/notebooks/analysis_report.ipynb#%EA%B3%A0%EA%B0%9D-%EC%84%B8%EA%B7%B8%EB%A8%BC%ED%8A%B8-%EB%B6%84%EB%A5%98), [첫 방문 구매액 비교](https://nbviewer.org/github/bllancck/A1-1.ecommerce-multimodal-analytics/blob/ac73791bd09c1c96c007a8d0f6f51229d26e50a4/notebooks/analysis_report.ipynb#%EC%B2%AB-%EB%B0%A9%EB%AC%B8-%EA%B5%AC%EB%A7%A4%EC%95%A1)

**(실행)**

- **대상**: New 1,320명
- **방법**: 첫 구매 상품과 어울리는 상품을 추천하고, 정해진 기간 안에 두 번째로 구매하면 혜택을 줍니다.
- **기대 효과**: New가 Churned로 넘어가기 전에 두 번째 구매를 끌어내 재구매 고객(Loyal)을 늘립니다.

**(검증)** 첫 방문 구매액이 비슷해도 옷이 더 필요한 고객이 다시 온 것일 수 있으므로, 두 번째 구매를 유도했을 때 실제로 구매액이 늘어나는지는 혜택을 주지 않은 비교군과 비교해 확인해야 합니다.
