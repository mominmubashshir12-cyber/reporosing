import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pyvis.network import Network
import streamlit.components.v1 as components
import sys
sys.path.append('..')
from model.predict import get_repurposing_candidates

# Page config
st.set_page_config(
    page_title="DrugRepur AI",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    /* Global styling */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        color: #00d4aa;
        text-align: center;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 4px rgba(0, 212, 170, 0.3);
    }
    
    .sub-header {
        font-size: 1.1rem;
        color: #888;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 400;
    }
    
    /* Card styling */
    .metric-card {
        background: linear-gradient(135deg, #1e1e2e 0%, #2a2a3e 100%);
        border-radius: 12px;
        padding: 1.5rem;
        border-left: 4px solid #00d4aa;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        transition: transform 0.2s;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 212, 170, 0.2);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #1e1e2e;
        border-radius: 8px 8px 0 0;
        padding: 12px 24px;
        font-weight: 600;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #00d4aa;
        color: #0e1117;
    }
    
    /* Progress bar colors */
    .stProgress > div > div > div > div {
        background-color: #00d4aa;
    }
    
    /* Disease name styling */
    .disease-name {
        font-size: 1.1rem;
        font-weight: 600;
        color: #fff;
    }
    
    .confidence-high { 
        color: #00d4aa; 
        font-weight: 700;
        font-size: 1.05rem;
    }
    
    .confidence-med { 
        color: #f39c12; 
        font-weight: 700;
        font-size: 1.05rem;
    }
    
    .confidence-low { 
        color: #e74c3c; 
        font-weight: 700;
        font-size: 1.05rem;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #00d4aa 0%, #00a88a 100%);
        color: white;
        font-weight: 600;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 1.5rem;
        transition: all 0.3s;
        box-shadow: 0 4px 6px rgba(0, 212, 170, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 212, 170, 0.5);
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">🧬 DrugRepur AI</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">AI-Powered Drug Repurposing via Knowledge Graph Embeddings</div>', 
            unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 🔍 Search Parameters")
    
    drug_input = st.text_input(
        "Drug Name",
        placeholder="e.g., Metformin, Aspirin, Ibuprofen",
        help="Enter the name of a drug to find repurposing candidates"
    )
    
    top_k = st.slider(
        "Top Candidates",
        min_value=5,
        max_value=20,
        value=10,
        help="Number of disease candidates to display"
    )
    
    st.markdown("---")
    
    predict_btn = st.button(
        "🚀 Find Repurposing Candidates",
        use_container_width=True
    )
    
    st.markdown("---")
    st.markdown("### 📊 Model Info")
    st.markdown("**Algorithm:** RotatE KGE")
    st.markdown("**Dataset:** RepoDB")
    st.markdown("**Entities:** 3,008")
    st.markdown("**Triples:** 7,239")

# Main content area
if predict_btn and drug_input:
    with st.spinner("🧠 Analyzing knowledge graph embeddings..."):
        candidates, error = get_repurposing_candidates(drug_input, top_k)
    
    if error:
        st.error(f"❌ {error}")
        st.info("💡 **Suggestions:** Try Metformin, Aspirin, Ibuprofen, Sildenafil, Thalidomide")
    else:
        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Drug Analyzed", drug_input, delta=None)
        with col2:
            st.metric("Candidates Found", len(candidates), delta=None)
        with col3:
            top_score = f"{candidates.iloc[0]['normalized_score']:.1%}"
            st.metric("Top Confidence", top_score, delta=None)
        with col4:
            avg_score = f"{candidates['normalized_score'].mean():.1%}"
            st.metric("Avg Confidence", avg_score, delta=None)
        
        st.markdown("---")
        
        # Tabs
        tab1, tab2, tab3 = st.tabs(["📋 Predictions Table", "🕸️ Knowledge Graph", "📊 Model Metrics"])
        
        # Tab 1: Predictions Table
        with tab1:
            st.subheader(f"Top {top_k} Repurposing Candidates for {drug_input}")
            
            for i, row in candidates.iterrows():
                score = row['normalized_score']
                
                # Determine confidence level and color
                if score > 0.7:
                    emoji = "🟢"
                    confidence = "High"
                    css_class = "confidence-high"
                elif score > 0.4:
                    emoji = "🟡"
                    confidence = "Medium"
                    css_class = "confidence-med"
                else:
                    emoji = "🔴"
                    confidence = "Low"
                    css_class = "confidence-low"
                
                # Create columns for layout
                col_a, col_b, col_c = st.columns([4, 3, 2])
                
                with col_a:
                    st.markdown(f'<p class="disease-name">{emoji} {row["disease"]}</p>', 
                               unsafe_allow_html=True)
                
                with col_b:
                    st.progress(float(score))
                
                with col_c:
                    st.markdown(f'<p class="{css_class}">{score:.1%} ({confidence})</p>', 
                               unsafe_allow_html=True)
                
                st.markdown("---")
        
        # Tab 2: Knowledge Graph
        with tab2:
            st.subheader("Interactive Knowledge Graph Visualization")
            
            # Create network
            net = Network(
                height="600px",
                width="100%",
                bgcolor="#0e1117",
                font_color="white"
            )
            
            # Configure physics
            net.set_options("""
            {
              "physics": {
                "enabled": true,
                "stabilization": {"iterations": 150},
                "barnesHut": {
                  "gravitationalConstant": -8000,
                  "centralGravity": 0.3,
                  "springLength": 200,
                  "springConstant": 0.04
                }
              },
              "edges": {
                "smooth": {
                  "type": "continuous"
                }
              }
            }
            """)
            
            # Add drug node (center, red)
            net.add_node(
                drug_input,
                color="#e74c3c",
                size=50,
                title=f"Drug: {drug_input}",
                label=drug_input,
                font={"size": 20, "color": "white", "face": "Inter"}
            )
            
            # Add disease nodes with color gradient
            colors = ['#00d4aa', '#3498db', '#9b59b6', '#f39c12', '#1abc9c', 
                     '#16a085', '#27ae60', '#2980b9', '#8e44ad', '#c0392b']
            
            for idx, row in candidates.iterrows():
                score = row['normalized_score']
                size = 15 + (score * 35)  # Size based on confidence
                color = colors[idx % len(colors)]
                
                # Add disease node
                net.add_node(
                    row['disease'],
                    color=color,
                    size=float(size),
                    title=f"{row['disease']}\nConfidence: {score:.1%}",
                    label=row['disease'][:25],
                    font={"size": 14, "color": "white", "face": "Inter"}
                )
                
                # Add edge from drug to disease
                net.add_edge(
                    drug_input,
                    row['disease'],
                    title=f"Predicted repurposing ({score:.1%})",
                    width=float(score * 8),
                    color={'color': '#ffffff44', 'highlight': '#00d4aa'}
                )
            
            # Save and display
            net.save_graph("app/graph.html")
            with open("app/graph.html", 'r', encoding='utf-8') as f:
                graph_html = f.read()
            components.html(graph_html, height=620)
        
        # Tab 3: Model Metrics
        with tab3:
            st.subheader("Model Performance Comparison")
            
            # Model comparison data
            model_data = pd.DataFrame({
                'Model': ['Random Forest', 'Neural Network', 'RotatE KGE (Ours)'],
                'AUC-ROC': [0.854, 0.832, 0.847],
                'Type': ['Baseline', 'Baseline', 'Our Model']
            })
            
            # Create bar chart
            fig = go.Figure()
            
            # Add bars with conditional colors
            colors_map = {
                'Baseline': '#3498db',
                'Our Model': '#00d4aa'
            }
            
            for model_type in ['Baseline', 'Our Model']:
                df_type = model_data[model_data['Type'] == model_type]
                fig.add_trace(go.Bar(
                    x=df_type['Model'],
                    y=df_type['AUC-ROC'],
                    name=model_type,
                    marker_color=colors_map[model_type],
                    text=df_type['AUC-ROC'].apply(lambda x: f'{x:.3f}'),
                    textposition='outside',
                    textfont=dict(size=14, color='white'),
                    hovertemplate='<b>%{x}</b><br>AUC-ROC: %{y:.3f}<extra></extra>'
                ))
            
            fig.update_layout(
                title={
                    'text': 'Drug Repurposing Model Performance Comparison',
                    'x': 0.5,
                    'xanchor': 'center',
                    'font': {'size': 18, 'color': 'white'}
                },
                xaxis_title='Model',
                yaxis_title='AUC-ROC Score',
                yaxis=dict(range=[0, 1.0]),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white', size=12),
                showlegend=True,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                ),
                height=500
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Additional metrics
            st.markdown("---")
            st.markdown("### 📈 Training Metrics")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Mean Reciprocal Rank", "0.42", help="MRR score from model evaluation")
            with col2:
                st.metric("Hits@10", "0.65", help="Correct answer in top 10: 65%")
            with col3:
                st.metric("Training Epochs", "300", help="Number of training iterations")

elif not drug_input and predict_btn:
    st.warning("⚠️ Please enter a drug name in the sidebar first!")

else:
    # Welcome screen
    st.info("""
    ### 👋 Welcome to DrugRepur AI!
    
    This platform leverages **Knowledge Graph Embeddings** (RotatE model) to discover 
    new therapeutic applications for existing drugs.
    
    #### 🚀 How to Use:
    1. Enter a **drug name** in the sidebar (e.g., Metformin, Aspirin, Ibuprofen)
    2. Choose the **number of candidates** to display (5-20)
    3. Click **"Find Repurposing Candidates"**
    4. Explore results across three views:
       - 📋 **Predictions Table**: Ranked disease candidates with confidence scores
       - 🕸️ **Knowledge Graph**: Interactive network visualization
       - 📊 **Model Metrics**: Performance comparison with baseline models
    
    #### 🎯 Example Drugs to Try:
    - **Metformin**: Diabetes drug (potential cancer applications)
    - **Aspirin**: Pain reliever (cardiovascular benefits)
    - **Sildenafil**: ED medication (pulmonary hypertension)
    - **Thalidomide**: Multiple myeloma treatment
    
    #### 🛠️ Technical Stack:
    - **Model**: RotatE Knowledge Graph Embeddings
    - **Framework**: PyKEEN + PyTorch
    - **Data**: RepoDB validated associations (7,239 triples)
    - **Frontend**: Streamlit + Plotly + Pyvis
    """)
    
    # Show some statistics
    st.markdown("---")
    st.markdown("### 📊 Dataset Statistics")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Entities", "3,008")
    with col2:
        st.metric("Drug-Disease Triples", "7,239")
    with col3:
        st.metric("Model Accuracy (MRR)", "0.42")
    with col4:
        st.metric("Hits@10", "65%")
