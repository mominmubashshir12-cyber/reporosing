"""
PubMed Integration Module
Fetches scientific literature from NCBI PubMed using Biopython
"""

from Bio import Entrez
from typing import List, Dict, Optional, Tuple
import time
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import logger

# Set email as required by NCBI
Entrez.email = "drug.repurposing.ai@example.com"

def search_pubmed(
    drug: str, 
    disease: str, 
    max_results: int = 5
) -> Tuple[Optional[List[Dict]], Optional[str]]:
    """
    Search PubMed for papers related to drug and disease.
    
    Args:
        drug: Drug name
        disease: Disease name
        max_results: Maximum number of papers to return
        
    Returns:
        Tuple of (papers_list, error_message)
    """
    try:
        query = f"{drug} AND {disease}"
        
        # 1. Search for IDs
        handle = Entrez.esearch(
            db="pubmed", 
            term=query, 
            retmax=max_results, 
            sort="relevance"
        )
        record = Entrez.read(handle)
        handle.close()
        
        id_list = record["IdList"]
        
        if not id_list:
            return [], None
            
        # 2. Fetch details
        handle = Entrez.efetch(
            db="pubmed", 
            id=id_list, 
            rettype="medline", 
            retmode="text"
        )
        papers_txt = handle.read()
        handle.close()
        
        # Parse Medline format manually to avoid strict structure issues
        papers = _parse_medline(papers_txt)
        
        return papers, None
        
    except Exception as e:
        return None, f"PubMed search error: {str(e)}"

def _parse_medline(text: str) -> List[Dict]:
    """
    Simple parser for Medline text format.
    """
    papers = []
    
    # Split by double newline which usually separates records
    records = text.strip().split('\n\n')
    
    for record in records:
        lines = record.split('\n')
        paper = {
            'title': 'No title',
            'authors': [],
            'journal': 'Unknown Journal',
            'year': 'N/A',
            'pmid': '',
            'url': ''
        }
        
        for line in lines:
            if line.startswith('PMID- '):
                pmid = line.replace('PMID- ', '').strip()
                paper['pmid'] = pmid
                paper['url'] = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
            elif line.startswith('TI  - '):
                paper['title'] = line.replace('TI  - ', '').strip()
            elif line.startswith('FAU - '):
                paper['authors'].append(line.replace('FAU - ', '').strip())
            elif line.startswith('JT  - '):
                paper['journal'] = line.replace('JT  - ', '').strip()
            elif line.startswith('DP  - '):
                # Extract year from Date of Publication
                try:
                    paper['year'] = line.replace('DP  - ', '').strip().split(' ')[0]
                except Exception:
                    pass
        
        if paper['pmid']:
            # Format authors
            if len(paper['authors']) > 3:
                paper['authors_str'] = f"{', '.join(paper['authors'][:3])} et al."
            else:
                paper['authors_str'] = ", ".join(paper['authors'])
                
            papers.append(paper)
            
    return papers

if __name__ == "__main__":
    logger.info("Testing PubMed Search...")
    results, error = search_pubmed("Metformin", "Diabetes")
    
    if error:
        logger.info(f"Error: {error}")
    else:
        logger.info(f"Found {len(results)} papers:")
        for p in results:
            logger.info(f"- {p['title']} ({p['year']})")
            logger.info(f"  {p['url']}")
            logger.info("---")
