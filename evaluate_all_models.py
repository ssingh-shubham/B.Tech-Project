"""
Comprehensive Model Evaluation Script
Evaluates Image Model, Text Model, and Combined Fusion Model on test datasets
"""

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from PIL import Image
from sentence_transformers import SentenceTransformer, util
from sklearn.metrics import (accuracy_score, confusion_matrix,
                             precision_recall_fscore_support)
from torch.utils.data import DataLoader
from torchvision import transforms
from tqdm import tqdm

# Add paths
sys.path.append(str(Path(__file__).parent / 'Backend'))

from dataset_pairs import combined_pairs_dataset
from model import MobileFaceNet

# Configuration
IMAGE_CHECKPOINT = 'Backend/checkpoints/mobilefacenet_pairs.pth'
IMAGE_ROOT = 'Backend/data/lfw-deepfunneled'
IMAGE_MATCH_TEST = 'Backend/data/matchpairsDevTest.csv'
IMAGE_MISMATCH_TEST = 'Backend/data/mismatchpairsDevTest.csv'
TEXT_DESCRIPTIONS = 'Backend/text_data/physical_descriptions.csv'
TEXT_TEST_FILE = 'Backend/text_data/test.csv'

IMAGE_THRESHOLD = 0.70
TEXT_THRESHOLD = 0.60
FUSION_THRESHOLD = 0.65

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Image preprocessing for inference (no augmentation)
inference_transform = transforms.Compose([
    transforms.Resize((112, 112)),
    transforms.ToTensor(),
    transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])
])


def evaluate_image_model():
    """Evaluate MobileFaceNet on test dataset"""
    print("\n" + "="*70)
    print("EVALUATING IMAGE MODEL (MobileFaceNet)")
    print("="*70)
    
    try:
        # Load dataset
        test_dataset = combined_pairs_dataset(
            IMAGE_ROOT, 
            IMAGE_MATCH_TEST, 
            IMAGE_MISMATCH_TEST,
            transform=inference_transform
        )
        test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False, num_workers=0)
        
        # Load model
        model = MobileFaceNet(embedding_size=128).to(device)
        checkpoint = torch.load(IMAGE_CHECKPOINT, map_location=device)
        model.load_state_dict(checkpoint['model_state'])
        model.eval()
        
        all_labels = []
        all_scores = []
        
        print("Processing image pairs...")
        with torch.no_grad():
            for img1, img2, labels in tqdm(test_loader, desc="Image pairs"):
                img1 = img1.to(device)
                img2 = img2.to(device)
                
                # Test-Time Augmentation (flip and average)
                emb1 = model(img1)
                emb2 = model(img2)
                
                # Horizontal flip
                img1_flip = torch.flip(img1, dims=[-1])
                img2_flip = torch.flip(img2, dims=[-1])
                emb1_flip = model(img1_flip)
                emb2_flip = model(img2_flip)
                
                # Average and normalize
                emb1_avg = F.normalize((emb1 + emb1_flip) * 0.5, dim=1)
                emb2_avg = F.normalize((emb2 + emb2_flip) * 0.5, dim=1)
                
                cos_sim = F.cosine_similarity(emb1_avg, emb2_avg).cpu().numpy()
                all_scores.extend(cos_sim)
                all_labels.extend(labels.numpy())
        
        all_scores = np.array(all_scores)
        all_labels = np.array(all_labels)
        
        # Calculate predictions at threshold
        preds = (all_scores >= IMAGE_THRESHOLD).astype(int)
        
        # Calculate metrics
        precision, recall, f1, _ = precision_recall_fscore_support(all_labels, preds, average='binary', zero_division=0)
        accuracy = accuracy_score(all_labels, preds)
        
        # Confusion matrix
        tn, fp, fn, tp = confusion_matrix(all_labels, preds).ravel()
        
        results = {
            'model': 'Image Model (MobileFaceNet)',
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1),
            'accuracy': float(accuracy),
            'tp': int(tp),
            'fp': int(fp),
            'fn': int(fn),
            'tn': int(tn),
            'average_score': float(all_scores.mean()),
            'positive_scores_mean': float(all_scores[all_labels == 1].mean()) if (all_labels == 1).any() else 0.0,
            'negative_scores_mean': float(all_scores[all_labels == 0].mean()) if (all_labels == 0).any() else 0.0,
            'threshold': IMAGE_THRESHOLD,
            'total_samples': len(all_labels)
        }
        
        print(f"\n[IMAGE MODEL RESULTS]")
        print(f"  Total Samples: {results['total_samples']}")
        print(f"  Precision: {results['precision']:.4f} ({results['precision']*100:.2f}%)")
        print(f"  Recall: {results['recall']:.4f} ({results['recall']*100:.2f}%)")
        print(f"  F1-Score: {results['f1_score']:.4f} ({results['f1_score']*100:.2f}%)")
        print(f"  Accuracy: {results['accuracy']:.4f} ({results['accuracy']*100:.2f}%)")
        print(f"  Confusion Matrix: TP={results['tp']}, FP={results['fp']}, FN={results['fn']}, TN={results['tn']}")
        print(f"  Average Similarity Score: {results['average_score']:.4f}")
        
        return results, all_scores, all_labels
        
    except Exception as e:
        print(f"Error evaluating image model: {e}")
        import traceback
        traceback.print_exc()
        return None, None, None


def evaluate_text_model():
    """Evaluate Sentence-BERT on text descriptions"""
    print("\n" + "="*70)
    print("EVALUATING TEXT MODEL (Sentence-BERT)")
    print("="*70)
    
    try:
        # Load text descriptions with similarity scores
        df = pd.read_csv(TEXT_DESCRIPTIONS)
        
        # Extract description pairs and ground truth
        all_scores = []
        all_labels = []
        
        # Load Sentence-BERT model
        try:
            text_model = SentenceTransformer('all-MiniLM-L6-v2')
            print("Sentence-BERT model loaded successfully")
        except Exception as e:
            print(f"Error loading Sentence-BERT: {e}")
            return None, None, None
        
        print("Processing text pairs...")
        for idx, row in tqdm(df.iterrows(), total=len(df), desc="Text pairs"):
            desc1 = str(row['description1'])
            desc2 = str(row['description2'])
            similarity_ground_truth = float(row['similarity_score'])
            
            # Calculate similarity using Sentence-BERT
            emb1 = text_model.encode(desc1, convert_to_tensor=True, normalize_embeddings=True)
            emb2 = text_model.encode(desc2, convert_to_tensor=True, normalize_embeddings=True)
            score = float(util.cos_sim(emb1, emb2).item())
            
            # Use ground truth similarity > 0.5 as label (you can adjust this)
            # Or use the matching_attributes if available
            label = 1 if similarity_ground_truth >= 0.5 else 0
            
            all_scores.append(score)
            all_labels.append(label)
        
        all_scores = np.array(all_scores)
        all_labels = np.array(all_labels)
        
        # Calculate predictions at threshold
        preds = (all_scores >= TEXT_THRESHOLD).astype(int)
        
        # Calculate metrics
        precision, recall, f1, _ = precision_recall_fscore_support(all_labels, preds, average='binary', zero_division=0)
        accuracy = accuracy_score(all_labels, preds)
        
        # Confusion matrix
        if len(np.unique(all_labels)) > 1:
            tn, fp, fn, tp = confusion_matrix(all_labels, preds).ravel()
        else:
            # Single class - adjust
            if all_labels[0] == 1:
                tp, fp, fn, tn = len(all_labels), 0, 0, 0
            else:
                tp, fp, fn, tn = 0, 0, 0, len(all_labels)
        
        results = {
            'model': 'Text Model (Sentence-BERT)',
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1),
            'accuracy': float(accuracy),
            'tp': int(tp),
            'fp': int(fp),
            'fn': int(fn),
            'tn': int(tn),
            'average_score': float(all_scores.mean()),
            'positive_scores_mean': float(all_scores[all_labels == 1].mean()) if (all_labels == 1).any() else 0.0,
            'negative_scores_mean': float(all_scores[all_labels == 0].mean()) if (all_labels == 0).any() else 0.0,
            'threshold': TEXT_THRESHOLD,
            'total_samples': len(all_labels)
        }
        
        print(f"\n[TEXT MODEL RESULTS]")
        print(f"  Total Samples: {results['total_samples']}")
        print(f"  Precision: {results['precision']:.4f} ({results['precision']*100:.2f}%)")
        print(f"  Recall: {results['recall']:.4f} ({results['recall']*100:.2f}%)")
        print(f"  F1-Score: {results['f1_score']:.4f} ({results['f1_score']*100:.2f}%)")
        print(f"  Accuracy: {results['accuracy']:.4f} ({results['accuracy']*100:.2f}%)")
        print(f"  Confusion Matrix: TP={results['tp']}, FP={results['fp']}, FN={results['fn']}, TN={results['tn']}")
        print(f"  Average Similarity Score: {results['average_score']:.4f}")
        
        return results, all_scores, all_labels
        
    except Exception as e:
        print(f"Error evaluating text model: {e}")
        import traceback
        traceback.print_exc()
        return None, None, None


def evaluate_combined_fusion(image_scores, image_labels, text_scores, text_labels):
    """Evaluate combined fusion model"""
    print("\n" + "="*70)
    print("EVALUATING COMBINED FUSION MODEL")
    print("="*70)
    
    try:
        # We need to align image and text scores
        # For simplicity, we'll use the minimum length and pair them
        min_len = min(len(image_scores), len(text_scores))
        
        img_scores = image_scores[:min_len]
        txt_scores = text_scores[:min_len]
        labels = image_labels[:min_len]  # Use image labels as reference
        
        all_image_scores = []
        all_text_scores = []
        all_combined_scores = []
        all_labels = []
        all_categories = []
        
        print("Processing fusion pairs...")
        for i in tqdm(range(min_len), desc="Fusion pairs"):
            img_s = img_scores[i]
            txt_s = txt_scores[i]
            label = int(labels[i])
            
            # Fusion logic (from serve_pairs.py)
            img_high = img_s >= IMAGE_THRESHOLD
            txt_high = txt_s >= TEXT_THRESHOLD
            
            if img_high and txt_high:
                category = "both_high"
                weights = (0.5, 0.5)
            elif img_high and not txt_high:
                category = "image_high_text_low"
                weights = (0.7, 0.3)
            elif not img_high and txt_high:
                category = "text_high_image_low"
                weights = (0.3, 0.7)
            else:
                category = "both_low"
                weights = (0.5, 0.5)
            
            combined = weights[0] * img_s + weights[1] * txt_s
            
            all_image_scores.append(img_s)
            all_text_scores.append(txt_s)
            all_combined_scores.append(combined)
            all_labels.append(label)
            all_categories.append(category)
        
        all_image_scores = np.array(all_image_scores)
        all_text_scores = np.array(all_text_scores)
        all_combined_scores = np.array(all_combined_scores)
        all_labels = np.array(all_labels)
        
        # Calculate predictions at fusion threshold
        preds = (all_combined_scores >= FUSION_THRESHOLD).astype(int)
        
        # Calculate metrics
        precision, recall, f1, _ = precision_recall_fscore_support(all_labels, preds, average='binary', zero_division=0)
        accuracy = accuracy_score(all_labels, preds)
        
        # Confusion matrix
        tn, fp, fn, tp = confusion_matrix(all_labels, preds).ravel()
        
        # Category distribution
        category_counts = {}
        for cat in all_categories:
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        results = {
            'model': 'Combined Fusion Model',
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1),
            'accuracy': float(accuracy),
            'tp': int(tp),
            'fp': int(fp),
            'fn': int(fn),
            'tn': int(tn),
            'average_image_score': float(all_image_scores.mean()),
            'average_text_score': float(all_text_scores.mean()),
            'average_combined_score': float(all_combined_scores.mean()),
            'threshold': FUSION_THRESHOLD,
            'total_samples': len(all_labels),
            'category_distribution': category_counts
        }
        
        print(f"\n[FUSION MODEL RESULTS]")
        print(f"  Total Samples: {results['total_samples']}")
        print(f"  Precision: {results['precision']:.4f} ({results['precision']*100:.2f}%)")
        print(f"  Recall: {results['recall']:.4f} ({results['recall']*100:.2f}%)")
        print(f"  F1-Score: {results['f1_score']:.4f} ({results['f1_score']*100:.2f}%)")
        print(f"  Accuracy: {results['accuracy']:.4f} ({results['accuracy']*100:.2f}%)")
        print(f"  Confusion Matrix: TP={results['tp']}, FP={results['fp']}, FN={results['fn']}, TN={results['tn']}")
        print(f"  Average Image Score: {results['average_image_score']:.4f}")
        print(f"  Average Text Score: {results['average_text_score']:.4f}")
        print(f"  Average Combined Score: {results['average_combined_score']:.4f}")
        print(f"  Category Distribution: {results['category_distribution']}")
        
        return results
        
    except Exception as e:
        print(f"Error evaluating fusion model: {e}")
        import traceback
        traceback.print_exc()
        return None


def generate_comparison_report(image_results, text_results, fusion_results):
    """Generate comprehensive comparison report"""
    print("\n" + "="*70)
    print("COMPREHENSIVE MODEL COMPARISON")
    print("="*70)
    
    print("\n" + "-"*70)
    print("PERFORMANCE METRICS COMPARISON")
    print("-"*70)
    print(f"{'Metric':<20} {'Image Model':<20} {'Text Model':<20} {'Fusion Model':<20}")
    print("-"*70)
    
    if image_results:
        img_prec = f"{image_results['precision']:.4f}"
        img_rec = f"{image_results['recall']:.4f}"
        img_f1 = f"{image_results['f1_score']:.4f}"
        img_acc = f"{image_results['accuracy']:.4f}"
    else:
        img_prec = img_rec = img_f1 = img_acc = "N/A"
    
    if text_results:
        txt_prec = f"{text_results['precision']:.4f}"
        txt_rec = f"{text_results['recall']:.4f}"
        txt_f1 = f"{text_results['f1_score']:.4f}"
        txt_acc = f"{text_results['accuracy']:.4f}"
    else:
        txt_prec = txt_rec = txt_f1 = txt_acc = "N/A"
    
    if fusion_results:
        fus_prec = f"{fusion_results['precision']:.4f}"
        fus_rec = f"{fusion_results['recall']:.4f}"
        fus_f1 = f"{fusion_results['f1_score']:.4f}"
        fus_acc = f"{fusion_results['accuracy']:.4f}"
    else:
        fus_prec = fus_rec = fus_f1 = fus_acc = "N/A"
    
    print(f"{'Precision':<20} {img_prec:<20} {txt_prec:<20} {fus_prec:<20}")
    print(f"{'Recall':<20} {img_rec:<20} {txt_rec:<20} {fus_rec:<20}")
    print(f"{'F1-Score':<20} {img_f1:<20} {txt_f1:<20} {fus_f1:<20}")
    print(f"{'Accuracy':<20} {img_acc:<20} {txt_acc:<20} {fus_acc:<20}")
    
    print("\n" + "-"*70)
    print("CONFUSION MATRIX COMPARISON")
    print("-"*70)
    print(f"{'Metric':<20} {'Image Model':<20} {'Text Model':<20} {'Fusion Model':<20}")
    print("-"*70)
    
    if image_results:
        img_tp = str(image_results['tp'])
        img_fp = str(image_results['fp'])
        img_fn = str(image_results['fn'])
        img_tn = str(image_results['tn'])
    else:
        img_tp = img_fp = img_fn = img_tn = "N/A"
    
    if text_results:
        txt_tp = str(text_results['tp'])
        txt_fp = str(text_results['fp'])
        txt_fn = str(text_results['fn'])
        txt_tn = str(text_results['tn'])
    else:
        txt_tp = txt_fp = txt_fn = txt_tn = "N/A"
    
    if fusion_results:
        fus_tp = str(fusion_results['tp'])
        fus_fp = str(fusion_results['fp'])
        fus_fn = str(fusion_results['fn'])
        fus_tn = str(fusion_results['tn'])
    else:
        fus_tp = fus_fp = fus_fn = fus_tn = "N/A"
    
    print(f"{'True Positives (TP)':<20} {img_tp:<20} {txt_tp:<20} {fus_tp:<20}")
    print(f"{'False Positives (FP)':<20} {img_fp:<20} {txt_fp:<20} {fus_fp:<20}")
    print(f"{'False Negatives (FN)':<20} {img_fn:<20} {txt_fn:<20} {fus_fn:<20}")
    print(f"{'True Negatives (TN)':<20} {img_tn:<20} {txt_tn:<20} {fus_tn:<20}")
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY AND ANALYSIS")
    print("="*70)
    
    if fusion_results and image_results:
        improvement_prec = fusion_results['precision'] - image_results['precision']
        improvement_rec = fusion_results['recall'] - image_results['recall']
        improvement_f1 = fusion_results['f1_score'] - image_results['f1_score']
        
        print(f"\nFusion vs Image Model:")
        print(f"  Precision Improvement: {improvement_prec:+.4f} ({improvement_prec*100:+.2f}%)")
        print(f"  Recall Improvement: {improvement_rec:+.4f} ({improvement_rec*100:+.2f}%)")
        print(f"  F1-Score Improvement: {improvement_f1:+.4f} ({improvement_f1*100:+.2f}%)")
    
    if fusion_results and text_results:
        improvement_prec = fusion_results['precision'] - text_results['precision']
        improvement_rec = fusion_results['recall'] - text_results['recall']
        improvement_f1 = fusion_results['f1_score'] - text_results['f1_score']
        
        print(f"\nFusion vs Text Model:")
        print(f"  Precision Improvement: {improvement_prec:+.4f} ({improvement_prec*100:+.2f}%)")
        print(f"  Recall Improvement: {improvement_rec:+.4f} ({improvement_rec*100:+.2f}%)")
        print(f"  F1-Score Improvement: {improvement_f1:+.4f} ({improvement_f1*100:+.2f}%)")
    
    print("\n" + "="*70)
    
    return {
        'image': image_results,
        'text': text_results,
        'fusion': fusion_results
    }


def main():
    """Main evaluation function"""
    print("\n" + "="*70)
    print("VAPSI SYSTEM - COMPREHENSIVE MODEL EVALUATION")
    print("="*70)
    print("\nEvaluating models on test datasets...")
    
    # Evaluate each model
    image_results, image_scores, image_labels = evaluate_image_model()
    text_results, text_scores, text_labels = evaluate_text_model()
    
    # Evaluate fusion if we have both
    fusion_results = None
    if image_scores is not None and text_scores is not None:
        fusion_results = evaluate_combined_fusion(image_scores, image_labels, text_scores, text_labels)
    
    # Generate comparison report
    all_results = generate_comparison_report(image_results, text_results, fusion_results)
    
    # Save results to file
    import json
    with open('model_evaluation_results.json', 'w') as f:
        json.dump(all_results, f, indent=2, default=str)
    
    print("\nResults saved to: model_evaluation_results.json")
    print("\nEvaluation complete!")
    
    return all_results


if __name__ == '__main__':
    main()
