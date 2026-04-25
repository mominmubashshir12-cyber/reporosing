"""
Advanced Biomedical Knowledge Graph Visualization
Creates interactive network graphs showing drug-disease-gene relationships
"""

import pandas as pd
import networkx as nx
from pyvis.network import Network
from typing import List, Optional


def create_biomedical_knowledge_graph(
    drug_name: str,
    candidates_df: pd.DataFrame,
    gene_list: Optional[List[str]] = None,
    output_path: str = "graph.html"
) -> str:
    """
    Create an interactive biomedical knowledge graph visualization.
    
    Args:
        drug_name: Name of the drug (center node)
        candidates_df: DataFrame with columns ['disease', 'score']
        gene_list: Optional list of gene/target names for the drug
        output_path: Path to save the HTML file
    
    Returns:
        HTML string of the graph visualization
    """
    
    # Initialize PyVis network
    net = Network(
        height="700px",
        width="100%",
        bgcolor="#0e1117",
        font_color="white",
        notebook=False
    )
    
    # Configure physics for natural layout
    net.set_options("""
    {
      "physics": {
        "enabled": true,
        "stabilization": {
          "enabled": true,
          "iterations": 200
        },
        "barnesHut": {
          "gravitationalConstant": -15000,
          "centralGravity": 0.4,
          "springLength": 150,
          "springConstant": 0.05,
          "damping": 0.3,
          "avoidOverlap": 0.2
        }
      },
      "interaction": {
        "hover": true,
        "tooltipDelay": 100,
        "navigationButtons": true,
        "keyboard": {
          "enabled": true
        }
      },
      "edges": {
        "smooth": {
          "type": "continuous",
          "roundness": 0.5
        },
        "font": {
          "size": 12,
          "color": "white",
          "strokeWidth": 3,
          "strokeColor": "#0e1117"
        }
      },
      "nodes": {
        "font": {
          "size": 14,
          "face": "Inter, Arial",
          "color": "white",
          "strokeWidth": 4,
          "strokeColor": "#0e1117"
        },
        "borderWidth": 2,
        "borderWidthSelected": 4
      }
    }
    """)
    
    # Add drug node (center, red, large)
    drug_node_id = f"drug_{drug_name}"
    net.add_node(
        drug_node_id,
        label=drug_name,
        color="#e74c3c",
        size=40,
        title=f"<b>Drug:</b> {drug_name}<br><b>Type:</b> Pharmaceutical Compound",
        shape="dot",
        borderWidth=3,
        borderWidthSelected=5,
        font={"size": 18, "color": "white", "face": "Inter"}
    )
    
    # Add disease nodes (teal, size based on score)
    for row in candidates_df.itertuples(index=False):
        disease_name = row['disease']
        score = row.score
        
        # Size proportional to prediction score (15-45px range)
        node_size = 15 + (score * 30)
        
        disease_node_id = f"disease_{disease_name}"
        net.add_node(
            disease_node_id,
            label=disease_name[:30] + "..." if len(disease_name) > 30 else disease_name,
            color="#00d4aa",
            size=float(node_size),
            title=f"<b>Disease:</b> {disease_name}<br><b>Prediction Score:</b> {score:.2%}<br><b>Type:</b> Disease/Condition",
            shape="dot",
            borderWidth=2,
            font={"size": 12, "color": "white"}
        )
        
        # Add edge: Drug → Disease
        edge_width = 2 + (score * 6)  # Width proportional to score (2-8px)
        net.add_edge(
            drug_node_id,
            disease_node_id,
            label="treats?",
            width=float(edge_width),
            color={"color": "#ffffff55", "highlight": "#00d4aa"},
            title=f"Predicted repurposing<br>Confidence: {score:.1%}",
            arrows="to",
            smooth={"type": "continuous"}
        )
    
    # Add gene/target nodes if provided
    if gene_list:
        gene_positions = []  # Track positions for gene-disease connections
        
        for gene in gene_list:
            gene_node_id = f"gene_{gene}"
            net.add_node(
                gene_node_id,
                label=gene,
                color="#3498db",
                size=15,
                title=f"<b>Gene/Target:</b> {gene}<br><b>Type:</b> Protein/Gene",
                shape="dot",
                borderWidth=2,
                font={"size": 11, "color": "white"}
            )
            
            # Add edge: Drug → Gene
            net.add_edge(
                drug_node_id,
                gene_node_id,
                label="targets",
                width=2.5,
                color={"color": "#f39c12", "highlight": "#e67e22"},
                title=f"{drug_name} targets {gene}",
                arrows="to",
                smooth={"type": "continuous"}
            )
            
            gene_positions.append(gene_node_id)
        
        # Add gene-disease associations (connect genes to top diseases)
        # Connect each gene to top 3 diseases for clarity
        top_diseases = candidates_df.head(min(3, len(candidates_df)))
        
        for gene_node_id in gene_positions:
            gene_name = gene_node_id.replace("gene_", "")
            
            for row in top_diseases.itertuples(index=False):
                disease_node_id = f"disease_{row['disease']}"
                
                # Add edge: Gene → Disease
                net.add_edge(
                    gene_node_id,
                    disease_node_id,
                    label="associated_with",
                    width=1.5,
                    color={"color": "#9b59b655", "highlight": "#9b59b6"},
                    title=f"{gene_name} associated with {row['disease']}",
                    arrows="to",
                    smooth={"type": "continuous"},
                    dashes=True  # Dashed line for biological associations
                )
    
    # Generate and save HTML
    net.save_graph(output_path)
    
    # Read and return HTML content
    with open(output_path, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    return html_content


def create_simple_knowledge_graph(
    drug_name: str,
    candidates_df: pd.DataFrame,
    output_path: str = "graph.html"
) -> str:
    """
    Simplified version without gene nodes.
    
    Args:
        drug_name: Name of the drug
        candidates_df: DataFrame with columns ['disease', 'score']
        output_path: Path to save the HTML file
    
    Returns:
        HTML string of the graph visualization
    """
    return create_biomedical_knowledge_graph(
        drug_name=drug_name,
        candidates_df=candidates_df,
        gene_list=None,
        output_path=output_path
    )


# Example usage
if __name__ == "__main__":
    # Example data
    example_drug = "Metformin"
    example_candidates = pd.DataFrame({
        'disease': [
            'Type 2 Diabetes',
            'Polycystic Ovary Syndrome',
            'Non-Alcoholic Fatty Liver Disease',
            'Cardiovascular Disease',
            'Cancer (various types)'
        ],
        'score': [0.95, 0.82, 0.71, 0.64, 0.58]
    })
    example_genes = ['AMPK', 'mTOR', 'GLUT4', 'IRS1', 'PDK1']
    
    # Create full knowledge graph with genes
    html = create_biomedical_knowledge_graph(
        drug_name=example_drug,
        candidates_df=example_candidates,
        gene_list=example_genes,
        output_path="biomedical_kg.html"
    )
    
    print(f"✅ Knowledge graph created: biomedical_kg.html")
    print(f"   - 1 drug node: {example_drug}")
    print(f"   - {len(example_candidates)} disease nodes")
    print(f"   - {len(example_genes)} gene/target nodes")
    print(f"   - Total edges: {len(example_candidates) + len(example_genes) + (len(example_genes) * 3)}")
