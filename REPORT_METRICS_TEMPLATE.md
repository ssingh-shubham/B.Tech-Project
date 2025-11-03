# Metrics Template for Report
## Use this to fill in your actual results

## How to Use This Template

1. Run: `python calculate_metrics.py` (from project root)
2. Copy the output values
3. Fill in the placeholders below
4. Copy to your report document

---

## RESULTS SECTION

### Performance Metrics (Threshold = 0.5)

**Precision**: [FILL FROM SCRIPT OUTPUT]
- Interpretation: [FILL]% of predicted matches are correct
- Calculation: TP / (TP + FP)

**Recall**: [FILL FROM SCRIPT OUTPUT]
- Interpretation: [FILL]% of actual matches were found
- Calculation: TP / (TP + FN)

**F1-Score**: [FILL FROM SCRIPT OUTPUT]
- Interpretation: Harmonic mean of precision and recall
- Calculation: 2 × (Precision × Recall) / (Precision + Recall)

**Accuracy**: [FILL FROM SCRIPT OUTPUT]
- Interpretation: Overall correctness of predictions
- Calculation: (TP + TN) / (TP + FP + TN + FN)

### Confusion Matrix

|                | Predicted Match | Predicted No Match | Total |
|----------------|-----------------|-------------------|-------|
| **Actual Match** | TP: [FILL] | FN: [FILL] | [FILL] |
| **Actual No Match** | FP: [FILL] | TN: [FILL] | [FILL] |
| **Total** | [FILL] | [FILL] | [FILL] |

### Metrics at Different Thresholds

| Threshold | Precision | Recall | F1-Score | Use Case |
|-----------|-----------|--------|----------|----------|
| 0.5 | [FILL] | [FILL] | [FILL] | Balanced (Recommended) |
| 0.6 | [FILL] | [FILL] | [FILL] | Higher Precision |
| 0.7 | [FILL] | [FILL] | [FILL] | High Confidence Only |
| 0.75 | [FILL] | [FILL] | [FILL] | Very High Confidence |
| 0.8 | [FILL] | [FILL] | [FILL] | Extremely High Confidence |

---

## DISCUSSION SECTION POINTS

### 1. Precision Analysis
- Our system achieves [FILL]% precision, meaning [FILL] out of [FILL] predicted matches are correct.
- This is achieved through:
  - Robust image matching with MobileFaceNet ([FILL]% average image similarity)
  - Semantic text matching with Sentence-BERT ([FILL]% average text similarity)
  - Adaptive fusion strategy that weights modalities based on agreement

### 2. Recall Analysis
- The recall of [FILL]% indicates we successfully identify [FILL]% of all true matches.
- This is critical for missing person cases where missing even one match can have serious consequences.
- Factors affecting recall:
  - Threshold selection (lower threshold = higher recall)
  - Image quality and face visibility
  - Completeness of text descriptions

### 3. F1-Score Analysis
- Our F1-Score of [FILL] demonstrates balanced performance between precision and recall.
- Comparison with baselines:
  - Image-only: [FILL] F1-Score
  - Text-only: [FILL] F1-Score
  - Fusion (VAPSI): [FILL] F1-Score
- The fusion approach outperforms single-modality methods by [FILL]%.

### 4. Fusion Strategy Effectiveness
- **Both High Agreement**: [FILL]% of matches fall in this category
  - Equal weights (0.5, 0.5) work best
  - Highest confidence matches
  
- **Image High, Text Low**: [FILL]% of matches
  - Image-weighted (0.7, 0.3) compensates for weak text
  - Useful when descriptions are incomplete
  
- **Text High, Image Low**: [FILL]% of matches
  - Text-weighted (0.3, 0.7) compensates for image quality
  - Useful when photos are poor quality
  
- **Both Low**: [FILL]% of matches
  - Equal weights (0.5, 0.5) but lower confidence
  - May need manual verification

### 5. Limitations
- Data quality issues (low-resolution photos, incomplete descriptions)
- Computational complexity increases with database size
- Need for manually verified ground truth for accurate metrics

### 6. Future Improvements
- Better handling of age progression
- Improved text understanding with larger language models
- Learning fusion weights from data
- Incremental matching for scalability

---

## Sample Results (Example - Replace with Your Actual Values)

After running the script, you might see:

```
VAPSI SYSTEM - METRICS REPORT
======================================================================

Threshold: 0.5

Dataset Statistics:
  Total Registered Missing Persons: 7
  Total Reported Sightings: 3
  Total Possible Pairs: 21
  Total Predicted Matches: 7
  High Confidence Matches (>=0.75): 2
  Medium Confidence Matches (0.5-0.75): 5

Confusion Matrix (Estimated):
  True Positives (TP):  5
  False Positives (FP): 2
  False Negatives (FN): 1
  True Negatives (TN):  13

Performance Metrics:
  Precision: 0.7143 (71.43%)
  Recall:    0.8333 (83.33%)
  F1-Score:  0.7692 (76.92%)
  Accuracy:  0.8571 (85.71%)
  Average Similarity Score: 0.6875
```

Copy these values into your report template above!

