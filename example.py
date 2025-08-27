import streamlit as st
import pandas as pd
import pydeck as pdk
from datetime import datetime

st.set_page_config(page_title="🌍 실시간 지진 모니터링", layout="wide")

st.title("🌍 실시간 지진 모니터링 대시보드")
st.markdown("최근 30일 동안 발생한 전 세계 지진 데이터를 시각화합니다.")

@st.cache_data
def load_data():
    url = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_month.csv"
    df = pd.read_csv(url)

    # ▼ 시간: UTC 타임존 포함해 파싱
    df["time"] = pd.to_datetime(df["time"], utc=True)

    # ▼ 수치형 열 정리 (비어있으면 제외)
    df["mag"] = pd.to_numeric(df["mag"], errors="coerce")
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    df = df.dropna(subset=["mag", "latitude", "longitude", "time"])

    return df

data = load_data()

# 인터랙션 예시 (기존과 동일)
min_mag, max_mag = st.slider(
    "지진 규모(Magnitude) 범위 선택",
    float(data["mag"].min()), float(data["mag"].max()),
    (4.5, 7.0)
)
days = st.slider("며칠 이내 지진만 보기", 1, 30, 7)

# ▼ cutoff도 UTC-aware로
cutoff = pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=days)

filtered = data[
    (data["mag"] >= min_mag) &
    (data["mag"] <= max_mag) &
    (data["time"] > cutoff)
]

st.write(f"📊 현재 표시된 지진 개수: {len(filtered)}")

layer = pdk.Layer(
    "ScatterplotLayer",
    data=filtered,
    get_position=["longitude", "latitude"],
    get_color="[255, 140, 0, 160]",
    get_radius="mag * 10000",
    pickable=True,
)

view_state = pdk.ViewState(latitude=0, longitude=0, zoom=1.5)
st.pydeck_chart(
    pdk.Deck(
        layers=[layer],
        initial_view_state=view_state,
        tooltip={"text": "위치: {place}\n규모: {mag}"}
    )
)

with st.expander("📋 지진 데이터 상세보기"):
    st.dataframe(
        filtered[["time", "place", "mag", "depth"]].sort_values("time", ascending=False)
    )
