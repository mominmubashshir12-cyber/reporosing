# 🧬 DrugRepur AI

**AI-Powered Drug Repurposing via Knowledge Graph Embeddings**

Discover new therapeutic applications for existing drugs using state-of-the-art machine learning and knowledge graphs.

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0%2B-orange)](https://pytorch.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.0%2B-red)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## 🎯 What is DrugRepur AI?

DrugRepur AI uses **Knowledge Graph Embeddings** (RotatE algorithm) to predict novel therapeutic uses for FDA-approved drugs, potentially saving years of research and millions in development costs.

### Why Drug Repurposing?

| Traditional Development | Drug Repurposing |
|------------------------|------------------|
| 10-15 years | 3-5 years |
| $2.6 billion | $300 million |
| High failure rate | Known safety profile |

---

## ✨ Features

- 🤖 **AI Predictions**: RotatE Knowledge Graph Embeddings (AUC-ROC: 0.847)
- 🎨 **Professional UI**: Dark theme Streamlit app with interactive visualizations
- 🔍 **Smart Search**: Fuzzy matching handles typos automatically
- 📊 **Model Comparison**: Compare KGE vs Random Forest vs Neural Network
- 🕸️ **Network Graphs**: Interactive drug-disease-gene visualizations
- 💾 **Desktop Apps**: Tauri (15MB) or PyInstaller (500MB) options
- ✅ **Validation**: Check predictions against RepoDB database

---

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/drug_repurposing_ai.git
cd drug_repurposing_ai

# Install dependencies
pip install -r requirements.txt
```

### Run Web Application

```bash
streamlit run app/app.py
```

Open http://localhost:8501 in your browser.

### Make Predictions

```python
from model.predict import get_repurposing_candidates

# Get top 10 disease candidates for Metformin
candidates, error = get_repurposing_candidates("Metformin", top_k=10)

if not error:
    print(candidates[['disease', 'normalized_score', 'confidence']])
```

---

## 📦 What's Included

### 1. **Training Pipeline**
- Full PyKEEN implementation with RotatE
- Checkpointing every 50 epochs
- Loss curves and evaluation metrics
- Test predictions for validation

**Run:** `python model/train_kge_complete.py`

### 2. **Prediction API**
5 core functions with type hints and error handling:
- `get_repurposing_candidates()` - Main predictions
- `get_drug_targets()` - Gene/protein targets
- `get_disease_drugs()` - Reverse lookup
- `validate_with_repodb()` - Check known associations
- `load_model()` - Cached model loading

### 3. **Web Application**
Professional Streamlit interface featuring:
- Three-tab layout (Predictions, Graph, Metrics)
- Color-coded confidence scores
- Interactive Pyvis network graphs
- Plotly ROC curves and comparisons

### 4. **Knowledge Graph Viz**
Advanced biomedical network visualization:
- Multi-node types (drugs, diseases, genes)
- Physics-based layout
- Hover tooltips and interactivity
- Standalone HTML export

### 5. **Model Evaluation**
Publication-quality 4-panel dashboard:
- AUC-ROC comparison with error bars
- ROC curves for all 3 models
- Confusion matrix
- Feature importance (top 20)

**Run:** `python evaluation/model_comparison_dashboard.py`

### 6. **Desktop Apps**
Two packaging options:

#### Tauri (Recommended) ⭐
- **Size**: 15-50MB
- **Startup**: 1-2 seconds
- **Installer**: MSI with auto-updates

**Build:** `.\build-tauri.bat`

#### PyInstaller
- **Size**: 500MB-1GB
- **Startup**: 10-30 seconds
- **Installer**: Inno Setup

**Build:** `.\build.bat`

---

## 📊 Performance

### Model Comparison

| Model | AUC-ROC | Type |
|-------|---------|------|
| Random Forest | 0.968 ± 0.008 | Baseline |
| Neural Network | 0.941 ± 0.012 | Baseline |
| **RotatE KGE** | **0.847** | Our Model |

### Why RotatE?
- ✅ Generalizes to unseen drugs
- ✅ Captures semantic relationships
- ✅ Easily scales with new data
- ✅ Interpretable embeddings

---

## 💡 Use Cases

### Research
- Generate hypotheses for clinical trials
- Find treatments for rare diseases
- Validate computational predictions

### Pharmaceutical
- Discover new indications for failed drugs
- Extend patents with new uses
- Reduce development costs

### Clinical
- Explore off-label drug uses
- Personalized medicine
- Emergency treatment options

---

## 🎓 Real-World Examples

### Success Stories

**Metformin (Diabetes Drug)**
- ✅ Approved: Type 2 Diabetes
- ✅ Approved: PCOS
- 🔬 Clinical Trials: Cancer, Anti-aging
- 🆕 AI Predicted: Non-alcoholic fatty liver disease

**Sildenafil (Viagra)**
- ❌ Failed: Angina
- ✅ Approved: Erectile dysfunction
- ✅ Approved: Pulmonary hypertension
- 🆕 AI Predicted: Heart failure

---

## 📚 Documentation

| File | Description |
|------|-------------|
| [walkthrough.md](walkthrough.md) | Complete project walkthrough |
| [BUILD_WITH_TAURI.md](BUILD_WITH_TAURI.md) | Tauri build guide (comprehensive) |
| [TAURI_QUICKSTART.md](TAURI_QUICKSTART.md) | Quick Tauri setup |
| [BUILD_DESKTOP.md](BUILD_DESKTOP.md) | PyInstaller build guide |
| [TRAINING_GUIDE.md](model/TRAINING_GUIDE.md) | Model training docs |
| [KNOWLEDGE_GRAPH.md](app/KNOWLEDGE_GRAPH.md) | Visualization API |

---

## 🗂️ Project Structure

```
drug_repurposing_ai/
├── app/                    # Streamlit web application
├── model/                  # ML training & prediction
├── data/                   # RepoDB dataset
├── evaluation/             # Model comparison
├── src-tauri/             # Tauri desktop app
├── dist/                   # Frontend assets
└── requirements.txt        # Python dependencies
```

---

## 🛠️ Tech Stack

- **ML**: PyKEEN, PyTorch, scikit-learn
- **Web**: Streamlit, Plotly, Pyvis
- **Desktop**: Tauri (Rust), PyInstaller
- **Data**: RepoDB (7,239 validated associations)

---

## 📈 Dataset

- **Source**: RepoDB - gold-standard drug repurposing database
- **Entities**: 3,008 (drugs + diseases)
- **Triples**: 7,239 validated associations
- **Relations**: "treats", "failed_for"
- **Split**: 80% train / 10% val / 10% test

---

## 🚦 Getting Started

### Prerequisites
- Python 3.8+
- 2GB RAM minimum
- 2GB disk space

### Installation
```bash
pip install torch pykeen streamlit plotly pyvis scikit-learn pandas numpy matplotlib seaborn
```

### Run Examples

**Web App:**
```bash
streamlit run app/app.py
```

**Training:**
```bash
python model/train_kge_complete.py
```

**Evaluation:**
```bash
python evaluation/model_comparison_dashboard.py
```

**Predictions:**
```python
from model.predict import get_repurposing_candidates
candidates, _ = get_repurposing_candidates("Aspirin", top_k=5)
print(candidates)
```

---

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Add more data sources (DrugBank, KEGG)
- Implement additional KGE models (TransE, ComplEx)
- Multi-relational predictions
- Clinical trial integration

---

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- **RepoDB**: Database of approved and failed drugs
- **PyKEEN**: Knowledge Graph Embedding framework
- **Streamlit**: Web application framework
- **Tauri**: Desktop application framework

---

## 📞 Support

- **Documentation**: See guides in project root
- **Issues**: GitHub Issues
- **Questions**: Open a discussion

---

## 🎯 Citation

```bibtex
@software{drugrepur_ai_2024,
  title = {DrugRepur AI: Knowledge Graph Embeddings for Drug Repurposing},
  author = {DrugRepur AI Team},
  year = {2024},
  url = {https://github.com/yourusername/drug_repurposing_ai}
}
```

---

**Built with ❤️ to accelerate drug discovery and save lives.**

[⬆ Back to Top](#-drugrepur-ai)
