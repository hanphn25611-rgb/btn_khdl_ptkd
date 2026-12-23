"""Dashboard Streamlit: Dự đoán khách hàng rời bỏ (BankChurners).

Chạy từ thư mục gốc dự án:
    streamlit run app/app.py

Cần chạy xong notebook 01 đến 03 để có các file dữ liệu và kết quả.
Phân nhóm khách hàng: Xanh (an toàn), Vàng (có nguy cơ rời bỏ), Đỏ (nguy cơ cao).
"""
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Customer Churn Dashboard", layout="wide")

BASE = Path(__file__).resolve().parent.parent
DATA, REPORTS, MODELS = BASE / "data", BASE / "reports", BASE / "models"

SEGMENTS = ["Xanh", "Vàng", "Đỏ"]
COLORS = {"Xanh": "#2E9E5B", "Vàng": "#F2B01E", "Đỏ": "#D64545"}
LABELS = {"Xanh": "Xanh: an toàn", "Vàng": "Vàng: có nguy cơ rời bỏ", "Đỏ": "Đỏ: nguy cơ cao"}
CAT_COLS = ["Gender", "Education_Level", "Marital_Status", "Income_Category", "Card_Category"]


@st.cache_data
def load_scored() -> pd.DataFrame:
    return pd.read_csv(DATA / "scored_customers.csv", encoding="utf-8-sig")


@st.cache_data
def load_report(name: str):
    path = REPORTS / name
    return pd.read_csv(path, encoding="utf-8-sig") if path.exists() else None


def load_meta() -> dict:
    path = MODELS / "meta.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


if not (DATA / "scored_customers.csv").exists():
    st.error("Chưa có file `data/scored_customers.csv`. Hãy chạy lần lượt notebook 01, 02, 03 trước.")
    st.stop()

scored = load_scored()
meta = load_meta()
num_cols = [c for c in scored.columns
            if c not in CAT_COLS + ["CLIENTNUM", "Attrition_Flag", "churn_flag", "churn_probability",
                                    "segment", "nguon_diem"]]

# ---------------------------------------------------------------- Sidebar
st.sidebar.title("Customer Churn")
page = st.sidebar.radio("Trang", ["1. Customer Overview", "2. Churn Analysis", "3. Churn Prediction"])

st.sidebar.markdown("---")
st.sidebar.subheader("Bộ lọc")
card = st.sidebar.multiselect("Hạng thẻ", sorted(scored["Card_Category"].unique()),
                              default=sorted(scored["Card_Category"].unique()))
income = st.sidebar.multiselect("Nhóm thu nhập", sorted(scored["Income_Category"].unique()),
                                default=sorted(scored["Income_Category"].unique()))
gender = st.sidebar.multiselect("Giới tính", sorted(scored["Gender"].unique()),
                                default=sorted(scored["Gender"].unique()))
seg_filter = st.sidebar.multiselect("Nhóm rủi ro", SEGMENTS, default=SEGMENTS,
                                    format_func=lambda s: LABELS[s])

df = scored[
    scored["Card_Category"].isin(card)
    & scored["Income_Category"].isin(income)
    & scored["Gender"].isin(gender)
    & scored["segment"].isin(seg_filter)
]

st.sidebar.markdown("---")
st.sidebar.caption(
    f"Mô hình: {meta.get('model', 'chưa rõ')}  \n"
    f"Ngưỡng: Xanh ≤ {meta.get('t_low', 0.3):.0%}, "
    f"Vàng từ trên {meta.get('t_low', 0.3):.0%} đến {meta.get('t_high', 0.6):.0%}, "
    f"Đỏ > {meta.get('t_high', 0.6):.0%}"
)

if df.empty:
    st.warning("Không có khách hàng nào khớp bộ lọc. Hãy nới lỏng bộ lọc ở thanh bên.")
    st.stop()


def churn_rate_table(frame: pd.DataFrame, col: str) -> pd.DataFrame:
    g = frame.groupby(col)["churn_flag"].agg(rate="mean", n="size").reset_index()
    g["rate"] = g["rate"] * 100
    return g.sort_values("rate", ascending=False)


# ================================================================ Trang 1
if page.startswith("1"):
    st.title("Customer Overview")
    churn_rate = df["churn_flag"].mean()
    n_red, n_yellow = (df["segment"] == "Đỏ").sum(), (df["segment"] == "Vàng").sum()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Tổng khách hàng", f"{len(df):,}")
    c2.metric("Churn Rate (thực tế)", f"{churn_rate:.1%}")
    c3.metric("Retention Rate", f"{1 - churn_rate:.1%}")
    c4.metric("Nhóm Đỏ (nguy cơ cao)", f"{n_red:,}")
    c5.metric("Nhóm Vàng (có nguy cơ)", f"{n_yellow:,}")

    n_churned = int(df["churn_flag"].sum())
    d1, d2, _, _, _ = st.columns(5)
    d1.metric("Khách rời bỏ", f"{n_churned:,}")
    d2.metric("Khách còn lại", f"{len(df) - n_churned:,}")

    left, right = st.columns(2)
    with left:
        seg_count = df["segment"].value_counts().reindex(SEGMENTS).fillna(0).reset_index()
        seg_count.columns = ["segment", "so_khach"]
        fig = px.pie(seg_count, names="segment", values="so_khach", color="segment",
                     color_discrete_map=COLORS, hole=0.45, title="Cơ cấu khách hàng theo nhóm rủi ro")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        by_card = churn_rate_table(df, "Card_Category")
        fig = px.bar(by_card, x="Card_Category", y="rate", text=by_card["n"].map(lambda v: f"n={v}"),
                     title="Tỷ lệ churn thực tế (%) theo hạng thẻ", labels={"rate": "Churn Rate (%)"})
        st.plotly_chart(fig, use_container_width=True)

    by_income = churn_rate_table(df, "Income_Category")
    fig = px.bar(by_income, x="Income_Category", y="rate", text=by_income["n"].map(lambda v: f"n={v}"),
                 title="Tỷ lệ churn thực tế (%) theo nhóm thu nhập", labels={"rate": "Churn Rate (%)"})
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Churn Rate thực tế tính từ nhãn của bộ dữ liệu. Nhóm rủi ro (Xanh, Vàng, Đỏ) là kết quả dự đoán của mô hình.")

# ================================================================ Trang 2
elif page.startswith("2"):
    st.title("Churn Analysis")

    left, right = st.columns(2)
    with left:
        cat = st.selectbox("Chọn biến phân loại", CAT_COLS)
        t = churn_rate_table(df, cat)
        fig = px.bar(t, x=cat, y="rate", text=t["n"].map(lambda v: f"n={v}"),
                     title=f"Tỷ lệ churn (%) theo {cat}", labels={"rate": "Churn Rate (%)"})
        fig.add_hline(y=df["churn_flag"].mean() * 100, line_dash="dash", line_color="red")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        num = st.selectbox("Chọn biến số", num_cols, index=num_cols.index("Total_Trans_Ct")
                           if "Total_Trans_Ct" in num_cols else 0)
        fig = px.histogram(df, x=num, color="Attrition_Flag", barmode="overlay", opacity=0.6, nbins=40,
                           title=f"Phân phối {num} theo trạng thái khách hàng")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Yếu tố ảnh hưởng nhiều nhất")
    imp = load_report("feature_importance.csv")
    if imp is None:
        st.info("Chưa có `reports/feature_importance.csv`. Hãy chạy notebook 03.")
    else:
        top = imp.head(15).iloc[::-1]
        fig = px.bar(top, x="do_quan_trong", y="bien", orientation="h",
                     title="Top 15 biến quan trọng (permutation importance, ROC-AUC)",
                     labels={"do_quan_trong": "Mức giảm ROC-AUC khi xáo trộn biến", "bien": ""})
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Mức độ quan trọng cho biết mức liên quan trong mô hình, không phải quan hệ nhân quả.")

# ================================================================ Trang 3
else:
    st.title("Churn Prediction")

    st.subheader("Phân nhóm rủi ro")
    seg = df.groupby("segment").agg(so_khach=("CLIENTNUM", "count"),
                                    churn_thuc_te=("churn_flag", "mean"),
                                    xac_suat_tb=("churn_probability", "mean")).reindex(SEGMENTS).dropna(how="all")
    seg["churn_thuc_te"] = (seg["churn_thuc_te"] * 100).round(1)
    seg["xac_suat_tb"] = (seg["xac_suat_tb"] * 100).round(1)
    seg = seg.rename(columns={"so_khach": "Số khách", "churn_thuc_te": "Churn thực tế (%)",
                              "xac_suat_tb": "Xác suất dự đoán TB (%)"})
    seg.index = [LABELS[s] for s in seg.index]
    st.dataframe(seg, use_container_width=True)
    st.caption("Điểm rủi ro của khách thuộc tập train là xác suất ngoài fold, của khách thuộc tập test là xác suất "
               "từ mô hình đã huấn luyện trên tập train. Vì vậy điểm không bị lạc quan do mô hình đã học chính khách đó.")

    st.subheader("So sánh mô hình (tập test)")
    comp = load_report("model_comparison.csv")
    if comp is None:
        st.info("Chưa có `reports/model_comparison.csv`.")
    else:
        st.dataframe(comp, use_container_width=True)

    st.subheader("Danh sách khách hàng cần ưu tiên")
    pick = st.selectbox("Nhóm cần xem", ["Đỏ", "Vàng", "Xanh"], format_func=lambda s: LABELS[s])
    top_n = st.slider("Số khách hiển thị", 10, 200, 50, step=10)
    show_cols = ["CLIENTNUM", "churn_probability", "segment", "Card_Category", "Income_Category",
                 "Total_Trans_Ct", "Months_Inactive_12_mon", "Contacts_Count_12_mon", "Attrition_Flag", "nguon_diem"]
    show_cols = [c for c in show_cols if c in df.columns]
    lst = df[df["segment"] == pick].sort_values("churn_probability", ascending=False)[show_cols].head(top_n)
    st.dataframe(lst, use_container_width=True)
    st.download_button("Tải danh sách (CSV)", lst.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"khach_hang_nhom_{pick}.csv", mime="text/csv")

    st.subheader("Tra cứu một khách hàng")
    cid = st.number_input("Nhập CLIENTNUM", min_value=0, value=int(scored["CLIENTNUM"].iloc[0]), step=1)
    row = scored[scored["CLIENTNUM"] == cid]
    if row.empty:
        st.warning("Không tìm thấy mã khách hàng này.")
    else:
        r = row.iloc[0]
        st.markdown(f"**Nhóm rủi ro:** {LABELS[r['segment']]}  |  **Xác suất rời bỏ:** {r['churn_probability']:.1%}  "
                    f"|  **Nhãn thực tế:** {r['Attrition_Flag']}")
        st.dataframe(row.T.rename(columns={row.index[0]: "Giá trị"}), use_container_width=True)
