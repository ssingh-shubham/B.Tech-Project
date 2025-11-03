# VAPSI System - Evaluation Graphs Documentation

## Overview

This document catalogs all the visualization graphs generated for the VAPSI system evaluation. All graphs compare the **Original** configuration against the **Optimized** configuration (after threshold and weight optimization).

**Graphs Location**: `evaluation_graphs/` directory

---

## Generated Graphs

### 1. Performance Metrics Comparison (`1_metrics_comparison.png`)

**Description**: Side-by-side comparison of Precision, Recall, F1-Score, and Accuracy across all three models (Image, Text, Fusion) before and after optimization.

**Key Insights**:
- Visual comparison of all four key metrics
- Shows improvements in F1-Score for all models
- Highlights trade-offs between precision and recall

**Use Case**: Overview of overall system performance improvements

---

### 2. Confusion Matrices (`2_confusion_matrices.png`)

**Description**: Heatmaps showing confusion matrices for all three models in both original and optimized configurations.

**Layout**: 
- Row 1: Original configurations
- Row 2: Optimized configurations
- Columns: Image Model | Text Model | Fusion Model

**Key Insights**:
- Shows TP, FP, FN, TN values for each model
- Visual comparison of error reduction
- Identifies which models improved most in reducing false positives/negatives

**Use Case**: Detailed error analysis and classification performance

---

### 3. Improvement Analysis (`3_improvements.png`)

**Description**: Bar chart showing the absolute improvement (positive or negative) for each metric across all models.

**Key Insights**:
- Positive values (green) indicate improvements
- Negative values (red) indicate decreases
- Shows which metrics improved most for each model
- Highlights overall optimization effectiveness

**Use Case**: Quick view of optimization impact

---

### 4. F1-Score Comparison (`4_f1_score_comparison.png`)

**Description**: Focused view on F1-Score improvements with improvement arrows and annotations.

**Key Features**:
- Side-by-side bars for original vs optimized
- Improvement arrows showing gains
- Percentage and absolute value annotations
- Highlighted improvements in red text boxes

**Key Insights**:
- Image Model: 66.25% → 68.10% (+1.85%)
- Text Model: 65.35% → 67.23% (+1.88%)
- Fusion Model: 66.51% → 67.05% (+0.54%)

**Use Case**: Primary metric visualization for reports and presentations

---

### 5. Precision-Recall Trade-off (`5_precision_recall_tradeoff.png`)

**Description**: Scatter plot showing precision vs recall for all model configurations.

**Key Features**:
- Each point represents a model configuration
- Lines connect original to optimized versions
- Different colors/markers for each model
- Shows the precision-recall trade-off

**Key Insights**:
- Visualizes the balance between precision and recall
- Shows which optimizations favored recall vs precision
- Identifies optimal operating points

**Use Case**: Understanding the precision-recall relationship

---

### 6. Confusion Matrix Components (`6_confusion_components.png`)

**Description**: Bar charts showing individual components (TP, FP, FN, TN) of confusion matrices for all models.

**Layout**:
- Row 1: Original configurations
- Row 2: Optimized configurations
- Columns: Image | Text | Fusion

**Key Insights**:
- Shows breakdown of classification results
- Color-coded: TP (green), FP (red), FN (orange), TN (blue)
- Easy comparison of component changes

**Use Case**: Detailed component analysis

---

### 7. Overall Performance Radar Chart (`7_radar_chart.png`)

**Description**: Polar/radar chart showing all four metrics (Precision, Recall, F1-Score, Accuracy) for all model configurations.

**Key Features**:
- Radial axes for each metric
- Multiple models overlaid for comparison
- Filled areas for better visualization
- Original vs Optimized comparison

**Key Insights**:
- Holistic view of model performance
- Identifies strengths and weaknesses
- Shows balanced vs imbalanced models

**Use Case**: Comprehensive performance overview

---

### 8. Threshold Values Visualization (`8_thresholds.png`)

**Description**: Bar charts showing threshold values before and after optimization for Image, Text, and Fusion models.

**Key Insights**:
- Image threshold: 0.70 → 0.60 (reduced)
- Text threshold: 0.60 → 0.65 (increased)
- Fusion threshold: 0.65 → 0.60 (reduced)

**Use Case**: Understanding threshold optimization decisions

---

### 9. Summary Dashboard (`9_summary_dashboard.png`)

**Description**: Comprehensive dashboard combining multiple visualizations into one panel.

**Components**:
1. **Top-Left**: F1-Score comparison with improvements
2. **Top-Right**: Horizontal bar chart of F1 improvements
3. **Middle Row**: Optimized confusion matrices (Image, Text, Fusion)
4. **Bottom**: All metrics comparison bar chart

**Key Features**:
- Single-page overview of all key results
- Perfect for presentations and reports
- Combines the most important visualizations

**Use Case**: Executive summary and presentation material

---

## Graph Statistics

- **Total Graphs Generated**: 9
- **Format**: PNG (300 DPI, high resolution)
- **Color Scheme**: 
  - Original: Blue shades (#3498db)
  - Optimized: Green shades (#2ecc71)
  - Improvements: Green (positive) / Red (negative)
- **Style**: Professional, publication-ready

---

## Key Findings from Graphs

### Overall Improvements
1. **All models show F1-Score improvements** after optimization
2. **Image Model** shows the highest absolute F1-Score (68.10%)
3. **Text Model** shows the largest F1 improvement (+1.88%)
4. **Recall improvements** are significant across all models
5. **Precision trade-offs** are acceptable given recall gains

### Model-Specific Insights

**Image Model**:
- Reduced threshold (0.70 → 0.60) improved recall significantly
- Higher false positives but lower false negatives
- Best overall F1-Score achieved

**Text Model**:
- Increased threshold (0.60 → 0.65) improved precision
- Reduced false positives while maintaining high recall
- Most balanced improvement

**Fusion Model**:
- Optimized weights improve recall
- Better handling of edge cases
- Maintains competitive F1-Score

---

## Usage Recommendations

### For Project Reports
- **Use Graph #4** (F1-Score Comparison) for executive summary
- **Use Graph #2** (Confusion Matrices) for detailed analysis
- **Use Graph #9** (Summary Dashboard) for presentations

### For Technical Documentation
- **Use Graph #1** (Metrics Comparison) for comprehensive metrics
- **Use Graph #6** (Confusion Components) for detailed breakdown
- **Use Graph #7** (Radar Chart) for holistic view

### For Presentations
- **Use Graph #9** (Summary Dashboard) - single comprehensive view
- **Use Graph #4** (F1-Score) - key metric focus
- **Use Graph #5** (Precision-Recall) - trade-off discussion

---

## Technical Details

### Generation Script
- **Script**: `generate_graphs.py`
- **Dependencies**: matplotlib, seaborn, numpy
- **Data Sources**: 
  - `optimized_thresholds_results.json`
  - `model_evaluation_results.json`

### Customization
To regenerate graphs with different styles or data:
1. Modify `generate_graphs.py`
2. Adjust color schemes, sizes, or layouts
3. Run: `python generate_graphs.py`

### File Formats
All graphs are saved as:
- **Format**: PNG
- **Resolution**: 300 DPI
- **Size**: Optimized for print and presentation
- **Color Mode**: RGB

---

## Conclusion

All 9 graphs provide comprehensive visual analysis of the VAPSI system's performance before and after optimization. These visualizations can be used in:
- Project documentation
- Research papers
- Presentations
- Technical reports
- Performance analysis

The graphs are designed to be publication-ready and suitable for academic and professional presentations.

---

**Generated**: Evaluation graphs for VAPSI system optimization analysis
**Location**: `evaluation_graphs/` directory
**Script**: `generate_graphs.py`

