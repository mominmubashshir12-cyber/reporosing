import pandas as pd
import os
import logging
from datetime import datetime

# Logging setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

KNOWLEDGE_BASE_PATH = "data/learned_facts.tsv"

class KnowledgeBase:
    def __init__(self):
        self.file_path = KNOWLEDGE_BASE_PATH
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        """Create the knowledge base file if it doesn't exist."""
        if not os.path.exists(self.file_path):
            with open(self.file_path, 'w') as f:
                # TSV Header: Head(Drug), Relation, Tail(Disease), Source, VerifiedDate, Confidence
                f.write("head\trelation\ttail\tsource\tverified_date\tconfidence\n")

    def save_fact(self, drug: str, relation: str, disease: str, source: str, confidence: str) -> bool:
        """
        Save a new verified fact to the dataset.
        Prevents duplicates.
        """
        try:
            # Check for duplicates first
            df = self.get_facts()
            # Simple deduplication check
            exists = ((df['head'] == drug) & (df['tail'] == disease)).any()
            
            if exists:
                logger.info(f"Fact {drug}-{disease} already exists in KB.")
                return False

            # Append new fact
            with open(self.file_path, 'a') as f:
                date_str = datetime.now().strftime("%Y-%m-%d")
                # Sanitize inputs to prevent TSV breakage
                clean_source = source.replace('\t', ' ').replace('\n', ' ')
                line = f"{drug}\t{relation}\t{disease}\t{clean_source}\t{date_str}\t{confidence}\n"
                f.write(line)
            
            logger.info(f"Saved fact: {drug} -> {disease}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving fact: {e}")
            return False

    def get_facts(self) -> pd.DataFrame:
        """Load all learned facts."""
        try:
            return pd.read_csv(self.file_path, sep='\t')
        except Exception as e:
            # If empty or error, return empty DF
            return pd.DataFrame(columns=["head", "relation", "tail", "source", "verified_date", "confidence"])

    def export_for_training(self) -> str:
        """
        Returns the path to a training-ready file merging original data + learned facts.
        (Logic to be expanded when 'Retrain' feature is built)
        """
        return self.file_path

# Singleton
_kb = None
import streamlit as st

@st.cache_resource
def get_knowledge_base():
    global _kb
    if _kb is None:
        _kb = KnowledgeBase()
    return _kb
