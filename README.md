# People Detect

> 🎥 YOLOv8로 영상 속 사람 수를 감지하고, 날씨 데이터를 결합해 혼잡도를 분석하는 Streamlit 기반 AI 대시보드

![project-preview](docs/images/project-preview.gif)

| 구분 | 내용 |
| --- | --- |
| 개발 기간 | 2026.06.10 ~ 2026.06.16 |
| 배포 주소 | TBD |
| 시연 영상 | [docs/videos/demo.mp4](docs/videos/demo.mp4) |
| GitHub | https://github.com/junsuuuuuuuu/People_Detect |

## 📌 프로젝트 소개

`People Detect`는 식당, 학교, 공용 공간처럼 특정 시간대에 사람이 몰리는 장소의 혼잡도를 영상 기반으로 분석하는 프로젝트입니다.

단순히 영상을 확인하는 방식은 운영자가 직접 눈으로 판단해야 하고, 시간대별 패턴을 누적해서 보기 어렵습니다. 이 프로젝트는 저장된 영상을 일정 간격으로 샘플링하고, YOLOv8 객체 탐지 모델로 사람 수를 자동 집계합니다. 여기에 촬영 시점의 날씨 데이터를 결합해 혼잡도에 영향을 줄 수 있는 외부 요인까지 함께 확인할 수 있도록 만들었습니다.

### 해결하려는 문제

- 사람이 많은 시간대를 정량적으로 파악하기 어렵다.
- CCTV나 촬영 영상은 있지만, 데이터를 누적 분석하기 어렵다.
- 날씨, 요일, 시간대에 따른 혼잡 패턴을 한눈에 보기 어렵다.
- 사용자는 언제 방문하면 덜 붐비는지 알기 어렵다.

### 핵심 기능

- 🎞️ 영상 업로드 기반 인원 감지
- 🧠 YOLOv8 `person` 클래스 기반 사람 수 카운팅
- 🌦️ Open-Meteo 과거 날씨 데이터 결합
- 📍 브라우저 위치 기반 위도/경도 자동 입력
- 📊 시간대, 요일, 날씨별 혼잡도 시각화
- 💾 분석 결과 CSV 저장
- 🖥️ Streamlit UI와 CLI 분석 동시 지원

### 기대 효과

- 사용자는 덜 붐비는 시간대를 빠르게 확인할 수 있습니다.
- 운영자는 혼잡 시간대를 데이터 기반으로 파악할 수 있습니다.
- 분석 결과를 CSV로 저장해 리포트, 통계, 예측 모델에 재사용할 수 있습니다.

## 🛠️ 기술 스택

| Category | Stack |
| --- | --- |
| Frontend | Streamlit, Plotly |
| Backend / App | Python |
| AI | Ultralytics YOLOv8, OpenCV |
| Data | Pandas, CSV |
| External API | Open-Meteo Archive API, OpenStreetMap Nominatim API, Browser Geolocation API |
| Infra | Local Runtime |
| Tools | Git, pip, Python venv |

## ✨ 주요 기능

### 1. 영상 업로드 및 인원 감지

사용자는 `mp4`, `avi`, `mov`, `mkv` 형식의 영상을 업로드할 수 있습니다.  
앱은 지정한 샘플링 간격마다 프레임을 추출하고, YOLOv8로 사람 객체만 감지해 인원 수를 계산합니다.

![video-upload](docs/images/video-upload.gif)

### 2. 실시간 분석 진행 화면

분석 중인 프레임, 현재 탐지 인원, 처리 구간 수, 진행률을 화면에서 바로 확인할 수 있습니다.  
분석 결과는 라인 차트로 누적 표시되어 영상이 처리되는 흐름을 직관적으로 볼 수 있습니다.

![live-analysis](docs/images/live-analysis.gif)

### 3. 날씨 데이터 결합

촬영 시작 시각과 위치 정보를 기준으로 Open-Meteo 과거 날씨 API를 호출합니다.  
각 분석 시점마다 기온, 강수량, 날씨 상태를 함께 저장해 혼잡도와 외부 환경의 관계를 확인할 수 있습니다.

![weather-analysis](docs/images/weather-analysis.png)

### 4. 현재 위치 자동 입력

브라우저 Geolocation API로 사용자의 현재 위치를 가져옵니다.  
위도와 경도를 직접 입력하지 않아도 되고, OpenStreetMap Nominatim API로 지역명까지 표시합니다.

![geolocation](docs/images/geolocation.png)

### 5. 혼잡도 대시보드

저장된 CSV 파일을 통합해 혼잡도 지표를 시각화합니다.

- 전체 분석 구간 수
- 평균 인원 수
- 최대 인원 수
- 최대 혼잡 시간
- 추천 시간대
- 시간대별 인원 추이
- 요일별 평균 인원
- 주간 혼잡도 히트맵
- 날씨별 평균 인원

![dashboard](docs/images/dashboard.png)

### 6. CLI 기반 배치 분석

Streamlit UI 없이 CLI로도 영상을 분석할 수 있습니다.  
반복 분석, 자동화 스크립트, 서버 배치 작업에 활용할 수 있습니다.

![cli-analysis](docs/images/cli-analysis.png)

## 📁 프로젝트 구조

```text
People_Detect
├── app.py                  # Streamlit 대시보드 진입점
├── run_analysis.py         # CLI 기반 영상 분석 실행 파일
├── requirements.txt        # Python 의존성 목록
├── data/                   # 샘플 또는 외부 CSV 저장 경로
├── outputs/                # 분석 결과 CSV 저장 경로
├── tmp/                    # 업로드 영상 임시 저장 경로
└── src/
    ├── analyzer.py         # YOLO 분석, CSV 저장, 요약 지표 생성
    ├── config.py           # 경로, 모델명, 클래스 ID 설정
    ├── weather.py          # Open-Meteo 날씨 API 연동
    └── __init__.py
```

## 🗂️ ERD

현재 버전은 데이터베이스를 사용하지 않고 CSV 파일을 분석 저장소로 사용합니다.  
따라서 별도 ERD는 없으며, 분석 결과 데이터는 아래 컬럼 구조를 기준으로 저장됩니다.

![erd](docs/images/erd.png)

| Column | Description |
| --- | --- |
| `source` | 영상 또는 분석 데이터 이름 |
| `date` | 분석 기준 날짜 |
| `weekday` | 요일 코드 |
| `time` | 분석 기준 시각 |
| `count` | 탐지된 인원 수 |
| `temperature_c` | 기온 |
| `precipitation_mm` | 강수량 |
| `weather` | 날씨 상태 |

## 🏗️ 시스템 아키텍처

![architecture](docs/images/architecture.png)

```text
User
 └── Streamlit UI
     ├── Video Upload
     │   └── OpenCV Frame Sampling
     │       └── YOLOv8 Person Detection
     │           └── CSV Result Storage
     ├── Browser Geolocation API
     │   └── OpenStreetMap Nominatim API
     └── Open-Meteo Archive API
         └── Weather Data Merge

CSV Result Storage
 └── Pandas Aggregation
     └── Plotly Dashboard
```

| Component | 역할 |
| --- | --- |
| Streamlit | 영상 업로드, 분석 옵션 입력, 대시보드 렌더링 |
| OpenCV | 영상 FPS 조회, 프레임 이동, 프레임 추출 |
| YOLOv8 | 프레임 내 사람 객체 탐지 |
| Open-Meteo | 촬영 시점 기준 과거 날씨 조회 |
| Nominatim | 위도/경도 기반 지역명 조회 |
| Pandas | CSV 병합, 요약 지표 계산 |
| Plotly | 시간대, 요일, 날씨별 차트 시각화 |

## 🔍 핵심 기술

### YOLOv8을 선택한 이유

혼잡도 분석에서는 사람 객체를 빠르게 찾는 것이 핵심입니다.  
YOLOv8은 실시간 객체 탐지에 강점이 있고, 사전 학습 모델을 바로 사용할 수 있습니다. 또한 `classes=[0]` 옵션으로 `person` 클래스만 필터링할 수 있어 불필요한 객체 탐지를 줄일 수 있었습니다.

### Streamlit을 사용한 이유

이 프로젝트는 관리자용 대시보드보다 분석 로직 검증과 시각화가 중요했습니다.  
Streamlit은 Python 코드만으로 파일 업로드, 진행률, 차트, 데이터프레임 UI를 빠르게 구성할 수 있어 AI 분석 결과를 검증하기에 적합했습니다.

### OpenCV를 사용한 이유

모든 프레임을 순차 재생하는 방식은 비효율적입니다.  
OpenCV의 `VideoCapture`와 `CAP_PROP_POS_FRAMES`를 사용해 원하는 프레임 위치로 이동하고, 샘플링 간격에 맞는 프레임만 분석하도록 구현했습니다.

### CSV 저장 방식을 선택한 이유

초기 버전에서는 데이터 관계가 단순하고, 분석 결과를 파일 단위로 확인하는 요구가 컸습니다.  
DB를 먼저 도입하면 실행 환경이 복잡해지기 때문에 CSV를 선택했습니다. 이후 Pandas로 바로 집계하고 대시보드에 연결할 수 있어 개발 속도도 빨랐습니다.

### Open-Meteo Archive API를 사용한 이유

혼잡도는 시간뿐 아니라 날씨의 영향을 받을 수 있습니다.  
Open-Meteo는 과거 시간대별 날씨 데이터를 제공하고 별도 API Key 없이 사용할 수 있어 개인 프로젝트와 시연 환경에 적합했습니다.

### 프레임 샘플링을 적용한 이유

영상의 모든 프레임을 분석하면 영상 길이에 비례해 추론 비용이 급격히 증가합니다.  
이 프로젝트는 `5초`, `10초`, `30초`, `60초` 단위 샘플링을 제공해 정확도와 처리 시간 사이의 균형을 사용자가 선택할 수 있도록 했습니다.

## 🧯 트러블 슈팅

<details>
<summary><strong>1. 전체 프레임 분석으로 인한 처리 시간 증가</strong></summary>

### 문제

긴 영상을 모든 프레임 단위로 분석하면 YOLO 추론 횟수가 과도하게 증가했습니다.

### 원인

30 FPS 영상은 1분만 되어도 약 1,800프레임을 포함합니다.  
혼잡도 추세를 파악하는 목적에는 모든 프레임 분석이 필요하지 않았습니다.

### 해결 과정

영상 FPS를 기준으로 `fps * interval_seconds` 값을 계산했습니다.  
이 값을 프레임 이동 간격으로 사용해 지정된 시간 간격의 프레임만 분석했습니다.

### 결과

30 FPS, 10초 샘플링 기준으로 300프레임 중 1프레임만 분석합니다.  
전체 프레임 분석 대비 추론 횟수를 약 `1/300` 수준으로 줄였습니다.

</details>

<details>
<summary><strong>2. 날씨 API 중복 호출 문제</strong></summary>

### 문제

분석 프레임마다 날씨 API를 호출하면 네트워크 요청이 반복적으로 발생할 수 있었습니다.

### 원인

Open-Meteo의 날씨 데이터는 시간 단위로 제공됩니다.  
하지만 영상 분석은 초 단위로 진행되기 때문에 같은 시간대의 날씨를 여러 번 요청할 수 있었습니다.

### 해결 과정

`weather_cache` 딕셔너리를 추가했습니다.  
분석 시각을 `년-월-일 시` 단위로 정규화하고, 같은 시간대는 캐시된 날씨 데이터를 재사용했습니다.

### 결과

동일 시간대의 중복 API 호출을 제거했습니다.  
네트워크 지연을 줄이고 분석 안정성을 높였습니다.

</details>

<details>
<summary><strong>3. 외부 API 실패 시 분석이 중단되는 문제</strong></summary>

### 문제

날씨 API 요청이 실패하면 영상 분석 전체가 중단될 수 있었습니다.

### 원인

혼잡도 분석의 핵심은 영상 기반 인원 감지입니다.  
날씨 데이터는 보조 정보인데, 보조 API 실패가 전체 분석 플로우를 막는 구조는 적절하지 않았습니다.

### 해결 과정

`requests.RequestException`을 처리하고, 실패 시 빈 `WeatherInfo`를 반환하도록 했습니다.  
CSV 스키마는 유지하되 날씨 값은 비어 있을 수 있도록 설계했습니다.

### 결과

네트워크 오류가 발생해도 영상 분석과 CSV 저장은 계속 진행됩니다.  
외부 API 장애가 핵심 기능 장애로 이어지지 않도록 분리했습니다.

</details>

<details>
<summary><strong>4. 사람 외 객체까지 탐지되는 문제</strong></summary>

### 문제

YOLO 기본 탐지 결과에는 사람 외에도 의자, 가방, 테이블 등 다양한 객체가 포함될 수 있었습니다.

### 원인

COCO 기반 사전 학습 모델은 여러 클래스를 동시에 탐지합니다.  
혼잡도 분석에서는 사람 객체만 필요했습니다.

### 해결 과정

YOLO 추론 시 `classes=[0]` 옵션을 적용했습니다.  
COCO 데이터셋에서 `0`은 `person` 클래스입니다.

### 결과

사람 객체만 카운트하도록 탐지 범위를 제한했습니다.  
불필요한 박스 렌더링과 후처리 비용도 함께 줄였습니다.

</details>

## ⚡ 성능 개선

| 개선 항목 | 개선 전 | 개선 방법 | 개선 후 |
| --- | --- | --- | --- |
| AI 추론 횟수 | 모든 프레임 분석 | FPS 기반 프레임 샘플링 | 30 FPS, 10초 간격 기준 추론 횟수 약 `1/300` |
| 날씨 API 요청 | 분석 프레임마다 요청 가능 | 시간 단위 캐싱 | 같은 시간대 요청 `1회`로 제한 |
| 객체 탐지 범위 | 전체 클래스 탐지 가능 | `person` 클래스만 탐지 | 불필요한 클래스 탐지 제거 |
| 결과 재사용 | 실행 중 메모리 데이터 중심 | CSV 저장 | 앱 재실행 후에도 기존 분석 결과 사용 가능 |

> 실제 처리 속도는 CPU/GPU, 영상 해상도, 영상 길이, YOLO 모델 크기에 따라 달라집니다.

## 🚀 실행 방법

### 1. Clone

```bash
git clone https://github.com/junsuuuuuuuu/People_Detect.git
cd People_Detect
```

### 2. 가상환경 생성

```bash
python -m venv .venv
```

```bash
# Windows
.venv\Scripts\activate
```

```bash
# macOS / Linux
source .venv/bin/activate
```

### 3. 의존성 설치

```bash
pip install -r requirements.txt
```

> `ultralytics`는 첫 실행 시 `yolov8n.pt` 모델 가중치를 다운로드할 수 있습니다.

### 4. 환경변수

현재 버전은 필수 환경변수가 없습니다.  
외부 API는 별도 API Key 없이 호출합니다.

### 5. Streamlit 실행

```bash
streamlit run app.py
```

브라우저가 열리면 사이드바에서 영상을 업로드하고 분석 옵션을 입력합니다.

### 6. CLI 실행

```bash
python run_analysis.py \
  --video sample.mp4 \
  --date "2026-06-05 12:00:00" \
  --interval 10 \
  --lat 37.5665 \
  --lon 126.9780 \
  --source-name "cafeteria_sample"
```

Windows PowerShell에서는 아래처럼 실행할 수 있습니다.

```powershell
python run_analysis.py `
  --video sample.mp4 `
  --date "2026-06-05 12:00:00" `
  --interval 10 `
  --lat 37.5665 `
  --lon 126.9780 `
  --source-name "cafeteria_sample"
```

## 👥 팀원

| 이름 | 역할 | 담당 기능 | GitHub |
| --- | --- | --- | --- |
| junsu | Backend / AI / Data | YOLO 분석 로직, Streamlit 대시보드, 날씨 API 연동, CSV 저장 | [@junsuuuuuuuu](https://github.com/junsuuuuuuuu) |

## 📝 회고

### 배운 점

- AI 모델을 서비스 흐름에 연결할 때는 정확도뿐 아니라 처리 시간과 사용자 피드백이 중요하다는 점을 배웠습니다.
- 영상 분석 결과에 시간, 요일, 날씨 데이터를 결합하면 데이터 활용도가 크게 높아집니다.
- Streamlit은 AI 분석 로직을 빠르게 시각화하고 검증하기에 적합했습니다.

### 아쉬운 점

- 현재는 CSV 기반이라 동시 사용자나 장기 데이터 관리에는 한계가 있습니다.
- 기본 YOLO 모델을 사용하기 때문에 혼잡하거나 가림이 많은 장면에서는 오탐과 미탐이 발생할 수 있습니다.
- 정량적인 벤치마크와 테스트 자동화가 아직 부족합니다.

### 향후 개선 계획

- [ ] SQLite 또는 PostgreSQL 기반 분석 이력 저장
- [ ] 분석 결과 조회 API 분리
- [ ] YOLO 모델별 정확도/속도 벤치마크 추가
- [ ] GPU 환경 Docker 이미지 구성
- [ ] 혼잡도 예측 모델 추가
- [ ] GitHub Actions 기반 테스트 및 린트 자동화
