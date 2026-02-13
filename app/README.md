# DrugRepur AI - Streamlit Web Application

This directory contains the Streamlit web interface for the Drug Repurposing AI system.

## Installation

Install the required dependencies:

```powershell
pip install streamlit plotly pyvis
```

Or use the requirements file:

```powershell
pip install -r app/requirements.txt
```

## Running the App

From the project root directory:

```powershell
streamlit run app/app.py
```

The app will open in your default web browser at `http://localhost:8501`

## Features

### Interactive Visualizations
- **Candidate Table**: View ranked disease candidates with confidence scores and progress bars
- **Knowledge Graph**: Interactive network visualization showing drug-disease relationships
- **Score Distribution**: Bar chart displaying prediction confidence across candidates

### Search Controls
- Drug name input with autocomplete suggestions
- Adjustable top-K candidates (5-20)
- Real-time prediction generation

### Model Information
- **Model**: RotatE Knowledge Graph Embeddings
- **Dataset**: RepoDB + DrugBank
- **Predictions**: Based on trained 300-epoch model

## Usage

1. Enter a drug name (e.g., Metformin, Aspirin, Ibuprofen)
2. Select number of candidates to display
3. Choose visualization mode
4. Click "Find Repurposing Candidates"
5. Explore the predictions in your selected view

## Technical Details

The app imports `get_repurposing_candidates()` from `model/predict.py` which:
- Loads the trained RotatE model (cached for performance)
- Scores drug-disease pairs using knowledge graph embeddings
- Returns normalized confidence scores for candidate diseases
