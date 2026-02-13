import torch
from pykeen.triples import TriplesFactory
from pykeen.pipeline import pipeline
from pykeen.models import RotatE
import pandas as pd
import json

print("="*50)
print("DRUG REPURPOSING AI - MODEL TRAINING")
print("="*50)

# Load triples
import os
print("\nLoading knowledge graph triples...")
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
triples_path = os.path.join(base_dir, 'data', 'drug_disease_triples.tsv')

tf = TriplesFactory.from_path(triples_path)

print(f"Total entities: {tf.num_entities}")
print(f"Total relations: {tf.num_relations}")
print(f"Total triples: {tf.num_triples}")

# Split data: 80% train, 10% validation, 10% test
training, testing, validation = tf.split(
    ratios=[0.8, 0.1, 0.1], 
    random_state=42
)

print(f"\nTraining triples: {training.num_triples}")
print(f"Validation triples: {validation.num_triples}")
print(f"Testing triples: {testing.num_triples}")

print("\nStarting model training...")
print("This will take 10-20 minutes on CPU...")

result = pipeline(
    training=training,
    testing=testing,
    validation=validation,
    
    # Model configuration
    model='RotatE',
    model_kwargs=dict(
        embedding_dim=128,    # Size of each entity embedding vector
    ),
    
    # Training configuration
    optimizer='Adam',
    optimizer_kwargs=dict(lr=0.001),
    training_loop='sLCWA',    # Stochastic Local Closed World Assumption
    training_kwargs=dict(
        num_epochs=300,
        batch_size=256,
    ),
    
    # Negative sampling (needed for knowledge graph training)
    negative_sampler='basic',
    negative_sampler_kwargs=dict(
        num_negs_per_pos=4,
    ),
    
    # Evaluation
    evaluator='rankbased',
    evaluation_kwargs=dict(batch_size=64),
    
    random_seed=42,
    device='cpu',    # Change to 'cuda' if you have GPU
    result_tracker='console', # Print progress
)

# Print evaluation metrics
print("\n" + "="*50)
print("EVALUATION RESULTS")
print("="*50)

metrics = result.metric_results.to_df()
print(metrics.to_string())

# Save the trained model
save_dir = os.path.join(base_dir, 'model', 'trained_model')
result.save_to_directory(save_dir)
print(f"\nModel saved to {save_dir}")

# Save entity-to-id mapping (needed for predictions later)
# Verify if result.training has entity_to_id, otherwise use tf
entity_to_id = tf.entity_to_id
relation_to_id = tf.relation_to_id

id_map_dir = os.path.join(base_dir, 'model')
with open(os.path.join(id_map_dir, 'entity_to_id.json'), 'w') as f:
    json.dump(entity_to_id, f)
with open(os.path.join(id_map_dir, 'relation_to_id.json'), 'w') as f:
    json.dump(relation_to_id, f)

print("Entity and relation mappings saved!")
