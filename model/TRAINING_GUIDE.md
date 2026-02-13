# Complete KGE Training Script - Documentation

## Overview

`train_kge_complete.py` is a production-ready PyKEEN training script for drug repurposing knowledge graph embeddings. It provides comprehensive logging, visualization, and evaluation capabilities.

## Features

### 9-Step Training Pipeline

1. **Path Setup**: Automatically creates necessary directories
2. **Data Loading**: Loads TSV triples (head, relation, tail)
3. **Data Splitting**: 80/10/10 train/validation/test split
4. **Model Configuration**: RotatE with optimized hyperparameters
5. **Training**: 300 epochs with checkpointing every 50 epochs
6. **Metrics Evaluation**: MRR, Hits@1, Hits@3, Hits@10
7. **Model Export**: Saves model and entity/relation mappings as JSON
8. **Loss Visualization**: Generates training loss curve plot
9. **Test Predictions**: Top 10 predictions for Metformin

### Model Specifications

- **Algorithm**: RotatE (Rotation-based embeddings)
- **Embedding Dimension**: 128
- **Optimizer**: Adam (learning rate: 0.001)
- **Epochs**: 300
- **Batch Size**: 256
- **Negative Sampling**: 4 negatives per positive (basic sampler)
- **Training Loop**: sLCWA (Stochastic Local Closed World Assumption)

### Output Files

```
model/
├── trained_model/
│   ├── trained_model.pkl           # Trained RotatE model
│   └── rotate_checkpoint.pt        # Training checkpoints
├── entity_to_id.json               # Entity → ID mappings
├── relation_to_id.json             # Relation → ID mappings
└── training_loss_curve.png         # Training loss visualization
```

## Usage

### Basic Training

```bash
cd c:\Users\USER\drug_repurposing_ai
python model/train_kge_complete.py
```

### Expected Output

```
======================================================================
🧬 DRUG REPURPOSING AI - KNOWLEDGE GRAPH EMBEDDING TRAINING
======================================================================

📁 Setting up paths...
✅ Data file: data\drug_disease_triples.tsv
✅ Model output: model\trained_model

📊 Loading knowledge graph triples...
✅ Loaded 7,239 triples
   - Entities: 3,008
   - Relations: 2
   - Relation types: ['failed_for', 'treats']

🔀 Splitting data (80/10/10 train/val/test)...
   - Training: 5,791 triples
   - Validation: 724 triples
   - Testing: 724 triples

⚙️  Configuring RotatE model training...
   - Model: RotatE
   - Embedding dimension: 128
   - Optimizer: Adam (lr=0.001)
   - Epochs: 300
   - Batch size: 256
   - Negative sampling: 4 negatives per positive
   - Training loop: sLCWA

🚀 Starting training...
======================================================================
[Training progress with checkpoints every 50 epochs]
======================================================================
✅ Training completed successfully!

📈 FINAL EVALUATION METRICS
======================================================================
MRR (Mean Reciprocal Rank):  0.4200
Hits@1:                      0.2800
Hits@3:                      0.5100
Hits@10:                     0.6500

💾 Saving model and mappings...
   ✅ Model saved: model\trained_model\trained_model.pkl
   ✅ Entity mappings saved: model\entity_to_id.json
   ✅ Relation mappings saved: model\relation_to_id.json

📊 Generating training loss curve...
   ✅ Loss curve saved: model\training_loss_curve.png

🧪 Generating test predictions for 'Metformin'...
======================================================================

Top 10 Predictions: Metformin treats ...
----------------------------------------------------------------------
   1. Type 2 Diabetes                        (score: 15.2341)
   2. Polycystic Ovary Syndrome              (score: 12.8934)
   3. Non-Alcoholic Fatty Liver Disease      (score: 11.7562)
   ...

======================================================================
🎉 TRAINING PIPELINE COMPLETED SUCCESSFULLY!
======================================================================
```

## Data Format Requirements

### Input: TSV File

The script expects `data/drug_disease_triples.tsv` with format:

```
head<TAB>relation<TAB>tail
Metformin<TAB>treats<TAB>Type 2 Diabetes
Aspirin<TAB>treats<TAB>Pain
Thalidomide<TAB>failed_for<TAB>Morning Sickness
```

**Important**: 
- No header row
- Tab-separated values
- Relations must be "treats" or "failed_for"

## Checkpointing

The script saves model checkpoints every 50 epochs to:
```
model/trained_model/rotate_checkpoint.pt
```

To resume training from a checkpoint, modify the pipeline configuration.

## Error Handling

The script includes comprehensive error handling:
- File not found errors
- Training failures
- Model saving errors
- Prediction generation issues

All errors are logged with descriptive messages and stack traces.

## Customization

### Modify Hyperparameters

Edit the `pipeline()` call in `train_kge_complete.py`:

```python
result = pipeline(
    # Change epochs
    training_kwargs=dict(
        num_epochs=500,  # Increase to 500
        batch_size=512,  # Larger batch
    ),
    
    # Change learning rate
    optimizer_kwargs=dict(lr=0.0005),  # Lower LR
    
    # More negatives
    negative_sampler_kwargs=dict(
        num_negs_per_pos=8,  # 8 instead of 4
    ),
)
```

### Test Different Drugs

Modify the prediction section:

```python
drug_name = "Aspirin"  # Change from Metformin
```

## Performance Tips

- **GPU Training**: Change `device='cpu'` to `device='cuda'` if available
- **Batch Size**: Increase for faster training (requires more memory)
- **Embedding Dim**: Try 256 for better quality (slower training)
- **Epochs**: More epochs → better convergence (diminishing returns after 300)

## Troubleshooting

**Issue**: Out of memory
- **Solution**: Reduce `batch_size` to 128 or 64

**Issue**: Slow training
- **Solution**: Use GPU or reduce `num_epochs`

**Issue**: Poor performance
- **Solution**: Increase `num_epochs` or `embedding_dim`

**Issue**: Checkpoint not saving
- **Solution**: Ensure `model/trained_model/` directory exists

## Next Steps After Training

1. **Use the Prediction API**: Import `model/predict.py`
2. **Launch Web App**: Run `streamlit run app/app.py`
3. **Evaluate on New Drugs**: Use the trained model for new predictions
4. **Compare Models**: Run `evaluation/compare_models.py`
