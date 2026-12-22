"""Public teaching demo. No uploads, private files or external inference."""
import streamlit as st

from evaluation import evaluate
from specimens import demo_data

st.set_page_config(page_title="PrecisionFit | Validation lab", layout="wide")
st.title("PrecisionFit · Validation lab")
st.caption("Synthetic example · 36 specimens · 12 geometries · no experimental data")


@st.cache_data(show_spinner="Fitting models on the synthetic data…")
def experiment():
    return evaluate(demo_data())


scores, predictions = experiment()
task = st.radio("Hold out", ["Geometry", "Specimen"], horizontal=True)
st.write("The entire angle and height pair is absent from training." if task == "Geometry"
         else "The test specimen is unseen, but other specimens share its geometry.")
selection = scores.loc[scores.split == task].set_index("model").drop(columns="split")
model = st.selectbox("Inspect a model", selection.index.tolist())
row = selection.loc[model]
for col, metric, label in zip(st.columns(3), ["MAE_N", "RMSE_N", "R2"], ["MAE (N)", "RMSE (N)", "R²"]):
    col.metric(label, f"{row[metric]:.3f}")
left, right = st.columns(2)
left.subheader("Held-out scores")
left.dataframe(selection.round(3), width="stretch")
left.caption("Compare each model with the training mean. A negative R² indicates large errors "
             "relative to the full evaluation set's variance.")
right.subheader("Residuals by observed force")
points = predictions[(predictions.split == task) & (predictions.model == model)]
right.scatter_chart(points, x="actual_N", y="residual_N", color="#006A60", height=270)
right.caption("A positive residual means the model underestimated force.")
st.download_button("Download synthetic predictions", points.to_csv(index=False),
                   file_name="synthetic-predictions.csv", mime="text/csv")
