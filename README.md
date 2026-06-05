# YOLO 기반 급식실 혼잡도 분석 및 대기시간 감소 시스템

저장된 급식실 영상을 YOLO로 분석해 일정 간격마다 학생 수를 카운팅하고, 결과를 CSV로 저장한 뒤 Streamlit 대시보드에서 혼잡도를 시각화하는 프로젝트입니다.

## 주요 기능

- 저장된 mp4 영상 업로드 및 분석
- YOLO `person` 클래스 기반 학생 수 카운팅
- 날짜, 요일, 시간, 학생 수 CSV 저장
- 날씨, 기온, 강수량 결합 저장
- 시간대별, 요일별, 주간, 날씨별 혼잡도 시각화

## 프로젝트 구조

```text
People_Boom/
├─ app.py
├─ run_analysis.py
├─ requirements.txt
├─ data/
│  └─ sample_cafeteria_counts.csv
├─ outputs/
└─ src/
   ├─ analyzer.py
   ├─ config.py
   └─ weather.py
```

## 설치

```bash
pip install -r requirements.txt
```

`ultralytics`는 첫 실행 시 YOLO 가중치 파일을 다운로드할 수 있습니다.

## Streamlit 실행

```bash
streamlit run app.py
```

샘플 CSV가 포함되어 있어 바로 대시보드를 확인할 수 있습니다.

## 영상 분석 CLI 실행

```bash
python run_analysis.py --video sample.mp4 --date "2026-06-05 12:00:00" --interval 10 --lat 37.5665 --lon 126.9780
```

## 저장 CSV 형식

```csv
source,date,weekday,time,count,temperature_c,precipitation_mm,weather
week1_friday,2026-06-05,Fri,12:10:00,74,27.2,0.0,Clear
```

## 구현 메모

- 실시간 CCTV 대신 저장된 영상을 입력으로 사용합니다.
- 기본 샘플링 간격은 10초이며 5, 10, 30, 60초로 변경할 수 있습니다.
- 날씨 정보는 Open-Meteo 과거 날씨 API를 사용하며, 네트워크가 없으면 빈 값으로 저장됩니다.
