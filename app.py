import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="FSN Data Quality Dashboard", page_icon="🌿", layout="wide")

# Pastel green theme
st.markdown("""
<style>
.stApp { background: #F4FAF4; color: #294638; }
[data-testid="stSidebar"] { background: #E4F1E5; }
h1,h2,h3 { color: #315B45 !important; }
div[data-testid="stMetric"] {
 background: #FFFFFF; border: 1px solid #D5E7D8; padding: 16px;
 border-radius: 15px; box-shadow: 0 2px 8px rgba(54,93,66,.05);
}
.stTabs [data-baseweb="tab"] { background: #E5F1E6; border-radius: 10px 10px 0 0; }
.stTabs [aria-selected="true"] { background: #CDE5D0 !important; color: #244D37 !important; }
div[data-testid="stAlert"] { border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

# Values below are transcribed from the two supplied, year-specific Jupyter notebooks.
DATA = {
    2022: {
        "records": 60737, "attributes": 21, "train": 10345, "validation": 2587, "test": 3230,
        "accuracy": 72.92, "f1": 67.05, "balanced_accuracy": 67.58,
        "minority_recall": 55.66, "roc_auc": 76.97,
        "accuracy_change": 2.06, "f1_change": 1.46, "balanced_change": 0.85,
        "minority_change": -1.84, "roc_change": 0.93,
        "best_sequence": "RF → K-Means → DBSCAN → NN",
        "best_sequence_f1": 69.78,
        "model_sequence": "Random Forest → Neural Network",
        "notes": "The final evaluated model is Random Forest → Neural Network. The best tested full sequence and best comparative candidate were RF → K-Means → DBSCAN → NN."
    },
    2023: {
        "records": 61377, "attributes": 21, "train": 10470, "validation": 2618, "test": 3273,
        "accuracy": 74.12, "f1": 68.14, "balanced_accuracy": 68.31,
        "minority_recall": 55.14, "roc_auc": 77.17,
        "accuracy_change": 3.26, "f1_change": 2.55, "balanced_change": 1.58,
        "minority_change": -2.36, "roc_change": 1.13,
        "best_sequence": "RF → K-Means → DBSCAN → NN",
        "best_sequence_f1": 67.65,
        "model_sequence": "Random Forest → Neural Network",
        "notes": "The final evaluated model is Random Forest → Neural Network. Comparative candidates are validation-based recommendations and are not automatically the final tested model."
    }
}
years = [2022, 2023]
df = pd.DataFrame(DATA).T
df.index.name = "Year"

st.title("🌿 Food Security & Nutrition")
st.subheader("Data Quality Assessment Framework Dashboard")
st.caption("Comparative view of the 2022 and 2023 child nutrition datasets | Final outputs from FYP2 notebooks")

with st.sidebar:
    st.header("Dashboard Controls")
    year_choice = st.selectbox("Select dataset year", ["Both years", "2022", "2023"])
    st.markdown("---")
    st.caption("Data source: FYP2_Final_2022_2023_Visualization notebooks")
    st.caption("Target variable: STATUS PEMAKANAN")

selected_years = years if year_choice == "Both years" else [int(year_choice)]
view = df.loc[selected_years]
latest = DATA[selected_years[-1]]

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Dataset Profile", "Model Performance", "Year Comparison"])

with tab1:
    st.header("Project Overview")
    st.write("This dashboard presents the final assessment and model-evaluation outputs for the two annual datasets. Use the year selector in the sidebar to filter the dashboard.")
    cols = st.columns(4)
    cols[0].metric("Dataset records", f"{sum(DATA[y]['records'] for y in selected_years):,}" if len(selected_years)==2 else f"{latest['records']:,}")
    cols[1].metric("Years included", len(selected_years))
    cols[2].metric("Target variable", "STATUS PEMAKANAN")
    cols[3].metric("Final model", "RF → NN")
    st.markdown("### Final test performance")
    metric_df = pd.DataFrame({
        "Year": selected_years,
        "Accuracy": [DATA[y]["accuracy"] for y in selected_years],
        "F1-Macro": [DATA[y]["f1"] for y in selected_years],
        "Balanced Accuracy": [DATA[y]["balanced_accuracy"] for y in selected_years],
        "Minority Recall": [DATA[y]["minority_recall"] for y in selected_years],
        "ROC-AUC": [DATA[y]["roc_auc"] for y in selected_years]
    }).melt("Year", var_name="Metric", value_name="Score (%)")
    fig = px.bar(metric_df, x="Metric", y="Score (%)", color="Year", barmode="group",
                 color_discrete_sequence=["#9CCBA6", "#5E9B75"], text_auto=".2f")
    fig.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#F4FAF4", legend_title="Dataset year", yaxis_range=[0,100])
    st.plotly_chart(fig, use_container_width=True)
    st.info("Interpretation: 2023 recorded higher test accuracy, F1-Macro, balanced accuracy and ROC-AUC than 2022. Minority-class recall was slightly higher in 2022.")

with tab2:
    st.header("Dataset Profile")
    profile = pd.DataFrame({
        "Year": selected_years,
        "Original records": [DATA[y]["records"] for y in selected_years],
        "Original attributes": [DATA[y]["attributes"] for y in selected_years],
        "Training records": [DATA[y]["train"] for y in selected_years],
        "Validation records": [DATA[y]["validation"] for y in selected_years],
        "Testing records": [DATA[y]["test"] for y in selected_years],
    })
    st.dataframe(profile, use_container_width=True, hide_index=True)
    st.markdown("### Data quality assessment dimensions")
    dq = pd.DataFrame({
        "Dimension": ["Completeness", "Validity", "Consistency", "Timeliness", "Accuracy"],
        "Assessment approach": [
            "Identify missing or incomplete values",
            "Screen numerical values against defined validity rules",
            "Check rule-based consistency between related attributes",
            "Requires reliable timestamps or source update records",
            "Requires verified reference values or ground truth"
        ],
        "Status in study": [
            "Assessed", "Assessed", "Assessed", "Not independently verified", "Not independently verified"
        ]
    })
    st.dataframe(dq, use_container_width=True, hide_index=True)
    st.warning("The notebooks state that verified data accuracy and timeliness remain unassessed. Do not interpret rule-based screening as clinical validation.")

with tab3:
    st.header("Final Model Performance")
    chosen = pd.DataFrame({
        "Metric": ["Accuracy", "F1-Macro", "Balanced Accuracy", "Minority Recall", "ROC-AUC"],
        **{str(y): [DATA[y][k] for k in ["accuracy","f1","balanced_accuracy","minority_recall","roc_auc"]] for y in selected_years}
    })
    st.dataframe(chosen, use_container_width=True, hide_index=True)
    perf = chosen.melt("Metric", var_name="Year", value_name="Score (%)")
    fig = px.line(perf, x="Metric", y="Score (%)", color="Year", markers=True,
                  color_discrete_sequence=["#9CCBA6", "#5E9B75"])
    fig.update_layout(plot_bgcolor="#FFFFFF", paper_bgcolor="#F4FAF4", yaxis_range=[0,100])
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("### Final model configuration")
    st.write("- Model sequence: Random Forest → Neural Network")
    st.write("- Random Forest selected features: 6")
    st.write("- K-Means clustering: not applied in the final evaluated configuration")
    st.write("- Neural Network hidden layers: (128, 64)")
    st.write("- Learning rate: 0.001 | Activation: ReLU")
    st.write("- Imputation: Iterative | Feature set: Enhanced")
    st.markdown("### Model improvement from initial result")
    improvement = pd.DataFrame({
        "Metric": ["Accuracy", "F1-Macro", "Balanced Accuracy", "Minority Recall", "ROC-AUC"],
        **{str(y): [DATA[y][k] for k in ["accuracy_change","f1_change","balanced_change","minority_change","roc_change"]] for y in selected_years}
    })
    st.dataframe(improvement, use_container_width=True, hide_index=True)
    st.caption("Changes are percentage-point differences reported in the notebook's final research findings.")

with tab4:
    st.header("2022 vs 2023 Comparison")
    compare = pd.DataFrame({
        "Metric": ["Original records", "Test accuracy (%)", "F1-Macro (%)", "Balanced accuracy (%)", "Minority recall (%)", "ROC-AUC (%)"],
        "2022": [DATA[2022]["records"], DATA[2022]["accuracy"], DATA[2022]["f1"], DATA[2022]["balanced_accuracy"], DATA[2022]["minority_recall"], DATA[2022]["roc_auc"]],
        "2023": [DATA[2023]["records"], DATA[2023]["accuracy"], DATA[2023]["f1"], DATA[2023]["balanced_accuracy"], DATA[2023]["minority_recall"], DATA[2023]["roc_auc"]]
    })
    compare["Difference (2023 - 2022)"] = compare["2023"] - compare["2022"]
    st.dataframe(compare, use_container_width=True, hide_index=True)
    st.markdown("### Comparative sequence findings")
    for y in selected_years:
        st.markdown(f"**{y}:** {DATA[y]['notes']}")
        st.caption(f"Best sequence comparison result: {DATA[y]['best_sequence']} | Validation F1-Macro: {DATA[y]['best_sequence_f1']:.2f}%")
    st.markdown("### Research limitations")
    st.write("- The findings are exploratory and require independent external validation.")
    st.write("- The dataset represents a selected child-nutrition context; generalisation to other FSN domains requires further study.")
    st.write("- Missing or incomplete values may affect the reliability of the analysis.")
    st.write("- Numeric screening identifies suspicious values but does not establish clinical correctness.")
    st.write("- Class imbalance may influence performance, especially minority-class recall.")
    st.write("- Verified data accuracy and timeliness were not independently established.")

st.markdown("---")
st.caption("FYP2 | Data Quality Assessment Framework for Food Security and Nutrition")
