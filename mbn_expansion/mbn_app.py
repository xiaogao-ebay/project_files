import streamlit as st
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import os

st.set_page_config(page_title="MBN Expansion Predictor", layout="wide")
st.title("MBN Category Expansion Predictor")

@st.cache_data
def load_data(file_path):
    """Load and clean input data"""
    df = pd.read_csv(file_path)
    
    # Handle missing values - convert empty strings to NaN
    df['cgmb'] = pd.to_numeric(df['cgmb'], errors='coerce')
    
    # Filter out rows with missing BN_TYPE_CD or visits <= 0
    df = df.dropna(subset=['BN_TYPE_CD', 'cgmb'])
    df = df[df['visits'] > 0]
    
    return df.reset_index(drop=True)

def calculate_mbn_analysis(df):
    """Execute the complete MBN expansion analysis"""
    
    # Identify MBN vs non-MBN page types
    # Assuming MBN = categories with specific BN_TYPE_CD values
    # Non-MBN = all other types (NBN, CBN, VBN, FBN - excluding MBN if present)
    mbn_types = ['MBN']  # MBN page types
    non_mbn_types = ['NBN', 'CBN', 'VBN', 'FBN']  # Non-MBN types
    
    # Get all unique categories in the filtered data
    unique_categories = df['CATEGORY_ID'].unique()
    
    # Step 1: Calculate Eligible Visits (from non-MBN pages only)
    eligible_visits = {}
    for cat_id in unique_categories:
        cat_data = df[df['CATEGORY_ID'] == cat_id]
        non_mbn_data = cat_data[cat_data['BN_TYPE_CD'].isin(non_mbn_types)]
        eligible_visits[cat_id] = non_mbn_data['visits'].sum()
    
    # Step 2 & 3: Calculate observed MBN lift and global average
    delta_mbn_values = {}
    categories_with_mbn = []
    
    for cat_id in unique_categories:
        cat_data = df[df['CATEGORY_ID'] == cat_id]
        mbn_data = cat_data[cat_data['BN_TYPE_CD'].isin(mbn_types)]
        non_mbn_data = cat_data[cat_data['BN_TYPE_CD'].isin(non_mbn_types)]
        
        if len(mbn_data) > 0 and len(non_mbn_data) > 0:
            # This category has both MBN and non-MBN data
            categories_with_mbn.append(cat_id)
            
            baseline_gmb_per_visit = non_mbn_data['cgmb'].sum() / non_mbn_data['visits'].sum() if non_mbn_data['visits'].sum() > 0 else 0
            mbn_gmb_per_visit = mbn_data['cgmb'].sum() / mbn_data['visits'].sum() if mbn_data['visits'].sum() > 0 else 0
            
            delta_mbn = mbn_gmb_per_visit - baseline_gmb_per_visit
            delta_mbn_values[cat_id] = delta_mbn
    
    # Global average ΔMBN
    global_delta_mbn = np.mean(list(delta_mbn_values.values())) if delta_mbn_values else 0
    
    # Step 4 & 5: Calculate features and normalize
    features_list = []
    feature_category_ids = []
    category_levels = {}
    baseline_gmb_per_visit_dict = {}
    
    for cat_id in unique_categories:
        cat_data = df[df['CATEGORY_ID'] == cat_id]
        if len(cat_data) == 0:
            continue
            
        non_mbn_data = cat_data[cat_data['BN_TYPE_CD'].isin(non_mbn_types)]
        
        # Get category level (use first occurrence)
        cat_level = cat_data['CATEGORY_LEVEL'].iloc[0]
        category_levels[cat_id] = cat_level
        
        # Calculate features
        log_eligible_visits = np.log1p(eligible_visits.get(cat_id, 0))
        baseline_gmb_per_visit = non_mbn_data['cgmb'].sum() / non_mbn_data['visits'].sum() if non_mbn_data['visits'].sum() > 0 else 0
        baseline_gmb_per_visit_dict[cat_id] = baseline_gmb_per_visit
        
        features_list.append([log_eligible_visits, baseline_gmb_per_visit, cat_level])
        feature_category_ids.append(cat_id)
    
    features_array = np.array(features_list)
    
    # Standardize features
    scaler = StandardScaler()
    features_normalized = scaler.fit_transform(features_array)
    
    # Step 6: K-Means Clustering
    n_clusters = 3
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    cluster_assignments = kmeans.fit_predict(features_normalized)

    # Create cluster mapping
    cluster_map = {feature_category_ids[i]: int(cluster_assignments[i]) for i in range(len(feature_category_ids))}

    # Detect very small clusters and reassign their members to nearest other centroids
    from scipy.spatial.distance import cdist

    # cluster sizes
    cluster_sizes = {cid: 0 for cid in range(n_clusters)}
    for c in cluster_map.values():
        cluster_sizes[c] += 1

    total = len(feature_category_ids)
    # threshold: clusters smaller than this will be considered 'too small'
    threshold = max(3, int(0.01 * total))

    if any(size < threshold for size in cluster_sizes.values()):
        centers = kmeans.cluster_centers_
        # For each small cluster, reassign its members
        for small_cid, size in list(cluster_sizes.items()):
            if size >= threshold:
                continue
            # find members
            members = [cat for cat, cid in cluster_map.items() if cid == small_cid]
            if not members:
                continue
            # compute distances from each member to all centers
            for m in members:
                idx = feature_category_ids.index(m)
                vec = features_normalized[idx].reshape(1, -1)
                dists = cdist(vec, centers)[0]
                # exclude the small cluster itself by setting its distance to inf
                dists[small_cid] = np.inf
                # assign to nearest other cluster
                new_cid = int(np.argmin(dists))
                cluster_map[m] = new_cid
                cluster_sizes[small_cid] -= 1
                cluster_sizes[new_cid] += 1

    # Step 7: Calculate cluster-level predicted ΔMBN
    cluster_delta_mbn = {}
    mbn_count_in_cluster = {}
    
    for cluster_id in range(n_clusters):
        cluster_categories = [cat_id for cat_id, c_id in cluster_map.items() if c_id == cluster_id]
        mbn_in_cluster = [cat_id for cat_id in cluster_categories if cat_id in categories_with_mbn]
        
        mbn_count_in_cluster[cluster_id] = len(mbn_in_cluster)
        
        if len(mbn_in_cluster) > 0:
            cluster_delta_mbn[cluster_id] = np.mean([delta_mbn_values[cat_id] for cat_id in mbn_in_cluster])
        else:
            cluster_delta_mbn[cluster_id] = global_delta_mbn
    
    # Step 8, 9, 10: Calculate predictions and confidence
    results = []
    
    for cat_id in feature_category_ids:
        cluster_id = cluster_map[cat_id]
        cat_level = category_levels[cat_id]
        
        # Predicted ΔMBN
        predicted_delta_mbn = cluster_delta_mbn[cluster_id]
        
        # Expected gain
        expected_gain = predicted_delta_mbn * eligible_visits.get(cat_id, 0)
        
        # Confidence assignment
        eligible_traffic = eligible_visits.get(cat_id, 0)
        mbn_count = mbn_count_in_cluster[cluster_id]
        
        if eligible_traffic >= 5000 and mbn_count >= 3:
            confidence = "High"
        elif mbn_count >= 1:
            confidence = "Medium"
        else:
            confidence = "Low"
        
        results.append({
            'CATEGORY_ID': cat_id,
            'category_level': cat_level,
            'cluster_id': cluster_id,
            'eligible_visits': int(eligible_visits.get(cat_id, 0)),
            'predicted_delta_mbn': predicted_delta_mbn,
            'expected_gain': expected_gain,
            'confidence': confidence
        })
    
    return pd.DataFrame(results), global_delta_mbn, mbn_count_in_cluster

@st.cache_data
def run_analysis(file_content):
    """Run the MBN expansion analysis - cached to avoid rerunning on filters"""
    df = load_data(file_content)
    results_df, global_delta_mbn, mbn_count_in_cluster = calculate_mbn_analysis(df)
    return results_df, global_delta_mbn, mbn_count_in_cluster

# File upload section at the top
st.subheader("Upload Data")
uploaded_file = st.file_uploader("Choose input.csv file", type=['csv'])

if uploaded_file is None:
    st.info("👆 Please upload an input.csv file to get started")
    st.stop()

# Run analysis only after file is uploaded
with st.spinner("Loading and analyzing data..."):
    results_df, global_delta_mbn, mbn_count_in_cluster = run_analysis(uploaded_file)

# Display results
st.subheader("Analysis Results")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Global Avg ΔMBN", f"{global_delta_mbn:.4f}")
with col2:
    st.metric("Categories Analyzed", len(results_df))
with col3:
    high_confidence = len(results_df[results_df['confidence'] == 'High'])
    st.metric("High Confidence Targets", high_confidence)

st.divider()

# Filter and sort options
st.subheader("Filters")
col1, col2 = st.columns(2)

with col1:
    confidence_filter = st.multiselect(
        "Confidence Level",
        ["High", "Medium", "Low"],
        default=["High", "Medium", "Low"]
    )

with col2:
    available_levels = sorted(results_df['category_level'].unique())
    category_level_filter = st.multiselect(
        "Category Level",
        available_levels,
        default=available_levels
    )

sort_by = st.selectbox(
    "Sort By",
    ["expected_gain", "eligible_visits", "predicted_delta_mbn", "CATEGORY_ID"]
)

# Apply filters (no reanalysis, just subset the data)
filtered_results = results_df[
    (results_df['confidence'].isin(confidence_filter)) &
    (results_df['category_level'].isin(category_level_filter))
].sort_values(by=sort_by, ascending=False)

st.dataframe(
    filtered_results,
    use_container_width=True,
    column_config={
        'expected_gain': st.column_config.NumberColumn('Expected Gain', format="%.2f"),
        'predicted_delta_mbn': st.column_config.NumberColumn('Predicted ΔMBN', format="%.4f"),
        'eligible_visits': st.column_config.NumberColumn('Eligible Visits', format="%d"),
    }
)

# Download results
st.subheader("Export Results")
csv = filtered_results.to_csv(index=False)
st.download_button(
    label="Download Results as CSV",
    data=csv,
    file_name="mbn_predictions.csv",
    mime="text/csv"
)

# Cluster analysis
st.subheader("Cluster Analysis")
cluster_stats = filtered_results.groupby('cluster_id').agg({
    'CATEGORY_ID': 'count',
    'eligible_visits': ['sum', 'mean'],
    'predicted_delta_mbn': 'mean',
    'expected_gain': 'sum'
}).round(2)

st.dataframe(cluster_stats, use_container_width=True)

# Distribution charts
st.subheader("Key Insights")
col1, col2 = st.columns(2)

with col1:
    st.write("**Confidence Distribution**")
    conf_dist = filtered_results['confidence'].value_counts()
    st.bar_chart(conf_dist)

with col2:
    st.write("**Top 10 Categories by Expected Gain**")
    top_10 = filtered_results.nlargest(10, 'expected_gain')[['CATEGORY_ID', 'expected_gain', 'confidence']]
    st.dataframe(top_10, use_container_width=True, hide_index=True)
