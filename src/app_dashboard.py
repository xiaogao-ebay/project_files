"""
Streamlit Dashboard for Export Transaction Analysis
Interactive dashboard with week-over-week comparison and CTG analysis
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import timedelta
import sys
import os

# Add parent directory to path to import llm_chat_boilerplate
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm_chat_boilerplate import LLMChatClient


# Page configuration
st.set_page_config(
    page_title="Export Transaction Analysis Dashboard",
    page_icon="📊",
    layout="wide"
)


@st.cache_data
def load_data():
    """Load transaction data from CSV."""
    df = pd.read_csv('data/transactions_sample.csv')
    df['RETAIL_WK_END_DATE'] = pd.to_datetime(df['RETAIL_WK_END_DATE'])
    return df


def get_available_weeks(df):
    """Get list of available weeks sorted in descending order."""
    return sorted(df['RETAIL_WK_END_DATE'].unique(), reverse=True)


def calculate_week_metrics(df, selected_week, filters=None):
    """
    Calculate metrics for selected week and previous week.
    Returns current week total, previous week total, and change.
    """
    # Apply filters if provided
    filtered_df = df.copy()
    if filters:
        for col, value in filters.items():
            if value and value != 'All':
                filtered_df = filtered_df[filtered_df[col] == value]
    
    # Get current week data
    current_week_data = filtered_df[filtered_df['RETAIL_WK_END_DATE'] == selected_week]
    current_transactions = current_week_data['transactions_count'].sum()
    current_gmv = current_week_data['gmv_usd'].sum()
    
    # Determine previous week (7 days before)
    previous_week = selected_week - timedelta(days=7)
    previous_week_data = filtered_df[filtered_df['RETAIL_WK_END_DATE'] == previous_week]
    previous_transactions = previous_week_data['transactions_count'].sum()
    previous_gmv = previous_week_data['gmv_usd'].sum()
    
    return {
        'current': {
            'transactions': current_transactions,
            'gmv': current_gmv
        },
        'previous': {
            'transactions': previous_transactions,
            'gmv': previous_gmv
        },
        'change': {
            'transactions': current_transactions - previous_transactions,
            'gmv': current_gmv - previous_gmv
        },
        'pct_change': {
            'transactions': ((current_transactions - previous_transactions) / previous_transactions * 100) if previous_transactions > 0 else 0,
            'gmv': ((current_gmv - previous_gmv) / previous_gmv * 100) if previous_gmv > 0 else 0
        }
    }


def calculate_ctg(df, selected_week, dimensions, metric='gmv_usd', filters=None):
    """
    Calculate Contribution to Growth (CTG) for selected dimensions.
    CTG = (change for dimension value) / (previous period total) * 100
    This represents each dimension's contribution to the overall percentage change.
    """
    if len(dimensions) == 0:
        return pd.DataFrame()
    
    # Apply filters
    filtered_df = df.copy()
    if filters:
        for col, value in filters.items():
            if value and value != 'All':
                filtered_df = filtered_df[filtered_df[col] == value]
    
    previous_week = selected_week - timedelta(days=7)
    
    # Get current and previous week data
    current_data = filtered_df[filtered_df['RETAIL_WK_END_DATE'] == selected_week]
    previous_data = filtered_df[filtered_df['RETAIL_WK_END_DATE'] == previous_week]
    
    # Calculate previous period total for CTG denominator
    previous_total = previous_data[metric].sum()
    
    if previous_total == 0:
        return pd.DataFrame()
    
    # Group by selected dimensions
    current_grouped = current_data.groupby(dimensions)[metric].sum().reset_index()
    previous_grouped = previous_data.groupby(dimensions)[metric].sum().reset_index()
    
    # Merge current and previous
    merged = current_grouped.merge(
        previous_grouped,
        on=dimensions,
        how='outer',
        suffixes=('_current', '_previous')
    ).fillna(0)
    
    # Calculate change and CTG
    merged['change'] = merged[f'{metric}_current'] - merged[f'{metric}_previous']
    merged['ctg'] = (merged['change'] / previous_total) * 100  # CTG as contribution to overall % change
    merged['pct_change'] = ((merged[f'{metric}_current'] - merged[f'{metric}_previous']) / 
                            merged[f'{metric}_previous'] * 100).replace([float('inf'), float('-inf')], 0)
    
    # Create dimension label
    if len(dimensions) == 1:
        merged['dimension_label'] = merged[dimensions[0]].astype(str)
    else:
        merged['dimension_label'] = merged[dimensions].apply(
            lambda x: ' | '.join([f"{col}={val}" for col, val in zip(dimensions, x)]),
            axis=1
        )
    
    # Sort by CTG descending
    merged = merged.sort_values('ctg', ascending=False)
    
    return merged


def create_kpi_card(title, current_value, previous_value, pct_change, is_currency=False):
    """Create a KPI card with current value, change, and previous value."""
    # Determine color and arrow
    if pct_change >= 0:
        color = "green"
        arrow = "↑"
    else:
        color = "red"
        arrow = "↓"
    
    # Format values
    if is_currency:
        current_str = f"${current_value:,.2f}"
        previous_str = f"${previous_value:,.2f}"
    else:
        current_str = f"{current_value:,.0f}"
        previous_str = f"{previous_value:,.0f}"
    
    # Create HTML for the card
    card_html = f"""
    <div style="
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    ">
        <h3 style="margin: 0; color: #262730; font-size: 18px;">{title}</h3>
        <p style="margin: 10px 0; font-size: 36px; font-weight: bold; color: #262730;">{current_str}</p>
        <p style="margin: 5px 0; font-size: 24px; font-weight: bold; color: {color};">
            {arrow} {pct_change:+.1f}%
        </p>
        <p style="margin: 5px 0; font-size: 14px; color: #666;">
            Previous: {previous_str}
        </p>
    </div>
    """
    return card_html


def create_waterfall_chart(ctg_df, metric_name):
    """Create a waterfall chart showing CTG by dimension."""
    if ctg_df.empty:
        return None
    
    # Prepare data for waterfall
    labels = ctg_df['dimension_label'].tolist()
    values = ctg_df['ctg'].tolist()
    
    # Create measure types (relative for all items)
    measures = ['relative'] * len(values)
    
    # Create colors based on positive/negative
    colors = ['green' if v >= 0 else 'red' for v in values]
    
    fig = go.Figure(go.Waterfall(
        orientation="v",
        measure=measures,
        x=labels,
        y=values,
        text=[f"{v:+.2f}%" for v in values],
        textposition="outside",
        connector={"line": {"color": "rgb(63, 63, 63)"}},
        decreasing={"marker": {"color": "red"}},
        increasing={"marker": {"color": "green"}},
        totals={"marker": {"color": "blue"}}
    ))
    
    fig.update_layout(
        title=f"Contribution to Growth by Dimension ({metric_name})",
        xaxis_title="Dimension Values",
        yaxis_title="CTG (%)",
        height=500,
        showlegend=False,
        hovermode='x unified'
    )
    
    # Rotate x-axis labels if there are many items
    if len(labels) > 10:
        fig.update_xaxes(tickangle=-45)
    
    return fig


def generate_ai_insights(metrics, ctg_df, selected_dimensions, metric_name, selected_week, filters):
    """
    Generate AI insights using LLMChatClient based on current user selection and CTG data.
    """
    try:
        # Initialize LLM client with specified parameters
        llm = LLMChatClient(
            temperature=0.1,
            max_tokens=800,
            use_proxy=False  # Assuming VPN connection
        )
        
        # Prepare context for AI
        filter_context = f"Ship From Country: {filters.get('SHIP_FROM_COUNTRY', 'All')}" if filters else "No filters applied"
        dimensions_context = ' → '.join(selected_dimensions) if selected_dimensions else "No dimensions selected"
        
        # Get top drivers and draggers from CTG data
        if not ctg_df.empty:
            top_drivers = ctg_df.nlargest(5, 'ctg')[['dimension_label', 'ctg', 'change', 'pct_change']]
            top_draggers = ctg_df.nsmallest(5, 'ctg')[['dimension_label', 'ctg', 'change', 'pct_change']]
            
            drivers_summary = "\n".join([
                f"  - {row['dimension_label']}: CTG {row['ctg']:.2f}%, Change {row['change']:+.2f}, % Change {row['pct_change']:+.1f}%"
                for _, row in top_drivers.iterrows()
            ])
            
            draggers_summary = "\n".join([
                f"  - {row['dimension_label']}: CTG {row['ctg']:.2f}%, Change {row['change']:+.2f}, % Change {row['pct_change']:+.1f}%"
                for _, row in top_draggers.iterrows()
            ])
        else:
            drivers_summary = "No data available"
            draggers_summary = "No data available"
        
        # Create prompt for AI
        system_prompt = """You are a senior data analyst specializing in e-commerce export transactions. 
Your role is to provide clear, actionable business insights based on CTG (Contribution to Growth) analysis.
Focus on:
1. Key drivers of change and what's causing them
2. Business impact and implications
3. Actionable recommendations
Be specific, quantitative, and professional. Avoid generic statements."""
        
        user_prompt = f"""Analyze the following export transaction data and provide insights:

**Week**: {selected_week.strftime('%Y-%m-%d')}
**Filters Applied**: {filter_context}
**Dimensions Analyzed**: {dimensions_context}
**Metric**: {metric_name}

**Overall Performance**:
- Current Period {metric_name}: {metrics['current'][metric_name.lower()]:,.2f}
- Previous Period {metric_name}: {metrics['previous'][metric_name.lower()]:,.2f}
- Change: {metrics['change'][metric_name.lower()]:+,.2f} ({metrics['pct_change'][metric_name.lower()]:+.1f}%)

**Top 5 Growth Drivers (Positive Contributors)**:
{drivers_summary}

**Top 5 Growth Draggers (Negative Contributors)**:
{draggers_summary}

Please provide:
1. **Key Drivers of Change**: What specific dimension combinations are driving the change? Why might this be happening?
2. **Business Impact**: What does this mean for the business? What are the implications?
3. **Recommendations**: What actions should the team consider based on this analysis?

Keep your response concise and focused on actionable insights."""
        
        # Generate insights
        insights = llm.chat(
            user_message=user_prompt,
            system_prompt=system_prompt
        )
        
        return insights
        
    except Exception as e:
        return f"⚠️ Unable to generate AI insights: {str(e)}\n\nThis may be due to missing pychomsky installation or network connectivity issues."


def main():
    """Main dashboard application."""
    st.title("📊 Export Transaction Analysis Dashboard")
    st.markdown("---")
    
    # Load data
    df = load_data()
    available_weeks = get_available_weeks(df)
    
    # Sidebar filters
    st.sidebar.header("Filters")
    
    # Week selector
    selected_week = st.sidebar.selectbox(
        "Select Week Ending Date",
        options=available_weeks,
        format_func=lambda x: x.strftime('%Y-%m-%d')
    )
    
    # SHIP_FROM_COUNTRY filter
    ship_from_countries = ['All'] + sorted(df['SHIP_FROM_COUNTRY'].unique().tolist())
    selected_ship_from = st.sidebar.selectbox(
        "Ship From Country",
        options=ship_from_countries
    )
    
    # Prepare filters
    filters = {}
    if selected_ship_from != 'All':
        filters['SHIP_FROM_COUNTRY'] = selected_ship_from
    
    # Calculate week metrics
    metrics = calculate_week_metrics(df, selected_week, filters)
    
    # Display KPI cards
    st.subheader("📈 Key Performance Indicators")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(
            create_kpi_card(
                "Total Transactions",
                metrics['current']['transactions'],
                metrics['previous']['transactions'],
                metrics['pct_change']['transactions'],
                is_currency=False
            ),
            unsafe_allow_html=True
        )
    
    with col2:
        st.markdown(
            create_kpi_card(
                "Total GMV (USD)",
                metrics['current']['gmv'],
                metrics['previous']['gmv'],
                metrics['pct_change']['gmv'],
                is_currency=True
            ),
            unsafe_allow_html=True
        )
    
    st.markdown("---")
    
    # Create tabs for CTG Analysis and AI Insights
    tab1, tab2 = st.tabs(["🔍 CTG Analysis", "🤖 AI Insights"])
    
    with tab1:
        # CTG Analysis Tab
        st.subheader("Contribution to Growth Analysis")
        
        # Sequential dimension selection
        st.markdown("**Select Dimensions for Analysis (Sequential)**")
        st.markdown("Add dimensions one by one to drill down into the data.")
        
        available_dimensions = [
            'VERTICAL',
            'C2C_B2C',
            'SHIPPING_PROGRAM',
            'ORDER_VALUE_BUCKET',
            'SHIP_TO_COUNTRY'
        ]
        
        # Use session state to track selected dimensions
        if 'selected_dimensions' not in st.session_state:
            st.session_state.selected_dimensions = []
        
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            # Dropdown to add dimension
            remaining_dimensions = [d for d in available_dimensions if d not in st.session_state.selected_dimensions]
            if remaining_dimensions:
                dimension_to_add = st.selectbox(
                    "Add Dimension",
                    options=[''] + remaining_dimensions,
                    key='dimension_selector'
                )
        
        with col2:
            if st.button("Add", disabled=not remaining_dimensions):
                if dimension_to_add and dimension_to_add != '':
                    st.session_state.selected_dimensions.append(dimension_to_add)
                    st.rerun()
        
        with col3:
            if st.button("Clear All"):
                st.session_state.selected_dimensions = []
                st.rerun()
        
        # Display selected dimensions
        if st.session_state.selected_dimensions:
            st.markdown(f"**Selected Dimensions:** {' → '.join(st.session_state.selected_dimensions)}")
        else:
            st.info("No dimensions selected. Add dimensions above to begin analysis.")
        
        # Metric selection
        metric_choice = st.radio(
            "Select Metric",
            options=['GMV (USD)', 'Transactions'],
            horizontal=True
        )
        metric = 'gmv_usd' if metric_choice == 'GMV (USD)' else 'transactions_count'
        metric_name = 'GMV' if metric == 'gmv_usd' else 'Transactions'
        
        # Map metric to metrics dictionary keys
        metric_key = 'gmv' if metric == 'gmv_usd' else 'transactions'
        
        # Calculate and display CTG if dimensions are selected
        if len(st.session_state.selected_dimensions) > 0:
            ctg_df = calculate_ctg(
                df,
                selected_week,
                st.session_state.selected_dimensions,
                metric,
                filters
            )
            
            if not ctg_df.empty:
                # Display waterfall chart
                st.markdown("### Waterfall Chart")
                waterfall_fig = create_waterfall_chart(ctg_df, metric_name)
                if waterfall_fig:
                    st.plotly_chart(waterfall_fig, use_container_width=True)
                
                # Validation section
                st.markdown("### Validation")
                total_ctg = ctg_df['ctg'].sum()
                expected_pct_change = metrics['pct_change'][metric_key]
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total CTG", f"{total_ctg:.2f}%")
                with col2:
                    st.metric("Expected % Change", f"{expected_pct_change:.2f}%")
                with col3:
                    difference = abs(total_ctg - expected_pct_change)
                    st.metric("Difference", f"{difference:.2f}%")
                
                if difference < 0.01:
                    st.success("✅ Validation passed: Total CTG matches expected percentage change")
                else:
                    st.warning(f"⚠️ Validation note: Difference of {difference:.2f}% may be due to rounding or data availability")
                
                # Detailed breakdown table
                st.markdown("### Detailed CTG Breakdown")
                
                # Prepare display dataframe
                display_df = ctg_df.copy()
                
                # Format columns for display
                if metric == 'gmv_usd':
                    display_df[f'{metric}_current'] = display_df[f'{metric}_current'].apply(lambda x: f"${x:,.2f}")
                    display_df[f'{metric}_previous'] = display_df[f'{metric}_previous'].apply(lambda x: f"${x:,.2f}")
                    display_df['change'] = display_df['change'].apply(lambda x: f"${x:+,.2f}")
                else:
                    display_df[f'{metric}_current'] = display_df[f'{metric}_current'].apply(lambda x: f"{x:,.0f}")
                    display_df[f'{metric}_previous'] = display_df[f'{metric}_previous'].apply(lambda x: f"{x:,.0f}")
                    display_df['change'] = display_df['change'].apply(lambda x: f"{x:+,.0f}")
                
                display_df['pct_change'] = display_df['pct_change'].apply(lambda x: f"{x:+.1f}%")
                display_df['ctg'] = display_df['ctg'].apply(lambda x: f"{x:+.2f}%")
                
                # Select columns to display
                display_cols = ['dimension_label', f'{metric}_current', f'{metric}_previous', 
                              'change', 'pct_change', 'ctg']
                
                # Rename columns for better readability
                column_names = {
                    'dimension_label': 'Dimension',
                    f'{metric}_current': f'Current {metric_name}',
                    f'{metric}_previous': f'Previous {metric_name}',
                    'change': 'Change',
                    'pct_change': '% Change',
                    'ctg': 'CTG (%)'
                }
                
                display_df = display_df[display_cols].rename(columns=column_names)
                
                st.dataframe(display_df, use_container_width=True, height=400)
                
                # Download button for detailed data
                csv = display_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download CTG Data as CSV",
                    data=csv,
                    file_name=f"ctg_analysis_{selected_week.strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
            else:
                st.warning("No data available for the selected week and dimensions.")
        else:
            # Store empty dataframe in session state for AI Insights tab
            ctg_df = pd.DataFrame()
    
    with tab2:
        # AI Insights Tab - Full width layout
        st.subheader("AI-Powered Business Insights")
        st.markdown("Get automated insights based on your current selection and CTG analysis.")
        
        # Context info bar
        filter_info = f"**Ship From Country:** {selected_ship_from}" if selected_ship_from != 'All' else "**Ship From Country:** All"
        dimensions_info = f"**Selected Dimensions:** {' → '.join(st.session_state.selected_dimensions)}" if st.session_state.selected_dimensions else "**Selected Dimensions:** None"
        
        st.info(f"📊 {filter_info} | {dimensions_info} | **Metric:** {metric_name}")
        
        # Generate insights button
        if st.button("🤖 Generate AI Insights", type="primary", use_container_width=True):
            with st.spinner("Analyzing data and generating insights..."):
                # Get CTG data if dimensions selected
                if len(st.session_state.selected_dimensions) > 0:
                    ctg_df_for_ai = calculate_ctg(
                        df,
                        selected_week,
                        st.session_state.selected_dimensions,
                        metric,
                        filters
                    )
                else:
                    ctg_df_for_ai = pd.DataFrame()
                
                # Generate insights
                insights = generate_ai_insights(
                    metrics,
                    ctg_df_for_ai,
                    st.session_state.selected_dimensions,
                    metric_name,
                    selected_week,
                    filters
                )
                
                # Display insights
                st.markdown("### 📝 Analysis Results")
                st.markdown(insights)
        
        # Display note if no dimensions selected
        if len(st.session_state.selected_dimensions) == 0:
            st.warning("💡 **Tip:** Select dimensions in the CTG Analysis tab first to get more detailed insights.")
    
    # Footer
    st.markdown("---")
    st.markdown(
        f"*Dashboard showing data for week ending {selected_week.strftime('%Y-%m-%d')} "
        f"compared to previous week ending {(selected_week - timedelta(days=7)).strftime('%Y-%m-%d')}*"
    )


if __name__ == "__main__":
    main()
