
import streamlit as st
import pandas as pd
import numpy as np
import joblib
import tensorflow as tf
from datetime import date
from math import ceil

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Kaizen Smart Paint Estimator",
    page_icon="🎨",
    layout="wide"
)

# =====================================================
# CUSTOM DESIGN
# =====================================================

st.markdown("""
<style>
.main {
    background-color: #f4f7fa;
}
.stButton button {
    border-radius: 8px;
    font-weight: 600;
}
h1 {
    color: #071B50;
}
h2, h3 {
    color: #1263A5;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# LOAD MODELS
# =====================================================

@st.cache_resource
def load_models():
    preprocessor = joblib.load("preprocessor.pkl")
    linear_model = joblib.load("linear_regression.pkl")
    deep_model = tf.keras.models.load_model(
        "dense_neural_network.keras"
    )
    return preprocessor, linear_model, deep_model

try:
    preprocessor, linear_model, deep_model = load_models()
except Exception as e:
    st.error(f"Unable to load trained models: {e}")
    st.stop()

# =====================================================
# PRODUCT CATALOGUE
# =====================================================

PRODUCTS = {
    "Neo Interior Plastic Emulsion": {
        "size": 16,
        "mrp": 20261
    },
    "Neo Exterior Plastic Emulsion": {
        "size": 16,
        "mrp": 24382
    },
    "Neo Primer": {
        "size": 16,
        "mrp": 14014
    },
    "Neo Glossy Enamel": {
        "size": 3.64,
        "mrp": 4980
    },
    "Neo Matt Enamel": {
        "size": 3.64,
        "mrp": 7137
    }
}

# =====================================================
# SESSION STATE
# =====================================================

if "step" not in st.session_state:
    st.session_state.step = 1

if "estimate" not in st.session_state:
    st.session_state.estimate = None

# =====================================================
# HEADER
# =====================================================

st.title("🎨 Kaizen Smart Paint Estimator")

st.markdown(
    "### Intelligent Paint Consumption, Wastage & Cost Estimation"
)

st.divider()

# =====================================================
# PROGRESS
# =====================================================

step = st.session_state.step

st.progress(step / 5)

st.caption(f"STEP {step} OF 5")

# =====================================================
# STEP 1 - PROJECT DETAILS
# =====================================================

if step == 1:

    st.header("1. Project Details")

    with st.form("project_form"):

        project_type = st.selectbox(
            "Project Type *",
            ["Residential", "Commercial"]
        )

        customer = st.text_input(
            "Customer / Company Name *"
        )

        reference = st.text_input(
            "Project Reference"
        )

        project_date = st.date_input(
            "Project Date *",
            value=date.today()
        )

        submitted = st.form_submit_button(
            "Next →",
            use_container_width=True
        )

        if submitted:

            if not customer.strip():
                st.error("Customer name is required.")

            else:
                st.session_state.project_type = project_type
                st.session_state.customer = customer
                st.session_state.reference = reference
                st.session_state.project_date = project_date

                st.session_state.step = 2
                st.rerun()

# =====================================================
# STEP 2 - SURFACE DETAILS
# =====================================================

elif step == 2:

    st.header("2. Surface Details")

    with st.form("surface_form"):

        surface = st.selectbox(
            "Surface Material *",
            ["Plaster", "Concrete", "Gypsum Board"]
        )

        condition = st.selectbox(
            "Surface Condition *",
            ["Fresh Wall Paint", "Repaint"]
        )

        area = st.number_input(
            "Total Wall Area (Square Feet) *",
            min_value=1.0,
            value=1000.0,
            step=100.0
        )

        submitted = st.form_submit_button(
            "Next →",
            use_container_width=True
        )

        if submitted:

            st.session_state.surface = surface
            st.session_state.condition = condition
            st.session_state.area = area

            st.session_state.step = 3
            st.rerun()

    if st.button("← Previous"):
        st.session_state.step = 1
        st.rerun()

# =====================================================
# STEP 3 - PAINT SELECTION
# =====================================================

elif step == 3:

    st.header("3. Paint Selection")

    with st.form("paint_form"):

        product = st.selectbox(
            "Kaizen Paint Product *",
            list(PRODUCTS.keys())
        )

        coats = st.selectbox(
            "Number of Coats *",
            [1, 2, 3]
        )

        submitted = st.form_submit_button(
            "Next →",
            use_container_width=True
        )

        if submitted:

            st.session_state.product = product
            st.session_state.coats = coats

            st.session_state.step = 4
            st.rerun()

    if st.button("← Previous"):
        st.session_state.step = 2
        st.rerun()

# =====================================================
# STEP 4 - PRIMER & APPLICATION
# =====================================================

elif step == 4:

    st.header("4. Primer & Application")

    if st.session_state.condition == "Fresh Wall Paint":

        primer = "Yes"

        st.info(
            "Primer is automatically selected because this is a fresh wall."
        )

    else:

        primer = st.radio(
            "Primer Required *",
            ["Yes", "No"]
        )

    if st.session_state.product in [
        "Neo Glossy Enamel",
        "Neo Matt Enamel"
    ]:

        methods = ["Brush", "Roller", "Spray"]

    else:

        methods = ["Brush", "Roller"]

    method = st.selectbox(
        "Application Method *",
        methods
    )

    if st.button("Next →", type="primary", use_container_width=True):

        st.session_state.primer = primer
        st.session_state.method = method

        st.session_state.step = 5
        st.rerun()

    if st.button("← Previous"):
        st.session_state.step = 3
        st.rerun()

# =====================================================
# STEP 5 - REVIEW & ESTIMATE
# =====================================================

elif step == 5:

    st.header("5. Review & Estimate")

    st.subheader("Project Summary")

    project_data = {
        "Project Type": st.session_state.project_type,
        "Customer": st.session_state.customer,
        "Project Reference": st.session_state.reference or "Not provided",
        "Project Date": str(st.session_state.project_date),
        "Surface": st.session_state.surface,
        "Condition": st.session_state.condition,
        "Area": f"{st.session_state.area:,.2f} sq ft",
        "Paint Product": st.session_state.product,
        "Number of Coats": st.session_state.coats,
        "Primer": st.session_state.primer,
        "Application Method": st.session_state.method
    }

    st.dataframe(
        pd.DataFrame(
            list(project_data.items()),
            columns=["Project Detail", "Selection"]
        ),
        use_container_width=True,
        hide_index=True
    )

    if st.button(
        "Calculate Paint Estimate",
        type="primary",
        use_container_width=True
    ):

        input_data = pd.DataFrame([{
            "Project_Type": st.session_state.project_type,
            "Surface_Material": st.session_state.surface,
            "Surface_Condition": st.session_state.condition,
            "Area_SqFt": st.session_state.area,
            "Paint_Product": st.session_state.product,
            "Number_of_Coats": st.session_state.coats,
            "Primer_Used": st.session_state.primer,
            "Application_Method": st.session_state.method
        }])

        processed = preprocessor.transform(input_data)
        processed = processed.astype("float32")

        deep_prediction = deep_model.predict(
            processed,
            verbose=0
        )[0]

        linear_prediction = linear_model.predict(
            processed
        )[0]

        # Best model selected during evaluation
        consumption = max(float(deep_prediction[0]), 0)
        wastage = max(float(linear_prediction[1]), 0)

        product = st.session_state.product

        pack_size = PRODUCTS[product]["size"]
        mrp = PRODUCTS[product]["mrp"]

        total_quantity = consumption + wastage

        packs_required = ceil(
            total_quantity / pack_size
        )

        estimated_cost = packs_required * mrp

        st.session_state.estimate = {
            "consumption": consumption,
            "wastage": wastage,
            "total": total_quantity,
            "packs": packs_required,
            "cost": estimated_cost,
            "pack_size": pack_size,
            "mrp": mrp
        }

    # DISPLAY RESULTS

    if st.session_state.estimate is not None:

        result = st.session_state.estimate

        st.divider()

        st.success("Paint estimate generated successfully!")

        st.subheader("AI Prediction Results")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Paint Consumption",
            f"{result['consumption']:.2f} L"
        )

        col2.metric(
            "Paint Wastage",
            f"{result['wastage']:.2f} L"
        )

        col3.metric(
            "Total Quantity",
            f"{result['total']:.2f} L"
        )

        st.subheader("Packaging & Cost Estimation")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Pack Size",
            f"{result['pack_size']} L"
        )

        col2.metric(
            "Packs Required",
            result["packs"]
        )

        col3.metric(
            "MRP Per Pack",
            f"PKR {result['mrp']:,}"
        )

        st.markdown("### Estimated Paint Purchase Cost")

        st.title(
            f"PKR {result['cost']:,.2f}"
        )

        st.caption(
            "Cost is based on the selected product's supplied MRP."
        )

        st.warning(
            "Primer is not included in the separate cost calculation. "
            "Labour, transport, taxes and discounts are also excluded."
        )

        st.info(
            "This is an AI-based estimate. Actual project requirements "
            "may vary."
        )

    if st.button("← Previous"):
        st.session_state.step = 4
        st.rerun()

    if st.button("Start New Estimate"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "Kaizen Smart Paint Estimator | Group G04 | "
    "Business Intelligence & Analytics"
)
