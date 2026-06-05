from __future__ import annotations

from datetime import datetime

import cv2
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

from src.analyzer import AnalysisOptions, build_summary, save_analysis, stream_video_analysis
from src.config import DATA_DIR, OUTPUT_DIR, TEMP_DIR


DEFAULT_CAPTURE_DATE = "2026-06-05 12:00:00"
DEFAULT_INTERVAL = 10
DEFAULT_LATITUDE = 37.5665
DEFAULT_LONGITUDE = 126.9780
DEFAULT_SOURCE_NAME = "학생식당_영상"

WEEKDAY_LABELS = {
    "Mon": "월",
    "Tue": "화",
    "Wed": "수",
    "Thu": "목",
    "Fri": "금",
    "Sat": "토",
    "Sun": "일",
}
WEEKDAY_ORDER = ["월", "화", "수", "목", "금", "토", "일"]
WEATHER_LABELS = {
    "Clear": "맑음",
    "Mainly Clear": "대체로 맑음",
    "Partly Cloudy": "부분적으로 흐림",
    "Cloudy": "흐림",
    "Fog": "안개",
    "Drizzle": "이슬비",
    "Rain": "비",
    "Heavy Rain": "강한 비",
    "Snow": "눈",
    "Heavy Snow": "강한 눈",
    "Rain Showers": "소나기",
    "Heavy Rain Showers": "강한 소나기",
    "Thunderstorm": "뇌우",
    "Unknown": "알 수 없음",
}


st.set_page_config(page_title="학생식당 혼잡도 분석", layout="wide")
st.title("YOLO 기반 학생식당 혼잡도 분석")
st.caption("업로드한 영상을 분석하고, 촬영 시각 기준 날씨와 함께 혼잡 패턴을 확인합니다.")

geolocation_component = st.components.v2.component(
    "browser_geolocation",
    html="""
    <div id="status" style="font-size: 0.95rem; color: var(--text-color, #666);"></div>
    """,
    js="""
    let lastHandledRequestId = null;

    export default function(component) {
      const { data, setStateValue, parentElement } = component;
      if (!parentElement) {
        return;
      }

      const status = parentElement.querySelector("#status");
      const requestId = data?.requestId ?? 0;

      if (!requestId || requestId === lastHandledRequestId) {
        return;
      }
      lastHandledRequestId = requestId;

      if (!navigator.geolocation) {
        status.innerText = "이 브라우저는 위치 정보를 지원하지 않습니다.";
        setStateValue("error", "이 브라우저는 위치 정보를 지원하지 않습니다.");
        return;
      }

      status.innerText = "브라우저 위치 권한을 요청하는 중입니다...";
      navigator.geolocation.getCurrentPosition(
        (position) => {
          status.innerText = "현재 위치를 가져왔습니다.";
          setStateValue("location", {
            latitude: Number(position.coords.latitude.toFixed(6)),
            longitude: Number(position.coords.longitude.toFixed(6)),
            requestId,
          });
          setStateValue("error", null);
        },
        (error) => {
          const messages = {
            1: "브라우저 위치 권한이 거부되었습니다.",
            2: "현재 위치를 확인할 수 없습니다.",
            3: "위치 요청 시간이 초과되었습니다.",
          };
          const message = messages[error.code] || "현재 위치를 가져오지 못했습니다.";
          status.innerText = message;
          setStateValue("error", message);
        },
        { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
      );
    }
    """,
)


def fetch_region_label(latitude: float, longitude: float) -> str:
    url = "https://nominatim.openstreetmap.org/reverse"
    params = {
        "format": "jsonv2",
        "lat": latitude,
        "lon": longitude,
        "zoom": 14,
        "addressdetails": 1,
        "accept-language": "ko",
    }
    headers = {"User-Agent": "People_Boom/1.0"}

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        payload = response.json()
    except requests.RequestException:
        return ""

    address = payload.get("address", {})
    parts = [
        address.get("country"),
        address.get("state"),
        address.get("province"),
        address.get("city"),
        address.get("municipality"),
        address.get("county"),
        address.get("city_district"),
        address.get("district"),
        address.get("suburb"),
        address.get("borough"),
        address.get("neighbourhood"),
        address.get("quarter"),
        address.get("town"),
        address.get("village"),
    ]
    deduped_parts: list[str] = []
    for part in parts:
        if part and part not in deduped_parts:
            deduped_parts.append(part)

    region = " ".join(deduped_parts)
    if region:
        return region

    display_name = payload.get("display_name", "")
    if display_name:
        return display_name.split(",")[0].strip()
    return ""


def apply_geolocation_result() -> None:
    result = geolocation_component(
        key="browser_geolocation_component",
        data={"requestId": st.session_state.get("gps_request_id", 0)},
        default={"location": None, "error": None},
        height="content",
        on_location_change=lambda: None,
        on_error_change=lambda: None,
    )

    if result.error:
        st.session_state["gps_feedback"] = result.error
        st.session_state["gps_request_pending"] = False
        return

    location = result.location
    if not location:
        return

    request_id = location.get("requestId")
    if request_id != st.session_state.get("gps_request_id"):
        return

    latitude = location.get("latitude")
    longitude = location.get("longitude")
    if latitude is None or longitude is None:
        st.session_state["gps_feedback"] = "위치 값을 해석하지 못했습니다."
        st.session_state["gps_request_pending"] = False
        return

    st.session_state["latitude"] = float(latitude)
    st.session_state["longitude"] = float(longitude)
    st.session_state["location_label"] = fetch_region_label(
        st.session_state["latitude"],
        st.session_state["longitude"],
    )
    if st.session_state["location_label"]:
        st.session_state["gps_feedback"] = "현재 위치와 지역 정보를 반영했습니다."
    else:
        st.session_state["gps_feedback"] = "현재 위치는 반영했지만 지역명은 찾지 못했습니다."
    st.session_state["gps_request_pending"] = False


def load_all_csv_files() -> pd.DataFrame:
    csv_files = sorted(list(DATA_DIR.glob("*.csv")) + list(OUTPUT_DIR.glob("*.csv")))
    if not csv_files:
        return pd.DataFrame()

    frames = [pd.read_csv(path) for path in csv_files]
    merged = pd.concat(frames, ignore_index=True)
    merged["datetime"] = pd.to_datetime(merged["date"] + " " + merged["time"])
    merged["time_slot"] = merged["datetime"].dt.strftime("%H:%M")
    merged["weekday_label"] = merged["weekday"].astype(str).map(WEEKDAY_LABELS).fillna(merged["weekday"].astype(str))
    merged["weekday_label"] = pd.Categorical(merged["weekday_label"], categories=WEEKDAY_ORDER, ordered=True)
    if "weather" in merged.columns:
        merged["weather_label"] = merged["weather"].map(WEATHER_LABELS).fillna(merged["weather"])
    return merged


def render_summary(df: pd.DataFrame) -> None:
    summary = build_summary(df)
    cols = st.columns(4)
    cols[0].metric("분석 구간 수", summary["records"])
    cols[1].metric("평균 인원 수", summary["average_count"])
    cols[2].metric("최대 인원 수", summary["max_count"])
    cols[3].metric("최대 혼잡 시각", summary["peak_time"])


def render_dashboard(df: pd.DataFrame) -> None:
    render_summary(df)

    least_busy = df.groupby("time_slot", as_index=False)["count"].mean().sort_values("count").head(3)
    st.subheader("추천 시간대")
    st.dataframe(
        least_busy.rename(columns={"time_slot": "추천 시간", "count": "평균 인원 수"}),
        use_container_width=True,
        hide_index=True,
    )

    time_fig = px.line(
        df.sort_values("datetime"),
        x="datetime",
        y="count",
        color="source" if "source" in df.columns else None,
        title="시간대별 인원 수 추이",
        labels={"datetime": "시각", "count": "인원 수", "source": "데이터 이름"},
        markers=True,
    )
    st.plotly_chart(time_fig, use_container_width=True)

    weekday_avg = df.groupby("weekday_label", as_index=False, observed=True)["count"].mean().dropna()
    weekday_fig = px.bar(
        weekday_avg,
        x="weekday_label",
        y="count",
        title="요일별 평균 인원 수",
        labels={"weekday_label": "요일", "count": "평균 인원 수"},
    )
    st.plotly_chart(weekday_fig, use_container_width=True)

    weekly_heat = (
        df.groupby(["weekday_label", "time_slot"], as_index=False, observed=True)["count"].mean().pivot(
            index="weekday_label", columns="time_slot", values="count"
        )
    )
    heat_fig = px.imshow(
        weekly_heat,
        aspect="auto",
        title="주간 혼잡도 히트맵",
        labels={"x": "시간대", "y": "요일", "color": "평균 인원 수"},
    )
    st.plotly_chart(heat_fig, use_container_width=True)

    peak_by_weekday = df.loc[df.groupby("weekday_label", observed=True)["count"].idxmax(), ["weekday_label", "time", "count"]]
    st.subheader("요일별 최대 혼잡 시각")
    st.dataframe(
        peak_by_weekday.rename(columns={"weekday_label": "요일", "time": "최대 혼잡 시각", "count": "최대 인원 수"}),
        use_container_width=True,
        hide_index=True,
    )

    if "weather_label" in df.columns and df["weather_label"].notna().any():
        weather_avg = df.dropna(subset=["weather_label"]).groupby("weather_label", as_index=False)["count"].mean()
        weather_fig = px.bar(
            weather_avg,
            x="weather_label",
            y="count",
            title="날씨별 평균 인원 수",
            labels={"weather_label": "날씨", "count": "평균 인원 수"},
        )
        st.plotly_chart(weather_fig, use_container_width=True)

        if "temperature_c" in df.columns and df["temperature_c"].notna().any():
            temp_fig = px.scatter(
                df.dropna(subset=["temperature_c"]),
                x="temperature_c",
                y="count",
                color="weather_label",
                title="기온과 인원 수 관계",
                labels={"temperature_c": "기온(°C)", "count": "인원 수", "weather_label": "날씨"},
            )
            st.plotly_chart(temp_fig, use_container_width=True)

    st.subheader("원본 분석 데이터")
    display_df = df.rename(
        columns={
            "source": "데이터 이름",
            "date": "날짜",
            "weekday_label": "요일",
            "time": "시각",
            "count": "인원 수",
            "weather_label": "날씨",
            "temperature_c": "기온(°C)",
            "precipitation_mm": "강수량(mm)",
        }
    )
    visible_columns = [
        "데이터 이름",
        "날짜",
        "요일",
        "시각",
        "인원 수",
        "날씨",
        "기온(°C)",
        "강수량(mm)",
    ]
    visible_columns = [column for column in visible_columns if column in display_df.columns]
    st.dataframe(
        display_df[visible_columns].sort_values(["날짜", "시각"]),
        use_container_width=True,
        hide_index=True,
    )


def render_live_analysis(options: AnalysisOptions) -> None:
    st.subheader("실시간 분석")
    progress_bar = st.progress(0, text="분석 준비 중...")
    frame_col, chart_col = st.columns([1.4, 1])
    frame_placeholder = frame_col.empty()
    stat_cols = frame_col.columns(3)
    current_time_metric = stat_cols[0].empty()
    current_count_metric = stat_cols[1].empty()
    processed_metric = stat_cols[2].empty()
    chart_placeholder = chart_col.empty()

    rows: list[dict] = []
    chart_rows: list[dict[str, object]] = []

    for item in stream_video_analysis(options):
        row = item["row"]
        rows.append(row)
        observed_at = item["observed_at"]
        chart_rows.append({"Time": observed_at.strftime("%H:%M:%S"), "Count": item["count"]})
        chart_df = pd.DataFrame(chart_rows)

        frame_rgb = cv2.cvtColor(item["frame"], cv2.COLOR_BGR2RGB)
        frame_placeholder.image(
            frame_rgb,
            caption=f"분석 시각 {observed_at.strftime('%Y-%m-%d %H:%M:%S')}",
            use_container_width=True,
        )
        current_time_metric.metric("현재 시각", observed_at.strftime("%H:%M:%S"))
        current_count_metric.metric("탐지 인원", item["count"])
        processed_metric.metric("처리 구간 수", len(rows))
        progress_bar.progress(int(item["progress"] * 100), text=f"분석 중... {item['progress'] * 100:.0f}%")

        live_chart = go.Figure()
        live_chart.add_trace(
            go.Scatter(
                x=chart_df["Time"],
                y=chart_df["Count"],
                mode="lines+markers",
                name="인원 수",
            )
        )
        live_chart.update_layout(
            title="실시간 인원 수 그래프",
            xaxis_title="시각",
            yaxis_title="인원 수",
            margin=dict(l=20, r=20, t=50, b=20),
        )
        chart_placeholder.plotly_chart(live_chart, use_container_width=True)

    if not rows:
        raise ValueError("분석 가능한 프레임이 없습니다.")

    result_df = pd.DataFrame(rows)
    save_analysis(result_df)
    progress_bar.progress(100, text="분석 완료")
    st.success("영상 분석과 CSV 저장이 완료되었습니다.")


st.session_state.setdefault("latitude", DEFAULT_LATITUDE)
st.session_state.setdefault("longitude", DEFAULT_LONGITUDE)
st.session_state.setdefault("gps_request_pending", False)
st.session_state.setdefault("gps_feedback", "")
st.session_state.setdefault("location_label", "")
st.session_state.setdefault("gps_request_id", 0)

if st.session_state["gps_request_pending"]:
    apply_geolocation_result()

uploaded_video = None
capture_date = DEFAULT_CAPTURE_DATE
interval = DEFAULT_INTERVAL
source_name = DEFAULT_SOURCE_NAME
analyze_clicked = False

with st.sidebar:
    st.header("영상 분석")
    uploaded_video = st.file_uploader("학생식당 영상 업로드", type=["mp4", "avi", "mov", "mkv"])
    capture_date = st.text_input("촬영 시작 시각", value=DEFAULT_CAPTURE_DATE)
    interval = st.selectbox("샘플링 간격(초)", [5, 10, 30, 60], index=1)
    if st.button("현재 위치 불러오기"):
        st.session_state["gps_request_pending"] = True
        st.session_state["gps_request_id"] += 1
        st.session_state["gps_feedback"] = "브라우저 위치 권한을 확인하는 중입니다."
        st.session_state["location_label"] = ""
    latitude = st.number_input("학교 위도", format="%.6f", key="latitude")
    longitude = st.number_input("학교 경도", format="%.6f", key="longitude")
    if st.session_state["gps_feedback"]:
        st.caption(st.session_state["gps_feedback"])
    if st.session_state["location_label"]:
        st.caption(f"현재 위치: {st.session_state['location_label']}")
    source_name = st.text_input("데이터 이름", value=DEFAULT_SOURCE_NAME)
    analyze_clicked = st.button("영상 분석 시작", type="primary")
if analyze_clicked:
    if uploaded_video is None:
        st.warning("먼저 분석할 영상을 업로드해 주세요.")
    else:
        video_path = TEMP_DIR / uploaded_video.name
        video_path.write_bytes(uploaded_video.getbuffer())
        options = AnalysisOptions(
            video_path=video_path,
            capture_date=datetime.strptime(capture_date, "%Y-%m-%d %H:%M:%S"),
            interval_seconds=interval,
            latitude=latitude,
            longitude=longitude,
            source_name=source_name,
        )
        render_live_analysis(options)

dashboard_df = load_all_csv_files()
if dashboard_df.empty:
    st.info("표시할 분석 데이터가 없습니다. 영상을 분석하거나 CSV를 추가해 주세요.")
else:
    render_dashboard(dashboard_df)
