"""
Threshold and Fusion Weight Optimization Script
Finds optimal thresholds and fusion weights to maximize F1-Score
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
import json
from itertools import product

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

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Image preprocessing for inference
inference_transform = transforms.Compose([
    transforms.Resize((112, 112)),
    transforms.ToTensor(),
    transforms.Normalize([0.5, 0.5, 0.5], [0.5, 0.5, 0.5])
])


def load_image_scores_and_labels():
    """Load and compute image similarity scores"""
    print("Loading image model and computing scores...")
    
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
    
    all_scores = []
    all_labels = []
    
    with torch.no_grad():
        for img1, img2, labels in tqdm(test_loader, desc="Image pairs"):
            img1 = img1.to(device)
            img2 = img2.to(device)
            
            # Test-Time Augmentation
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
    
    return np.array(all_scores), np.array(all_labels)


def load_text_scores_and_labels():
    """Load and compute text similarity scores"""
    print("\nLoading text model and computing scores...")
    
    df = pd.read_csv(TEXT_DESCRIPTIONS)
    
    # Load Sentence-BERT model
    text_model = SentenceTransformer('all-MiniLM-L6-v2')
    
    all_scores = []
    all_labels = []
    
    for idx, row in tqdm(df.iterrows(), total=len(df), desc="Text pairs"):
        desc1 = str(row['description1'])
        desc2 = str(row['description2'])
        similarity_ground_truth = float(row['similarity_score'])
        
        emb1 = text_model.encode(desc1, convert_to_tensor=True, normalize_embeddings=True)
        emb2 = text_model.encode(desc2, convert_to_tensor=True, normalize_embeddings=True)
        score = float(util.cos_sim(emb1, emb2).item())
        
        label = 1 if similarity_ground_truth >= 0.5 else 0
        all_scores.append(score)
        all_labels.append(label)
    
    return np.array(all_scores), np.array(all_labels)


def evaluate_image_model(image_scores, image_labels, threshold):
    """Evaluate image model with given threshold"""
    preds = (image_scores >= threshold).astype(int)
    precision, recall, f1, _ = precision_recall_fscore_support(image_labels, preds, average='binary', zero_division=0)
    accuracy = accuracy_score(image_labels, preds)
    tn, fp, fn, tp = confusion_matrix(image_labels, preds).ravel()
    
    return {
        'precision': float(precision),
        'recall': float(recall),
        'f1_score': float(f1),
        'accuracy': float(accuracy),
        'tp': int(tp),
        'fp': int(fp),
        'fn': int(fn),
        'tn': int(tn)
    }


def evaluate_text_model(text_scores, text_labels, threshold):
    """Evaluate text model with given threshold"""
    preds = (text_scores >= threshold).astype(int)
    
    if len(np.unique(text_labels)) > 1:
        precision, recall, f1, _ = precision_recall_fscore_support(text_labels, preds, average='binary', zero_division=0)
        accuracy = accuracy_score(text_labels, preds)
        tn, fp, fn, tp = confusion_matrix(text_labels, preds).ravel()
    else:
        if text_labels[0] == 1:
            tp, fp, fn, tn = len(text_labels), 0, 0, 0
        else:
            tp, fp, fn, tn = 0, 0, 0, len(text_labels)
        precision = recall = f1 = accuracy = 0.0
    
    return {
        'precision': float(precision),
        'recall': float(recall),
        'f1_score': float(f1),
        'accuracy': float(accuracy),
        'tp': int(tp),
        'fp': int(fp),
        'fn': int(fn),
        'tn': int(tn)
    }


def evaluate_fusion_model(image_scores, image_labels, text_scores, text_labels,
                         image_threshold, text_threshold, fusion_threshold,
                         weights_both_high, weights_img_high, weights_txt_high, weights_both_low):
    """Evaluate fusion model with given thresholds and weights"""
    min_len = min(len(image_scores), len(text_scores))
    
    img_scores = image_scores[:min_len]
    txt_scores = text_scores[:min_len]
    labels = image_labels[:min_len]
    
    all_combined_scores = []
    
    for i in range(min_len):
        img_s = img_scores[i]
        txt_s = txt_scores[i]
        
        img_high = img_s >= image_threshold
        txt_high = txt_s >= text_threshold
        
        if img_high and txt_high:
            weights = weights_both_high
        elif img_high and not txt_high:
            weights = weights_img_high
        elif not img_high and txt_high:
            weights = weights_txt_high
        else:
            weights = weights_both_low
        
        combined = weights[0] * img_s + weights[1] * txt_s
        all_combined_scores.append(combined)
    
    all_combined_scores = np.array(all_combined_scores)
    preds = (all_combined_scores >= fusion_threshold).astype(int)
    
    precision, recall, f1, _ = precision_recall_fscore_support(labels, preds, average='binary', zero_division=0)
    accuracy = accuracy_score(labels, preds)
    tn, fp, fn, tp = confusion_matrix(labels, preds).ravel()
    
    return {
        'precision': float(precision),
        'recall': float(recall),
        'f1_score': float(f1),
        'accuracy': float(accuracy),
        'tp': int(tp),
        'fp': int(fp),
        'fn': int(fn),
        'tn': int(tn)
    }


def optimize_thresholds():
    """Grid search for optimal thresholds and weights"""
    print("\n" + "="*70)
    print("OPTIMIZING THRESHOLDS AND FUSION WEIGHTS")
    print("="*70)
    
    # Load scores and labels once
    image_scores, image_labels = load_image_scores_and_labels()
    text_scores, text_labels = load_text_scores_and_labels()
    
    print("\n" + "="*70)
    print("OPTIMIZING IMAGE MODEL THRESHOLD")
    print("="*70)
    
    # Optimize image threshold
    image_thresholds = np.arange(0.55, 0.85, 0.05)
    best_image_threshold = 0.70
    best_image_f1 = 0.0
    best_image_results = None
    
    print("\nTesting image thresholds...")
    for img_thresh in tqdm(image_thresholds):
        results = evaluate_image_model(image_scores, image_labels, img_thresh)
        if results['f1_score'] > best_image_f1:
            best_image_f1 = results['f1_score']
            best_image_threshold = img_thresh
            best_image_results = results.copy()
            best_image_results['threshold'] = img_thresh
    
    print(f"\n[OPTIMAL IMAGE THRESHOLD]")
    print(f"  Threshold: {best_image_threshold:.2f}")
    print(f"  Precision: {best_image_results['precision']:.4f} ({best_image_results['precision']*100:.2f}%)")
    print(f"  Recall: {best_image_results['recall']:.4f} ({best_image_results['recall']*100:.2f}%)")
    print(f"  F1-Score: {best_image_results['f1_score']:.4f} ({best_image_results['f1_score']*100:.2f}%)")
    print(f"  Accuracy: {best_image_results['accuracy']:.4f} ({best_image_results['accuracy']*100:.2f}%)")
    
    print("\n" + "="*70)
    print("OPTIMIZING TEXT MODEL THRESHOLD")
    print("="*70)
    
    # Optimize text threshold
    text_thresholds = np.arange(0.50, 0.80, 0.05)
    best_text_threshold = 0.60
    best_text_f1 = 0.0
    best_text_results = None
    
    print("\nTesting text thresholds...")
    for txt_thresh in tqdm(text_thresholds):
        results = evaluate_text_model(text_scores, text_labels, txt_thresh)
        if results['f1_score'] > best_text_f1:
            best_text_f1 = results['f1_score']
            best_text_threshold = txt_thresh
            best_text_results = results.copy()
            best_text_results['threshold'] = txt_thresh
    
    print(f"\n[OPTIMAL TEXT THRESHOLD]")
    print(f"  Threshold: {best_text_threshold:.2f}")
    print(f"  Precision: {best_text_results['precision']:.4f} ({best_text_results['precision']*100:.2f}%)")
    print(f"  Recall: {best_text_results['recall']:.4f} ({best_text_results['recall']*100:.2f}%)")
    print(f"  F1-Score: {best_text_results['f1_score']:.4f} ({best_text_results['f1_score']*100:.2f}%)")
    print(f"  Accuracy: {best_text_results['accuracy']:.4f} ({best_text_results['accuracy']*100:.2f}%)")
    
    print("\n" + "="*70)
    print("OPTIMIZING FUSION MODEL (Thresholds + Weights)")
    print("="*70)
    
    # Optimize fusion - grid search over thresholds and weights
    fusion_thresholds = np.arange(0.55, 0.80, 0.05)
    
    # Weight combinations to try
    weight_options = [
        # Both high: equal weight vs image bias vs text bias
        [(0.5, 0.5), (0.6, 0.4), (0.4, 0.6), (0.55, 0.45), (0.45, 0.55)],
        # Image high text low: various image weights
        [(0.7, 0.3), (0.75, 0.25), (0.8, 0.2), (0.65, 0.35), (0.85, 0.15)],
        # Text high image low: various text weights
        [(0.3, 0.7), (0.25, 0.75), (0.2, 0.8), (0.35, 0.65), (0.15, 0.85)],
        # Both low: equal weight
        [(0.5, 0.5), (0.4, 0.6), (0.6, 0.4)]
    ]
    
    best_fusion_f1 = 0.0
    best_fusion_config = None
    best_fusion_results = None
    
    print("\nTesting fusion configurations...")
    total_configs = len(fusion_thresholds) * len(weight_options[0]) * len(weight_options[1]) * len(weight_options[2]) * len(weight_options[3])
    
    with tqdm(total=total_configs, desc="Fusion configs") as pbar:
        for fus_thresh in fusion_thresholds:
            for w_both_high in weight_options[0]:
                for w_img_high in weight_options[1]:
                    for w_txt_high in weight_options[2]:
                        for w_both_low in weight_options[3]:
                            results = evaluate_fusion_model(
                                image_scores, image_labels, text_scores, text_labels,
                                best_image_threshold, best_text_threshold, fus_thresh,
                                w_both_high, w_img_high, w_txt_high, w_both_low
                            )
                            
                            if results['f1_score'] > best_fusion_f1:
                                best_fusion_f1 = results['f1_score']
                                best_fusion_config = {
                                    'image_threshold': best_image_threshold,
                                    'text_threshold': best_text_threshold,
                                    'fusion_threshold': fus_thresh,
                                    'weights_both_high': w_both_high,
                                    'weights_img_high': w_img_high,
                                    'weights_txt_high': w_txt_high,
                                    'weights_both_low': w_both_low
                                }
                                best_fusion_results = results.copy()
                                best_fusion_results.update(best_fusion_config)
                            
                            pbar.update(1)
    
    print(f"\n[OPTIMAL FUSION CONFIGURATION]")
    print(f"  Image Threshold: {best_fusion_config['image_threshold']:.2f}")
    print(f"  Text Threshold: {best_fusion_config['text_threshold']:.2f}")
    print(f"  Fusion Threshold: {best_fusion_config['fusion_threshold']:.2f}")
    print(f"  Weights - Both High: {best_fusion_config['weights_both_high']}")
    print(f"  Weights - Image High/Text Low: {best_fusion_config['weights_img_high']}")
    print(f"  Weights - Text High/Image Low: {best_fusion_config['weights_txt_high']}")
    print(f"  Weights - Both Low: {best_fusion_config['weights_both_low']}")
    print(f"  Precision: {best_fusion_results['precision']:.4f} ({best_fusion_results['precision']*100:.2f}%)")
    print(f"  Recall: {best_fusion_results['recall']:.4f} ({best_fusion_results['recall']*100:.2f}%)")
    print(f"  F1-Score: {best_fusion_results['f1_score']:.4f} ({best_fusion_results['f1_score']*100:.2f}%)")
    print(f"  Accuracy: {best_fusion_results['accuracy']:.4f} ({best_fusion_results['accuracy']*100:.2f}%)")
    
    # Save results
    results_summary = {
        'image_model': best_image_results,
        'text_model': best_text_results,
        'fusion_model': best_fusion_results,
        'improvements': {
            'image_original_f1': 0.6625,
            'image_optimized_f1': best_image_results['f1_score'],
            'image_improvement': best_image_results['f1_score'] - 0.6625,
            'text_original_f1': 0.6535,
            'text_optimized_f1': best_text_results['f1_score'],
            'text_improvement': best_text_results['f1_score'] - 0.6535,
            'fusion_original_f1': 0.6651,
            'fusion_optimized_f1': best_fusion_results['f1_score'],
            'fusion_improvement': best_fusion_results['f1_score'] - 0.6651
        }
    }
    
    with open('optimized_thresholds_results.json', 'w') as f:
        json.dump(results_summary, f, indent=2, default=str)
    
    print("\n" + "="*70)
    print("IMPROVEMENT SUMMARY")
    print("="*70)
    print(f"Image Model F1: {0.6625:.4f} -> {best_image_results['f1_score']:.4f} ({best_image_results['f1_score'] - 0.6625:+.4f})")
    print(f"Text Model F1: {0.6535:.4f} -> {best_text_results['f1_score']:.4f} ({best_text_results['f1_score'] - 0.6535:+.4f})")
    print(f"Fusion Model F1: {0.6651:.4f} -> {best_fusion_results['f1_score']:.4f} ({best_fusion_results['f1_score'] - 0.6651:+.4f})")
    print("\nResults saved to: optimized_thresholds_results.json")
    
    return results_summary


if __name__ == '__main__':
    optimize_thresholds()

