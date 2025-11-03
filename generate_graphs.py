"""
Generate comprehensive graphs for VAPSI system evaluation
Creates visualizations for metrics, confusion matrices, and comparisons
"""

import json
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from pathlib import Path
import seaborn as sns

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 11

# Create output directory
output_dir = Path('evaluation_graphs')
output_dir.mkdir(exist_ok=True)

# Load data
with open('optimized_thresholds_results.json', 'r') as f:
    optimized_data = json.load(f)

with open('model_evaluation_results.json', 'r') as f:
    original_data = json.load(f)

# Extract data
image_opt = optimized_data['image_model']
text_opt = optimized_data['text_model']
fusion_opt = optimized_data['fusion_model']

image_orig = original_data['image']
text_orig = original_data['text']
fusion_orig = original_data['fusion']


# ============================================================================
# 1. Performance Metrics Comparison (Bar Chart)
# ============================================================================
def plot_metrics_comparison():
    """Compare precision, recall, F1-score, and accuracy across models"""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Performance Metrics Comparison: Original vs Optimized', fontsize=16, fontweight='bold')
    
    models = ['Image Model', 'Text Model', 'Fusion Model']
    metrics_data = {
        'Precision': {
            'original': [image_orig['precision'], text_orig['precision'], fusion_orig['precision']],
            'optimized': [image_opt['precision'], text_opt['precision'], fusion_opt['precision']]
        },
        'Recall': {
            'original': [image_orig['recall'], text_orig['recall'], fusion_orig['recall']],
            'optimized': [image_opt['recall'], text_opt['recall'], fusion_opt['recall']]
        },
        'F1-Score': {
            'original': [image_orig['f1_score'], text_orig['f1_score'], fusion_orig['f1_score']],
            'optimized': [image_opt['f1_score'], text_opt['f1_score'], fusion_opt['f1_score']]
        },
        'Accuracy': {
            'original': [image_orig['accuracy'], text_orig['accuracy'], fusion_orig['accuracy']],
            'optimized': [image_opt['accuracy'], text_opt['accuracy'], fusion_opt['accuracy']]
        }
    }
    
    x = np.arange(len(models))
    width = 0.35
    
    for idx, (metric_name, metric_values) in enumerate(metrics_data.items()):
        ax = axes[idx // 2, idx % 2]
        
        bars1 = ax.bar(x - width/2, metric_values['original'], width, 
                      label='Original', color='#3498db', alpha=0.8)
        bars2 = ax.bar(x + width/2, metric_values['optimized'], width, 
                      label='Optimized', color='#2ecc71', alpha=0.8)
        
        # Add value labels on bars
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.3f}',
                       ha='center', va='bottom', fontsize=9)
        
        ax.set_ylabel('Score', fontweight='bold')
        ax.set_title(f'{metric_name}', fontweight='bold', fontsize=12)
        ax.set_xticks(x)
        ax.set_xticklabels(models, rotation=15, ha='right')
        ax.set_ylim([0, max(max(metric_values['original']), max(metric_values['optimized'])) * 1.15])
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / '1_metrics_comparison.png', dpi=300, bbox_inches='tight')
    print(f"Saved: {output_dir / '1_metrics_comparison.png'}")
    plt.close()


# ============================================================================
# 2. Confusion Matrices
# ============================================================================
def plot_confusion_matrices():
    """Plot confusion matrices for all models"""
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    fig.suptitle('Confusion Matrices: Original vs Optimized', fontsize=16, fontweight='bold')
    
    models_data = [
        ('Image Model', image_orig, image_opt),
        ('Text Model', text_orig, text_opt),
        ('Fusion Model', fusion_orig, fusion_opt)
    ]
    
    for model_idx, (model_name, orig_data, opt_data) in enumerate(models_data):
        # Original
        cm_orig = np.array([[orig_data['tn'], orig_data['fp']],
                           [orig_data['fn'], orig_data['tp']]])
        
        ax1 = axes[0, model_idx]
        sns.heatmap(cm_orig, annot=True, fmt='d', cmap='Blues', ax=ax1, 
                   cbar_kws={'label': 'Count'}, vmin=0, vmax=max(cm_orig.max(), opt_data['tp']+opt_data['fp']))
        ax1.set_title(f'{model_name} - Original', fontweight='bold')
        ax1.set_ylabel('Actual', fontweight='bold')
        ax1.set_xlabel('Predicted', fontweight='bold')
        ax1.set_xticklabels(['No Match', 'Match'])
        ax1.set_yticklabels(['No Match', 'Match'])
        
        # Optimized
        cm_opt = np.array([[opt_data['tn'], opt_data['fp']],
                          [opt_data['fn'], opt_data['tp']]])
        
        ax2 = axes[1, model_idx]
        sns.heatmap(cm_opt, annot=True, fmt='d', cmap='Greens', ax=ax2,
                   cbar_kws={'label': 'Count'}, vmin=0, vmax=max(cm_orig.max(), opt_data['tp']+opt_data['fp']))
        ax2.set_title(f'{model_name} - Optimized', fontweight='bold')
        ax2.set_ylabel('Actual', fontweight='bold')
        ax2.set_xlabel('Predicted', fontweight='bold')
        ax2.set_xticklabels(['No Match', 'Match'])
        ax2.set_yticklabels(['No Match', 'Match'])
    
    plt.tight_layout()
    plt.savefig(output_dir / '2_confusion_matrices.png', dpi=300, bbox_inches='tight')
    print(f"Saved: {output_dir / '2_confusion_matrices.png'}")
    plt.close()


# ============================================================================
# 3. Improvement Analysis
# ============================================================================
def plot_improvements():
    """Visualize improvements in each metric"""
    fig, ax = plt.subplots(figsize=(12, 8))
    
    metrics = ['Precision', 'Recall', 'F1-Score', 'Accuracy']
    models = ['Image Model', 'Text Model', 'Fusion Model']
    
    improvements = {
        'Image Model': [
            image_opt['precision'] - image_orig['precision'],
            image_opt['recall'] - image_orig['recall'],
            image_opt['f1_score'] - image_orig['f1_score'],
            image_opt['accuracy'] - image_orig['accuracy']
        ],
        'Text Model': [
            text_opt['precision'] - text_orig['precision'],
            text_opt['recall'] - text_orig['recall'],
            text_opt['f1_score'] - text_orig['f1_score'],
            text_opt['accuracy'] - text_orig['accuracy']
        ],
        'Fusion Model': [
            fusion_opt['precision'] - fusion_orig['precision'],
            fusion_opt['recall'] - fusion_orig['recall'],
            fusion_opt['f1_score'] - fusion_orig['f1_score'],
            fusion_opt['accuracy'] - fusion_orig['accuracy']
        ]
    }
    
    x = np.arange(len(metrics))
    width = 0.25
    
    for i, model in enumerate(models):
        values = improvements[model]
        colors = ['#e74c3c' if v < 0 else '#2ecc71' for v in values]
        bars = ax.bar(x + i*width, values, width, label=model, color=colors, alpha=0.8)
        
        # Add value labels
        for bar, val in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{val:+.3f}', ha='center', va='bottom' if val > 0 else 'top', fontsize=9)
    
    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    ax.set_ylabel('Improvement', fontweight='bold', fontsize=12)
    ax.set_xlabel('Metric', fontweight='bold', fontsize=12)
    ax.set_title('Performance Improvement After Optimization', fontweight='bold', fontsize=14)
    ax.set_xticks(x + width)
    ax.set_xticklabels(metrics)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / '3_improvements.png', dpi=300, bbox_inches='tight')
    print(f"Saved: {output_dir / '3_improvements.png'}")
    plt.close()


# ============================================================================
# 4. F1-Score Comparison (Focused)
# ============================================================================
def plot_f1_comparison():
    """Focused view on F1-Score improvements"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    models = ['Image Model', 'Text Model', 'Fusion Model']
    f1_original = [image_orig['f1_score'], text_orig['f1_score'], fusion_orig['f1_score']]
    f1_optimized = [image_opt['f1_score'], text_opt['f1_score'], fusion_opt['f1_score']]
    
    x = np.arange(len(models))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, f1_original, width, label='Original', 
                   color='#3498db', alpha=0.8, edgecolor='black', linewidth=1.5)
    bars2 = ax.bar(x + width/2, f1_optimized, width, label='Optimized', 
                   color='#2ecc71', alpha=0.8, edgecolor='black', linewidth=1.5)
    
    # Add value labels
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.4f}\n({height*100:.2f}%)',
                   ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # Add improvement arrows
    for i, (orig, opt) in enumerate(zip(f1_original, f1_optimized)):
        if opt > orig:
            improvement = opt - orig
            ax.annotate('', xy=(x[i] + width/2, opt), xytext=(x[i] - width/2, orig),
                       arrowprops=dict(arrowstyle='->', color='#e74c3c', lw=2))
            ax.text(x[i], (orig + opt) / 2, f'+{improvement:.4f}',
                   ha='center', va='center', fontsize=10, fontweight='bold',
                   bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))
    
    ax.set_ylabel('F1-Score', fontweight='bold', fontsize=12)
    ax.set_xlabel('Model', fontweight='bold', fontsize=12)
    ax.set_title('F1-Score Comparison: Original vs Optimized', fontweight='bold', fontsize=14)
    ax.set_xticks(x)
    ax.set_xticklabels(models)
    ax.set_ylim([0, max(f1_optimized) * 1.15])
    ax.legend(fontsize=11)
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / '4_f1_score_comparison.png', dpi=300, bbox_inches='tight')
    print(f"Saved: {output_dir / '4_f1_score_comparison.png'}")
    plt.close()


# ============================================================================
# 5. Precision-Recall Trade-off
# ============================================================================
def plot_precision_recall_tradeoff():
    """Plot precision-recall scatter for all models"""
    fig, ax = plt.subplots(figsize=(10, 8))
    
    models_data = [
        ('Image\n(Original)', image_orig['precision'], image_orig['recall'], '#3498db', 'o', 200),
        ('Image\n(Optimized)', image_opt['precision'], image_opt['recall'], '#2980b9', 's', 200),
        ('Text\n(Original)', text_orig['precision'], text_orig['recall'], '#e67e22', 'o', 200),
        ('Text\n(Optimized)', text_opt['precision'], text_opt['recall'], '#d35400', 's', 200),
        ('Fusion\n(Original)', fusion_orig['precision'], fusion_orig['recall'], '#9b59b6', 'o', 200),
        ('Fusion\n(Optimized)', fusion_opt['precision'], fusion_opt['recall'], '#8e44ad', 's', 200),
    ]
    
    for label, prec, rec, color, marker, size in models_data:
        ax.scatter(rec, prec, s=size, c=color, marker=marker, 
                  label=label, edgecolors='black', linewidth=1.5, alpha=0.8)
        ax.annotate(label, (rec, prec), xytext=(5, 5), textcoords='offset points',
                   fontsize=9, fontweight='bold')
    
    # Draw lines connecting original to optimized
    ax.plot([image_orig['recall'], image_opt['recall']], 
           [image_orig['precision'], image_opt['precision']], 
           'k--', alpha=0.3, linewidth=1)
    ax.plot([text_orig['recall'], text_opt['recall']], 
           [text_orig['precision'], text_opt['precision']], 
           'k--', alpha=0.3, linewidth=1)
    ax.plot([fusion_orig['recall'], fusion_opt['recall']], 
           [fusion_orig['precision'], fusion_opt['precision']], 
           'k--', alpha=0.3, linewidth=1)
    
    ax.set_xlabel('Recall', fontweight='bold', fontsize=12)
    ax.set_ylabel('Precision', fontweight='bold', fontsize=12)
    ax.set_title('Precision-Recall Trade-off', fontweight='bold', fontsize=14)
    ax.set_xlim([0.4, 1.05])
    ax.set_ylim([0.4, 0.65])
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower left', fontsize=9, ncol=2)
    
    plt.tight_layout()
    plt.savefig(output_dir / '5_precision_recall_tradeoff.png', dpi=300, bbox_inches='tight')
    print(f"Saved: {output_dir / '5_precision_recall_tradeoff.png'}")
    plt.close()


# ============================================================================
# 6. Confusion Matrix Components
# ============================================================================
def plot_confusion_components():
    """Visualize TP, FP, FN, TN for all models"""
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    fig.suptitle('Confusion Matrix Components: Original vs Optimized', fontsize=16, fontweight='bold')
    
    models_data = [
        ('Image Model', image_orig, image_opt),
        ('Text Model', text_orig, text_opt),
        ('Fusion Model', fusion_orig, fusion_opt)
    ]
    
    components = ['TP', 'FP', 'FN', 'TN']
    colors = ['#2ecc71', '#e74c3c', '#f39c12', '#3498db']
    
    for model_idx, (model_name, orig_data, opt_data) in enumerate(models_data):
        # Original
        orig_values = [orig_data['tp'], orig_data['fp'], orig_data['fn'], orig_data['tn']]
        ax1 = axes[0, model_idx]
        bars1 = ax1.bar(components, orig_values, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
        for bar, val in zip(bars1, orig_values):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(val)}', ha='center', va='bottom', fontweight='bold')
        ax1.set_title(f'{model_name} - Original', fontweight='bold')
        ax1.set_ylabel('Count', fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)
        
        # Optimized
        opt_values = [opt_data['tp'], opt_data['fp'], opt_data['fn'], opt_data['tn']]
        ax2 = axes[1, model_idx]
        bars2 = ax2.bar(components, opt_values, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
        for bar, val in zip(bars2, opt_values):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(val)}', ha='center', va='bottom', fontweight='bold')
        ax2.set_title(f'{model_name} - Optimized', fontweight='bold')
        ax2.set_ylabel('Count', fontweight='bold')
        ax2.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / '6_confusion_components.png', dpi=300, bbox_inches='tight')
    print(f"Saved: {output_dir / '6_confusion_components.png'}")
    plt.close()


# ============================================================================
# 7. Overall Performance Radar Chart
# ============================================================================
def plot_radar_chart():
    """Radar chart for overall performance comparison"""
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
    
    metrics = ['Precision', 'Recall', 'F1-Score', 'Accuracy']
    num_vars = len(metrics)
    
    # Compute angles
    angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
    angles += angles[:1]  # Complete the circle
    
    # Data for each model
    models = {
        'Image (Orig)': [image_orig['precision'], image_orig['recall'], 
                        image_orig['f1_score'], image_orig['accuracy']],
        'Image (Opt)': [image_opt['precision'], image_opt['recall'], 
                       image_opt['f1_score'], image_opt['accuracy']],
        'Text (Orig)': [text_orig['precision'], text_orig['recall'], 
                       text_orig['f1_score'], text_orig['accuracy']],
        'Text (Opt)': [text_opt['precision'], text_opt['recall'], 
                      text_opt['f1_score'], text_opt['accuracy']],
        'Fusion (Orig)': [fusion_orig['precision'], fusion_orig['recall'], 
                        fusion_orig['f1_score'], fusion_orig['accuracy']],
        'Fusion (Opt)': [fusion_opt['precision'], fusion_opt['recall'], 
                        fusion_opt['f1_score'], fusion_opt['accuracy']],
    }
    
    colors = ['#3498db', '#2ecc71', '#e67e22', '#d35400', '#9b59b6', '#8e44ad']
    styles = ['-', '--', '-', '--', '-', '--']
    linewidths = [2, 2.5, 2, 2.5, 2, 2.5]
    
    for idx, (model_name, values) in enumerate(models.items()):
        values += values[:1]  # Complete the circle
        ax.plot(angles, values, 'o-', linewidth=linewidths[idx], label=model_name,
               color=colors[idx], linestyle=styles[idx], markersize=6)
        ax.fill(angles, values, alpha=0.15, color=colors[idx])
    
    # Customize
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(metrics, fontsize=11, fontweight='bold')
    ax.set_ylim(0, 1)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(['0.2', '0.4', '0.6', '0.8', '1.0'], fontsize=9)
    ax.set_ylabel('Score', fontweight='bold', fontsize=12, labelpad=20)
    ax.set_title('Overall Performance Comparison (Radar Chart)', 
                fontweight='bold', fontsize=14, pad=20)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=9)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / '7_radar_chart.png', dpi=300, bbox_inches='tight')
    print(f"Saved: {output_dir / '7_radar_chart.png'}")
    plt.close()


# ============================================================================
# 8. Threshold Values Visualization
# ============================================================================
def plot_thresholds():
    """Visualize threshold values before and after optimization"""
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    fig.suptitle('Threshold Optimization', fontsize=16, fontweight='bold')
    
    # Image threshold
    ax1 = axes[0]
    thresholds_img = [image_orig['threshold'], image_opt['threshold']]
    ax1.bar(['Original', 'Optimized'], thresholds_img, 
           color=['#3498db', '#2ecc71'], alpha=0.8, edgecolor='black', linewidth=1.5)
    for i, (label, val) in enumerate(zip(['Original', 'Optimized'], thresholds_img)):
        ax1.text(i, val, f'{val:.2f}', ha='center', va='bottom', 
                fontweight='bold', fontsize=12)
    ax1.set_ylabel('Threshold Value', fontweight='bold')
    ax1.set_title('Image Model Threshold', fontweight='bold')
    ax1.set_ylim([0, 0.8])
    ax1.grid(axis='y', alpha=0.3)
    
    # Text threshold
    ax2 = axes[1]
    thresholds_txt = [text_orig['threshold'], text_opt['threshold']]
    ax2.bar(['Original', 'Optimized'], thresholds_txt, 
           color=['#3498db', '#2ecc71'], alpha=0.8, edgecolor='black', linewidth=1.5)
    for i, (label, val) in enumerate(zip(['Original', 'Optimized'], thresholds_txt)):
        ax2.text(i, val, f'{val:.2f}', ha='center', va='bottom', 
                fontweight='bold', fontsize=12)
    ax2.set_ylabel('Threshold Value', fontweight='bold')
    ax2.set_title('Text Model Threshold', fontweight='bold')
    ax2.set_ylim([0, 0.8])
    ax2.grid(axis='y', alpha=0.3)
    
    # Fusion threshold
    ax3 = axes[2]
    thresholds_fus = [fusion_orig['threshold'], fusion_opt['fusion_threshold']]
    ax3.bar(['Original', 'Optimized'], thresholds_fus, 
           color=['#3498db', '#2ecc71'], alpha=0.8, edgecolor='black', linewidth=1.5)
    for i, (label, val) in enumerate(zip(['Original', 'Optimized'], thresholds_fus)):
        ax3.text(i, val, f'{val:.2f}', ha='center', va='bottom', 
                fontweight='bold', fontsize=12)
    ax3.set_ylabel('Threshold Value', fontweight='bold')
    ax3.set_title('Fusion Model Threshold', fontweight='bold')
    ax3.set_ylim([0, 0.8])
    ax3.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / '8_thresholds.png', dpi=300, bbox_inches='tight')
    print(f"Saved: {output_dir / '8_thresholds.png'}")
    plt.close()


# ============================================================================
# 9. Summary Dashboard
# ============================================================================
def plot_summary_dashboard():
    """Create a comprehensive summary dashboard"""
    fig = plt.figure(figsize=(20, 12))
    gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
    
    # 1. F1-Score comparison (top-left, large)
    ax1 = fig.add_subplot(gs[0, :2])
    models = ['Image Model', 'Text Model', 'Fusion Model']
    f1_orig = [image_orig['f1_score'], text_orig['f1_score'], fusion_orig['f1_score']]
    f1_opt = [image_opt['f1_score'], text_opt['f1_score'], fusion_opt['f1_score']]
    x = np.arange(len(models))
    width = 0.35
    ax1.bar(x - width/2, f1_orig, width, label='Original', color='#3498db', alpha=0.8)
    ax1.bar(x + width/2, f1_opt, width, label='Optimized', color='#2ecc71', alpha=0.8)
    for i, (orig, opt) in enumerate(zip(f1_orig, f1_opt)):
        ax1.text(i, max(orig, opt) + 0.01, f'+{opt-orig:.4f}', 
                ha='center', fontweight='bold', color='#e74c3c')
    ax1.set_ylabel('F1-Score', fontweight='bold')
    ax1.set_title('F1-Score Improvement', fontweight='bold', fontsize=12)
    ax1.set_xticks(x)
    ax1.set_xticklabels(models)
    ax1.legend()
    ax1.grid(axis='y', alpha=0.3)
    
    # 2. Improvement summary (top-right)
    ax2 = fig.add_subplot(gs[0, 2])
    improvements = [
        optimized_data['improvements']['image_improvement'],
        optimized_data['improvements']['text_improvement'],
        optimized_data['improvements']['fusion_improvement']
    ]
    colors_imp = ['#2ecc71' if imp > 0 else '#e74c3c' for imp in improvements]
    ax2.barh(models, improvements, color=colors_imp, alpha=0.8, edgecolor='black')
    for i, imp in enumerate(improvements):
        ax2.text(imp, i, f'{imp:+.4f}', va='center', 
                ha='right' if imp < 0 else 'left', fontweight='bold')
    ax2.axvline(x=0, color='black', linestyle='-', linewidth=1)
    ax2.set_xlabel('Improvement', fontweight='bold')
    ax2.set_title('F1-Score Improvements', fontweight='bold', fontsize=12)
    ax2.grid(axis='x', alpha=0.3)
    
    # 3. Confusion matrix - Image (middle-left)
    ax3 = fig.add_subplot(gs[1, 0])
    cm_img = np.array([[image_opt['tn'], image_opt['fp']],
                       [image_opt['fn'], image_opt['tp']]])
    sns.heatmap(cm_img, annot=True, fmt='d', cmap='Blues', ax=ax3, cbar=False)
    ax3.set_title('Image Model (Optimized)', fontweight='bold')
    ax3.set_ylabel('Actual')
    ax3.set_xlabel('Predicted')
    
    # 4. Confusion matrix - Text (middle-center)
    ax4 = fig.add_subplot(gs[1, 1])
    cm_txt = np.array([[text_opt['tn'], text_opt['fp']],
                       [text_opt['fn'], text_opt['tp']]])
    sns.heatmap(cm_txt, annot=True, fmt='d', cmap='Oranges', ax=ax4, cbar=False)
    ax4.set_title('Text Model (Optimized)', fontweight='bold')
    ax4.set_ylabel('Actual')
    ax4.set_xlabel('Predicted')
    
    # 5. Confusion matrix - Fusion (middle-right)
    ax5 = fig.add_subplot(gs[1, 2])
    cm_fus = np.array([[fusion_opt['tn'], fusion_opt['fp']],
                       [fusion_opt['fn'], fusion_opt['tp']]])
    sns.heatmap(cm_fus, annot=True, fmt='d', cmap='Purples', ax=ax5, cbar=False)
    ax5.set_title('Fusion Model (Optimized)', fontweight='bold')
    ax5.set_ylabel('Actual')
    ax5.set_xlabel('Predicted')
    
    # 6. Metrics comparison (bottom)
    ax6 = fig.add_subplot(gs[2, :])
    metrics = ['Precision', 'Recall', 'F1-Score', 'Accuracy']
    img_metrics = [image_opt['precision'], image_opt['recall'], 
                   image_opt['f1_score'], image_opt['accuracy']]
    txt_metrics = [text_opt['precision'], text_opt['recall'], 
                   text_opt['f1_score'], text_opt['accuracy']]
    fus_metrics = [fusion_opt['precision'], fusion_opt['recall'], 
                   fusion_opt['f1_score'], fusion_opt['accuracy']]
    
    x = np.arange(len(metrics))
    width = 0.25
    ax6.bar(x - width, img_metrics, width, label='Image', color='#3498db', alpha=0.8)
    ax6.bar(x, txt_metrics, width, label='Text', color='#e67e22', alpha=0.8)
    ax6.bar(x + width, fus_metrics, width, label='Fusion', color='#9b59b6', alpha=0.8)
    ax6.set_ylabel('Score', fontweight='bold')
    ax6.set_title('All Metrics Comparison (Optimized)', fontweight='bold', fontsize=12)
    ax6.set_xticks(x)
    ax6.set_xticklabels(metrics)
    ax6.legend()
    ax6.grid(axis='y', alpha=0.3)
    ax6.set_ylim([0, 1])
    
    fig.suptitle('VAPSI System - Performance Evaluation Dashboard', 
                fontsize=16, fontweight='bold', y=0.98)
    
    plt.savefig(output_dir / '9_summary_dashboard.png', dpi=300, bbox_inches='tight')
    print(f"Saved: {output_dir / '9_summary_dashboard.png'}")
    plt.close()


# ============================================================================
# Main execution
# ============================================================================
if __name__ == '__main__':
    print("="*70)
    print("GENERATING EVALUATION GRAPHS")
    print("="*70)
    print(f"\nOutput directory: {output_dir.absolute()}\n")
    
    try:
        plot_metrics_comparison()
        plot_confusion_matrices()
        plot_improvements()
        plot_f1_comparison()
        plot_precision_recall_tradeoff()
        plot_confusion_components()
        plot_radar_chart()
        plot_thresholds()
        plot_summary_dashboard()
        
        print("\n" + "="*70)
        print("ALL GRAPHS GENERATED SUCCESSFULLY!")
        print("="*70)
        print(f"\nTotal graphs saved: 9")
        print(f"Location: {output_dir.absolute()}")
        print("\nGenerated files:")
        for i in range(1, 10):
            print(f"  {i}. {output_dir / f'{i}_*.png'} (check for exact filename)")
        
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()

