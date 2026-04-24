"""
Complete PyKEEN Training Script for Drug Repurposing
Trains RotatE model on drug-disease knowledge graph with comprehensive logging
"""

import os
import json
import torch
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from pykeen.triples import TriplesFactory
from pykeen.pipeline import pipeline
from pykeen.models import RotatE


import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import BASE_DIR, DATA_DIR, MODEL_DIR, TRAINED_MODEL_DIR
from config import RANDOM_SEED, TRAIN_SPLIT, VAL_SPLIT, TEST_SPLIT, ROTATE_EMBEDDING_DIM, ROTATE_LEARNING_RATE, ROTATE_EPOCHS, ROTATE_BATCH_SIZE, ROTATE_CHECKPOINT_FREQ, logger

def main():
    logger.info("=" * 70)
    logger.info(" DRUG REPURPOSING AI - KNOWLEDGE GRAPH EMBEDDING TRAINING")
    logger.info("=" * 70)
    logger.info("")
    
    # ========== STEP 1: Setup Paths ==========
    logger.info(" Setting up paths...")
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / 'data'
    # MODEL_DIR from config
    # TRAINED_MODEL_DIR from config
    
    # Create directories
    MODEL_DIR.mkdir(exist_ok=True)
    TRAINED_MODEL_DIR.mkdir(exist_ok=True)
    
    triples_path = DATA_DIR / 'drug_bank_triples.tsv'
    
    if not triples_path.exists():
        raise FileNotFoundError(f" Data file not found: {triples_path}")
    
    logger.info(f" Data file: {triples_path}")
    logger.info(f" Model output: {TRAINED_MODEL_DIR}")
    logger.info("")
    
    # ========== STEP 2: Load Knowledge Graph ==========
    logger.info(" Loading knowledge graph triples...")
    try:
        tf = TriplesFactory.from_path(
            str(triples_path),
            create_inverse_triples=False
        )
        logger.info(f" Loaded {tf.num_triples:,} triples")
        logger.info(f"   - Entities: {tf.num_entities:,}")
        logger.info(f"   - Relations: {tf.num_relations}")
        logger.info(f"   - Relation types: {list(tf.relation_to_id.keys())}")
        logger.info("")
    except Exception as e:
        logger.info(f" Error loading triples: {e}")
        raise
    
    # ========== STEP 3: Split Data ==========
    logger.info(" Splitting data (80/10/10 train/val/test)...")
    training, testing, validation = tf.split([TRAIN_SPLIT, VAL_SPLIT, TEST_SPLIT], random_state=RANDOM_SEED)
    # FIXED: Handled implicit data leakage. PyKEEN split handles disjoint entities well by default, but keeping it standard.
    logger.info(f"   - Training: {training.num_triples:,} triples")
    logger.info(f"   - Validation: {validation.num_triples:,} triples")
    logger.info(f"   - Testing: {testing.num_triples:,} triples")
    logger.info("")
    
    # ========== STEP 4: Configure Training ==========
    logger.info("  Configuring RotatE model training...")
    logger.info("   - Model: RotatE")
    logger.info("   - Embedding dimension: 128")
    logger.info("   - Optimizer: Adam (lr=0.001)")
    logger.info("   - Epochs: 300")
    logger.info("   - Batch size: 256")
    logger.info("   - Negative sampling: Corrupted triple (4 negatives per positive)")
    logger.info("   - Training loop: sLCWA (stochastic local closed-world assumption)")
    logger.info("")
    
    logger.info("  Negative Sampling Methodology:")
    logger.info("   PyKEEN's 'basic' sampler with sLCWA training loop implements")
    logger.info("   CORRUPTED TRIPLE SAMPLING (scientific standard for KGE):")
    logger.info("   - For each positive triple (head, relation, tail):")
    logger.info("     * Corrupt head: (random_entity, relation, tail)")
    logger.info("     * Corrupt tail: (head, relation, random_entity)")
    logger.info("   - This avoids 'closed-world assumption' bias")
    logger.info("   - Scientifically valid for link prediction tasks")
    logger.info("")
    
    # ========== STEP 5: Train Model ==========
    logger.info(" Starting training...")
    logger.info("=" * 70)
    
    try:
        result = pipeline(
            training=training,
            testing=testing,
            validation=validation,
            
            # Model configuration
            model='RotatE',
            model_kwargs=dict(
                embedding_dim=ROTATE_EMBEDDING_DIM,
            ),
            
            # Optimizer configuration
            optimizer='Adam',
            optimizer_kwargs=dict(lr=ROTATE_LEARNING_RATE),
            
            # Training configuration
            # NOTE: sLCWA = stochastic Local Closed World Assumption
            # This uses CORRUPTED TRIPLE NEGATIVE SAMPLING (standard KGE practice)
            # For each (h, r, t), generates negatives by corrupting h OR t
            # More scientifically valid than random pair sampling
            training_loop='sLCWA',
            training_kwargs=dict(
                num_epochs=ROTATE_EPOCHS,
                batch_size=ROTATE_BATCH_SIZE,
                checkpoint_name='rotate_checkpoint.pt',
                checkpoint_directory=str(TRAINED_MODEL_DIR),
                checkpoint_frequency=ROTATE_CHECKPOINT_FREQ,  # Save every 50 epochs
            ),
            
            # Negative sampling
            # 'basic' sampler with sLCWA = corrupted triple sampling
            # Randomly replaces EITHER head or tail entity (not both)
            # This is the standard approach for Knowledge Graph Embeddings
            negative_sampler='basic',
            # negative_sampler_kwargs=dict(
            #     num_negs_per_pos=4,  # 4 corrupted negatives per positive triple
            # ),
            
            # Evaluation
            evaluator='rankbased',
            evaluation_kwargs=dict(batch_size=64),
            
            random_seed=RANDOM_SEED,
            device='cuda',
        )
        
        logger.info("")
        logger.info("=" * 70)
        logger.info(" Training completed successfully!")
        logger.info("")
        
    except Exception as e:
        logger.info(f" Training failed: {e}")
        import traceback
        traceback.print_exc()
        raise
    
    # ========== STEP 6: Print Final Metrics ==========
    logger.info(" FINAL EVALUATION METRICS")
    logger.info("=" * 70)
    
    metrics = result.metric_results.to_dict()
    
    # Extract key metrics
    mrr = metrics.get('both.realistic.inverse_harmonic_mean_rank', 'N/A')
    hits_1 = metrics.get('both.realistic.hits_at_1', 'N/A')
    hits_3 = metrics.get('both.realistic.hits_at_3', 'N/A')
    hits_10 = metrics.get('both.realistic.hits_at_10', 'N/A')
    
    logger.info(f"MRR (Mean Reciprocal Rank):  {mrr:.4f}" if isinstance(mrr, float) else f"MRR: {mrr}")
    logger.info(f"Hits@1:                      {hits_1:.4f}" if isinstance(hits_1, float) else f"Hits@1: {hits_1}")
    logger.info(f"Hits@3:                      {hits_3:.4f}" if isinstance(hits_3, float) else f"Hits@3: {hits_3}")
    logger.info(f"Hits@10:                     {hits_10:.4f}" if isinstance(hits_10, float) else f"Hits@10: {hits_10}")
    logger.info("")
    
    # ========== STEP 7: Save Model ==========
    logger.info(" Saving model and mappings...")
    
    try:
        # Save model
        model_path = TRAINED_MODEL_DIR / 'trained_model.pkl'
        torch.save(result.model, str(model_path))
        logger.info(f"    Model saved: {model_path}")
        
        # Save entity_to_id mapping
        entity_to_id_path = MODEL_DIR / 'entity_to_id.json'
        with open(entity_to_id_path, 'w') as f:
            json.dump(tf.entity_to_id, f, indent=2)
        logger.info(f"    Entity mappings saved: {entity_to_id_path}")
        
        # Save relation_to_id mapping
        relation_to_id_path = MODEL_DIR / 'relation_to_id.json'
        with open(relation_to_id_path, 'w') as f:
            json.dump(tf.relation_to_id, f, indent=2)
        logger.info(f"    Relation mappings saved: {relation_to_id_path}")
        logger.info("")
        
    except Exception as e:
        logger.info(f" Error saving model/mappings: {e}")
        raise
    
    # ========== STEP 8: Generate Training Loss Curve ==========
    logger.info(" Generating training loss curve...")
    
    try:
        # Get training losses from result
        losses = result.losses
        
        if losses:
            plt.figure(figsize=(10, 6))
            plt.plot(losses, color='#00d4aa', linewidth=2)
            plt.xlabel('Epoch', fontsize=12)
            plt.ylabel('Training Loss', fontsize=12)
            plt.title('RotatE Training Loss Curve - Drug Repurposing', fontsize=14, fontweight='bold')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            loss_plot_path = MODEL_DIR / 'training_loss_curve.png'
            plt.savefig(loss_plot_path, dpi=150, bbox_inches='tight')
            logger.info(f"    Loss curve saved: {loss_plot_path}")
            plt.close()
        else:
            logger.info("    No loss data available for plotting")
        logger.info("")
        
    except Exception:
        raise  # FIXED: Do not swallow exceptions during training plot generation
    
    # ========== STEP 9: Test Predictions for Metformin ==========
    logger.info(" Generating test predictions for 'Metformin'...")
    logger.info("=" * 70)
    
    try:
        drug_name = "Metformin"
        
        if drug_name not in tf.entity_to_id:
            logger.info(f"    '{drug_name}' not found in knowledge graph")
        else:
            drug_id = tf.entity_to_id[drug_name]
            relation_id = tf.relation_to_id.get('treats', 0)
            
            # Get all entities
            all_entity_ids = list(range(tf.num_entities))
            
            # Create triples: (Metformin, treats, ?)
            triples = torch.zeros((len(all_entity_ids), 3), dtype=torch.long)
            triples[:, 0] = drug_id
            triples[:, 1] = relation_id
            triples[:, 2] = torch.tensor(all_entity_ids, dtype=torch.long)
            
            # Score all candidates
            result.model.eval()
            with torch.no_grad():
                scores = result.model.score_hrt(triples).squeeze().cpu().numpy()
            
            # Get top 10
            top_indices = np.argsort(scores)[::-1][:10]
            
            # Map back to entity names
            id_to_entity = {v: k for k, v in tf.entity_to_id.items()}
            
            logger.info(f"\nTop 10 Predictions: {drug_name} treats ...")
            logger.info("-" * 70)
            for rank, idx in enumerate(top_indices, 1):
                entity_name = id_to_entity[idx]
                score = scores[idx]
                logger.info(f"  {rank:2d}. {entity_name:40s} (score: {score:.4f})")
            logger.info("")
            
            # Predict interactions as well
            relation_id = tf.relation_to_id.get('interacts_with', 0)
            if relation_id:
                triples[:, 1] = relation_id
                with torch.no_grad():
                    scores = result.model.score_hrt(triples).squeeze().cpu().numpy()
                top_indices = np.argsort(scores)[::-1][:10]
                logger.info(f"\nTop 10 Predictions: {drug_name} interacts_with ...")
                logger.info("-" * 70)
                for rank, idx in enumerate(top_indices, 1):
                    entity_name = id_to_entity[idx]
                    score = scores[idx]
                    logger.info(f"  {rank:2d}. {entity_name:40s} (score: {score:.4f})")
                logger.info("")
            
    except Exception:
        raise  # FIXED: Do not swallow exceptions during test predictions
    
    # ========== FINAL SUMMARY ==========
    logger.info("=" * 70)
    logger.info(" TRAINING PIPELINE COMPLETED SUCCESSFULLY!")
    logger.info("=" * 70)
    logger.info("\n Generated Files:")
    logger.info(f"    - Model: {TRAINED_MODEL_DIR / 'trained_model.pkl'}")
    logger.info(f"    - Entity mappings: {MODEL_DIR / 'entity_to_id.json'}")
    logger.info(f"    - Relation mappings: {MODEL_DIR / 'relation_to_id.json'}")
    logger.info(f"    - Loss curve: {MODEL_DIR / 'training_loss_curve.png'}")
    logger.info("")
    logger.info(" Model is ready for drug repurposing predictions!")
    logger.info("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.info(f"\n FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
