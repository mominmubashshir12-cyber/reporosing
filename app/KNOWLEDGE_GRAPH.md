# Biomedical Knowledge Graph Visualization

## Overview

The `knowledge_graph.py` module provides advanced interactive visualization capabilities for biomedical knowledge graphs using PyVis and NetworkX. It creates stunning, interactive HTML visualizations showing relationships between drugs, diseases, and genes.

## Features

### Node Types
- **Drug Nodes**: Red (#e74c3c), large size (40px), positioned at center
- **Disease Nodes**: Teal (#00d4aa), size proportional to prediction score (15-45px)
- **Gene/Target Nodes**: Blue (#3498db), small size (15px)

### Edge Types
- **Drug → Disease**: Label "treats?", width proportional to confidence score, white color
- **Drug → Gene**: Label "targets", orange color
- **Gene → Disease**: Label "associated_with", purple color, dashed lines

### Interactive Features
- ✨ Dark theme background (#0e1117)
- 🔄 Physics-based natural layout simulation
- 💡 Hover tooltips showing entity details and scores
- 🎯 Click and drag nodes
- 🔍 Navigation controls and zoom
- ⌨️ Keyboard shortcuts enabled
- 💾 Export as standalone HTML

## Usage

### Basic Usage (Drug-Disease Only)

```python
from app.knowledge_graph import create_simple_knowledge_graph
import pandas as pd

# Your prediction results
drug = "Metformin"
candidates = pd.DataFrame({
    'disease': ['Type 2 Diabetes', 'PCOS', 'NAFLD'],
    'score': [0.95, 0.82, 0.71]
})

# Create graph
html = create_simple_knowledge_graph(
    drug_name=drug,
    candidates_df=candidates,
    output_path="my_graph.html"
)
```

### Advanced Usage (With Genes/Targets)

```python
from app.knowledge_graph import create_biomedical_knowledge_graph
import pandas as pd

drug = "Metformin"
candidates = pd.DataFrame({
    'disease': ['Type 2 Diabetes', 'PCOS'],
    'score': [0.95, 0.82]
})
genes = ['AMPK', 'mTOR', 'GLUT4']

# Create full biomedical knowledge graph
html = create_biomedical_knowledge_graph(
    drug_name=drug,
    candidates_df=candidates,
    gene_list=genes,
    output_path="biomedical_kg.html"
)

print("Graph created! Open biomedical_kg.html in your browser")
```

### Integration with Streamlit

```python
import streamlit.components.v1 as components
from app.knowledge_graph import create_biomedical_knowledge_graph

# Inside your Streamlit app
html_content = create_biomedical_knowledge_graph(
    drug_name=selected_drug,
    candidates_df=predictions_df,
    gene_list=drug_targets
)

# Display in Streamlit
components.html(html_content, height=700)
```

## API Reference

### `create_biomedical_knowledge_graph()`

Full-featured knowledge graph with drug, disease, and gene nodes.

**Parameters:**
- `drug_name` (str): Name of the drug (center node)
- `candidates_df` (pd.DataFrame): Must have columns `['disease', 'score']`
- `gene_list` (List[str], optional): List of gene/target names
- `output_path` (str, default='graph.html'): Where to save the HTML file

**Returns:**
- `str`: HTML content of the visualization

### `create_simple_knowledge_graph()`

Simplified version with only drug and disease nodes.

**Parameters:**
- `drug_name` (str): Name of the drug
- `candidates_df` (pd.DataFrame): Must have columns `['disease', 'score']`
- `output_path` (str, default='graph.html'): Where to save the HTML file

**Returns:**
- `str`: HTML content of the visualization

## Example Output

Running the example code creates a graph with:
- 1 drug node (Metformin) - red center
- 5 disease nodes - teal, sized by score
- 5 gene nodes - blue
- 25 total edges showing relationships

## Dependencies

```bash
pip install pyvis networkx pandas
```

## Testing

Run the module directly to see an example:

```bash
python app/knowledge_graph.py
```

This will create `biomedical_kg.html` demonstrating all features.
