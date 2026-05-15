import streamlit as st
import requests
import json
import pandas as pd
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Retail Risk & Recommendation System",
    page_icon="🛍️",
    layout="wide"
)

# Title
st.title("🛍️ Retail Risk & Recommendation System")
st.markdown("---")

# Sidebar for API configuration
st.sidebar.header("⚙️ Configuration")
api_url = st.sidebar.text_input("API URL", value="http://localhost:8000")
st.sidebar.markdown("---")
st.sidebar.info("Enter your Azure API URL or use localhost")

# Initialize session state
if 'risk_result' not in st.session_state:
    st.session_state.risk_result = None
if 'rec_result' not in st.session_state:
    st.session_state.rec_result = None

# Function to call API
def call_api(endpoint, payload):
    try:
        response = requests.post(f"{api_url}/{endpoint}", json=payload, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"Connection Error: {e}")
        return None

# Main content - Two columns
col1, col2 = st.columns(2)

# Column 1: Credit Risk Assessment
with col1:
    st.header("📊 Credit Risk Assessment")
    st.markdown("Predict BNPL default risk for customers")
    
    with st.form("risk_form"):
        user_id = st.number_input("User ID", min_value=1, value=123)
        repayment_ratio = st.slider("Repayment Ratio", 0.0, 1.0, 0.85, 0.01)
        total_transactions = st.number_input("Total Transactions", min_value=0, value=15)
        age = st.number_input("Age", min_value=18, max_value=100, value=35)
        account_age_days = st.number_input("Account Age (days)", min_value=0, value=365)
        
        submitted = st.form_submit_button("🔍 Predict Risk", use_container_width=True)
        
        if submitted:
            payload = {
                "user_id": int(user_id),
                "repayment_ratio": repayment_ratio,
                "total_transactions": int(total_transactions),
                "age": int(age),
                "account_age_days": int(account_age_days)
            }
            result = call_api("predict/risk", payload)
            st.session_state.risk_result = result
    
    # Display risk result
    if st.session_state.risk_result:
        result = st.session_state.risk_result
        st.markdown("---")
        st.subheader("📈 Risk Assessment Result")
        
        # Risk score with color coding
        risk_score = result['risk_score']
        risk_level = result['risk_level']
        
        if risk_level == "Low Risk":
            color = "green"
            icon = "✅"
        elif risk_level == "Medium Risk":
            color = "orange"
            icon = "⚠️"
        else:
            color = "red"
            icon = "🔴"
        
        st.markdown(f"""
        <div style='padding: 20px; border-radius: 10px; background-color: #f0f2f6;'>
            <h2 style='color: {color};'>{icon} {risk_level}</h2>
            <p style='font-size: 24px;'><b>Risk Score:</b> {risk_score}</p>
            <p><b>Recommendation:</b> {result['recommendation']}</p>
            <p><b>User ID:</b> {result['user_id']}</p>
            <p><b>Timestamp:</b> {result['timestamp']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Gauge chart for risk score
        st.progress(risk_score)
        st.caption(f"Risk Score: {risk_score*100:.1f}%")

# Column 2: Product Recommendations
with col2:
    st.header("🎁 Product Recommendations")
    st.markdown("Personalized product recommendations for customers")
    
    with st.form("rec_form"):
        rec_user_id = st.number_input("User ID for Recommendations", min_value=1, value=123)
        num_recs = st.slider("Number of Recommendations", 1, 10, 5)
        
        rec_submitted = st.form_submit_button("🎯 Get Recommendations", use_container_width=True)
        
        if rec_submitted:
            payload = {
                "user_id": int(rec_user_id),
                "num_recommendations": int(num_recs)
            }
            result = call_api("recommend", payload)
            st.session_state.rec_result = result
    
    # Display recommendations
    if st.session_state.rec_result:
        result = st.session_state.rec_result
        st.markdown("---")
        st.subheader(f"🎯 Top {len(result['recommendations'])} Recommendations")
        
        # Create dataframe for recommendations
        rec_df = pd.DataFrame(result['recommendations'])
        
        # Display as cards
        for idx, rec in enumerate(result['recommendations'], 1):
            with st.container():
                col_a, col_b, col_c = st.columns([3, 2, 1])
                with col_a:
                    st.markdown(f"**{idx}. {rec['name']}**")
                    st.caption(f"Category: {rec['category']}")
                with col_b:
                    st.markdown(f"Score: {rec['score']}")
                with col_c:
                    st.markdown(f"Product ID: {rec['product_id']}")
                st.markdown("---")

# Third section: Model Metrics
st.markdown("---")
st.header("📊 Model Performance Metrics")

col3, col4, col5 = st.columns(3)

# Fetch metrics from API
try:
    response = requests.get(f"{api_url}/metrics", timeout=5)
    if response.status_code == 200:
        metrics = response.json()
        
        with col3:
            st.metric("Credit Risk Accuracy", f"{metrics.get('accuracy', 0.88)*100:.1f}%")
            st.metric("ROC-AUC", f"{metrics.get('roc_auc', 0.85):.2f}")
        
        with col4:
            st.metric("Recall (Defaults Caught)", f"{metrics.get('recall', 0.88)*100:.1f}%")
            st.metric("Precision", f"{metrics.get('precision', 0.82)*100:.1f}%")
        
        with col5:
            st.metric("Rec. Engine RMSE", "0.135")
            st.metric("Coverage", "6.4%")
except:
    st.warning("Metrics endpoint not available. Start the API first.")

# Health check status
st.markdown("---")
st.header("🔧 System Status")

try:
    health = requests.get(f"{api_url}/health", timeout=2)
    if health.status_code == 200:
        st.success(f"✅ API is healthy - {health.json()['timestamp']}")
    else:
        st.error("❌ API is not responding")
except:
    st.error("❌ Cannot connect to API. Make sure it's running at: " + api_url)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <p>Retail Risk & Recommendation System | Built with FastAPI + Streamlit | Deployed on Azure</p>
</div>
""", unsafe_allow_html=True)
