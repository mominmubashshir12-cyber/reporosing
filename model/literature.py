from Bio import Entrez
import pandas as pd
import networkx as nx
from typing import List, Dict, Optional, Any, Tuple
from collections import Counter
import re

# Set email as required by NCBI
Entrez.email = "drug.repurposing.ai@example.com"

class LiteratureModel:
    def __init__(self):
        self.cache = {}
        
    def search_pubmed(self, query: str, max_results: int = 10) -> Tuple[List[Dict], Optional[str]]:
        """
        Search PubMed for papers matching the query.
        Returns a list of papers with title, authors, journal, year, abstract, and pubmed_url.
        """
        try:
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
                
            # 2. Fetch details (Medline format for easier parsing of fields)
            handle = Entrez.efetch(
                db="pubmed", 
                id=id_list, 
                rettype="medline", 
                retmode="text"
            )
            papers_txt = handle.read()
            handle.close()
            
            papers = self._parse_medline(papers_txt)
            return papers, None
            
        except Exception as e:
            return [], f"PubMed search error: {str(e)}"

    def _parse_medline(self, text: str) -> List[Dict]:
        """Parse Medline text format to extract fields including Abstract."""
        papers = []
        records = text.strip().split('\n\n')
        
        for record in records:
            lines = record.split('\n')
            paper = {
                'title': 'No title', 'authors': [], 'journal': 'Unknown', 
                'year': 'N/A', 'pmid': '', 'abstract': '', 'url': '', 'citations': []
            }
            
            current_tag = ""
            for line in lines:
                if len(line) > 4 and line[4] == '-':
                    tag = line[:4].strip()
                    content = line[6:].strip()
                    current_tag = tag
                else:
                    content = line.strip()
                    
                if current_tag == 'PMID':
                    paper['pmid'] = content
                    paper['url'] = f"https://pubmed.ncbi.nlm.nih.gov/{content}/"
                elif current_tag == 'TI':
                    paper['title'] = content if paper['title'] == 'No title' else paper['title'] + " " + content
                elif current_tag == 'AB':
                    paper['abstract'] += " " + content
                elif current_tag == 'FAU':
                     paper['authors'].append(content)
                elif current_tag == 'JT':
                    paper['journal'] = content
                elif current_tag == 'DP':
                    if paper['year'] == 'N/A':
                        try:
                            paper['year'] = content.split(' ')[0]
                        except Exception:
                            pass
            
            # Format authors
            paper['abstract'] = paper['abstract'].strip()
            if len(paper['authors']) > 3:
                paper['authors_str'] = f"{', '.join(paper['authors'][:3])} et al."
            else:
                paper['authors_str'] = ", ".join(paper['authors'])

            if paper['pmid']:
                papers.append(paper)
                
        return papers

    def search_clinical_trials(self, query: str, max_results: int = 10) -> Tuple[List[Dict], Optional[str]]:
        """
        Search ClinicalTrials.gov for clinical trial data.
        Returns a list of trials with NCT ID, title, status, phase, conditions, interventions.
        """
        try:
            import requests
            url = "https://clinicaltrials.gov/api/v2/studies"
            params = {
                "query.term": query,
                "pageSize": max_results,
                "format": "json"
            }
            
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            studies = data.get("studies", [])
            
            trials = []
            for study in studies:
                protocol = study.get("protocolSection", {})
                id_module = protocol.get("identificationModule", {})
                status_module = protocol.get("statusModule", {})
                design_module = protocol.get("designModule", {})
                conditions_module = protocol.get("conditionsModule", {})
                arms_module = protocol.get("armsInterventionsModule", {})
                
                nct_id = id_module.get("nctId", "N/A")
                title = id_module.get("officialTitle", id_module.get("briefTitle", "No Title"))
                status = status_module.get("overallStatus", "Unknown")
                
                # Phase
                phases = design_module.get("phases", [])
                phase = ", ".join(phases) if phases else "Not Specified"
                
                # Conditions
                conditions = conditions_module.get("conditions", [])
                conditions_str = ", ".join(conditions[:3]) if conditions else "N/A"
                
                # Interventions
                interventions = arms_module.get("interventions", [])
                intervention_names = [i.get("name", "") for i in interventions[:3]]
                interventions_str = ", ".join(intervention_names) if intervention_names else "N/A"
                
                trials.append({
                    'nct_id': nct_id,
                    'title': title,
                    'status': status,
                    'phase': phase,
                    'conditions': conditions_str,
                    'interventions': interventions_str,
                    'url': f"https://clinicaltrials.gov/study/{nct_id}"
                })
                
            return trials, None
            
        except Exception as e:
            return [], f"ClinicalTrials.gov search error: {str(e)}"

    def search_arxiv(self, query: str, max_results: int = 10) -> Tuple[List[Dict], Optional[str]]:
        """
        Search Arxiv for papers.
        Returns a list of papers with title, authors, year, abstract, and url.
        """
        try:
            import requests
            import xml.etree.ElementTree as ET
            import urllib.parse
            
            encoded_query = urllib.parse.quote(query)
            url = f"http://export.arxiv.org/api/query?search_query=all:{encoded_query}&start=0&max_results={max_results}"
            
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            entries = root.findall('atom:entry', ns)
            
            papers = []
            for entry in entries:
                title = entry.find('atom:title', ns).text.strip().replace('\n', ' ')
                authors_elements = entry.findall('atom:author', ns)
                authors = [a.find('atom:name', ns).text for a in authors_elements[:5]]
                authors_str = ", ".join(authors[:3])
                if len(authors) > 3:
                    authors_str += " et al."
                    
                published = entry.find('atom:published', ns).text[:10]
                year = published[:4]
                summary = entry.find('atom:summary', ns).text.strip()
                link = entry.find('atom:id', ns).text
                
                papers.append({
                    'title': title,
                    'authors_str': authors_str,
                    'journal': 'arXiv Preprint',
                    'year': year,
                    'abstract': summary,
                    'url': link,
                    'pmid': '',  # For consistency with PubMed format
                    'citations': []
                })
                
            return papers, None
            
        except Exception as e:
            return [], f"Arxiv search error: {str(e)}"

    def search_google_news(self, query: str, max_results: int = 10) -> Tuple[List[Dict], Optional[str]]:
        """
        Search Google News RSS for articles.
        Returns a list of articles with title, source, link, published date.
        """
        try:
            import requests
            import xml.etree.ElementTree as ET
            import urllib.parse
            
            encoded_query = urllib.parse.quote(f"{query} drug research")
            url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
            
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            items = root.findall('.//item')
            
            articles = []
            for item in items[:max_results]:
                title = item.find('title').text
                link = item.find('link').text
                pub_date = item.find('pubDate').text if item.find('pubDate') is not None else "Recent"
                
                # Extract source from title if present
                source = "Google News"
                if " - " in title:
                    parts = title.rsplit(" - ", 1)
                    title = parts[0]
                    source = parts[1]
                
                articles.append({
                    'title': title,
                    'source': source,
                    'url': link,
                    'published': pub_date,
                    'abstract': title  # Use title as excerpt for consistency
                })
                
            return articles, None
            
        except Exception as e:
            return [], f"Google News search error: {str(e)}"

    def summarize_abstract(self, text: str, num_sentences: int = 2) -> str:
        """
        Simple extractive summarization based on word frequency.
        Returns top N sentences.
        """
        if not text:
            return "No abstract available."
            
        # Split into sentences (naive)
        sentences = re.split(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?)\s', text)
        if len(sentences) <= num_sentences:
            return text
            
        # Calculate word frequency
        words = re.findall(r'\w+', text.lower())
        word_freq = Counter(words)
        
        # Score sentences
        scores = []
        for s in sentences:
            s_words = re.findall(r'\w+', s.lower())
            if not s_words:
                scores.append(0)
                continue
            score = sum(word_freq[w] for w in s_words) / len(s_words) # Valid normalized score
            scores.append((score, s))
            
        # Get top N
        scores.sort(key=lambda x: x[0], reverse=True)
        top_sentences = [x[1] for x in scores[:num_sentences]]
        
        return " ".join(top_sentences)

    def get_citation_graph(self, pmids: List[str]) -> Dict[str, Any]:
        """
        Simulate a citation graph (PubMed citation data is hard to get in bulk without API keys/restrictions).
        Constructs a graph linking papers to the query node.
        """
        nodes = []
        edges = []
        
        # Central Node (Query/Topic)
        nodes.append({'id': 'Topic', 'label': 'Research Topic', 'group': 'topic', 'value': 20})
        
        for pmid in pmids:
            # Paper Node
            nodes.append({'id': pmid, 'label': f"PMID:{pmid}", 'group': 'paper', 'value': 10})
            edges.append({'from': 'Topic', 'to': pmid, 'label': 'relevant'})
            
        return {'nodes': nodes, 'edges': edges}

    def analyze_paper(self, abstract: str) -> Dict[str, Any]:
        """
        Perform a structured analysis of the abstract to extract key insights.
        Simulates an LLM-based extraction using heuristic sentence classification.
        """
        if not abstract:
            return {
                'goals': [], 'findings': [], 'limitations': [], 
                'uniqueness': "Analysis pending full text availability.",
                'future_scope': []
            }
            
        sentences = re.split(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?)\s', abstract)
        
        analysis = {
            'goals': [],
            'findings': [],
            'limitations': [],
            'uniqueness': [],
            'future_scope': []
        }
        
        # Heuristic keywords/patterns
        patterns = {
            'goals': [r'aimed to', r'investigated', r'examined', r'objective', r'purpose', r'we study', r'to determine'],
            'findings': [r'results show', r'found that', r'demonstrated', r'observed', r'revealed', r'concluded'],
            'limitations': [r'limitation', r'however', r'although', r'challenge', r'loophole', r'pain point', r'fail', r'problem'],
            'future_scope': [r'future', r'further', r'warrant', r'needed', r'suggest', r'potential', r'scope']
        }
        
        for sent in sentences:
            s_lower = sent.lower()
            
            # Classify sentences
            for category, regex_list in patterns.items():
                if any(re.search(p, s_lower) for p in regex_list):
                    analysis[category].append(sent)
                    
        # Post-processing for uniqueness/strategy
        if not analysis['goals']:
            analysis['goals'].append("Goal not explicitly stated in abstract.")
            analysis['uniqueness'] = "Standard investigation approach."
        elif len(analysis['goals']) > 1:
            analysis['uniqueness'] = f"This study is unique in its focus on {analysis['goals'][0][:50]}..."
        else:
            analysis['uniqueness'] = "Standard investigation approach."
        
        # --- Advanced Predictive Logic ("Extraordinary Techniques") ---
        
        # 1. Predict Future Scope if missing
        if not analysis['future_scope']:
            analysis['future_scope'] = self._predict_future_scope(analysis['findings'], analysis['limitations'])
            
        # 2. Generate Research Catalyst (Hypothesis)
        analysis['catalyst'] = self._generate_catalyst(analysis['findings'], analysis['goals'])

        # Synthesize "Strategy"
        if analysis['limitations']:
             analysis['strategy'] = "To overcome these limitations, future work could integrate multi-omics data or extended clinical cohorts."
        else:
             analysis['strategy'] = "Current methodology appears robust; expansion to other disease models is recommended."

        return analysis

    def _predict_future_scope(self, findings: List[str], limitations: List[str]) -> List[str]:
        """Heuristic prediction of future scope based on content analysis."""
        predictions = []
        text_content = " ".join(findings + limitations).lower()
        
        if "in vitro" in text_content or "cell line" in text_content:
            predictions.append("Validation in animal models (in vivo) to confirm efficacy.")
        elif "in vivo" in text_content or "mice" in text_content or "rat" in text_content:
            predictions.append("Clinical trials to assess safety and efficacy in humans.")
            
        if "small sample" in text_content or "pilot" in text_content:
            predictions.append("Large-scale multi-center cohort studies for statistical validation.")
            
        if "correlation" in text_content or "association" in text_content:
            predictions.append("Mechanistic studies to establish causality rather than just correlation.")
            
        if not predictions:
            predictions.append("Integration with transcriptomics to identify downstream molecular targets.")
            predictions.append("Longitudinal studies to assess long-term safety and durability.")
            
        return predictions

    def _generate_catalyst(self, findings: List[str], goals: List[str]) -> str:
        """Generate a novel research hypothesis."""
        base_hypothesis = "Investigating the synergestic effect of this mechanism with immunotherapy could yield breakthrough results."
        
        text_content = " ".join(findings).lower()
        
        if "resistance" in text_content:
            return "Hypothesis: Linking this pathway to epigenetic modulation could reverse drug resistance."
        if "metabolic" in text_content or "glucose" in text_content:
            return "Hypothesis: This target may also regulate mitochondrial dynamics, offering a dual therapeutic angle for aging."
        if "inflammation" in text_content:
            return "Hypothesis: Targeting this axis specifically in microglial cells could prevent neurodegeneration."
            
        return base_hypothesis

_lit_model = LiteratureModel()

import streamlit as st

@st.cache_resource
def get_literature_model():
    return _lit_model
