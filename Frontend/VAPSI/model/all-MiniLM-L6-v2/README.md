---
tags:
- sentence-transformers
- sentence-similarity
- feature-extraction
- generated_from_trainer
- dataset_size:5749
- loss:CosineSimilarityLoss
base_model: sentence-transformers/all-MiniLM-L6-v2
widget:
- source_sentence: Sequent representatives could not immediately be reached for comment
    on the SCO announcement.
  sentences:
  - A spokesman for SCO could not be reached for comment this afternoon.
  - Sandy strengthens as nears coast; Wall Street shut
  - A young boy jumping from one chair to another in his house
- source_sentence: Hawaii preps for first hurricane in 22 years
  sentences:
  - Hawaii bracing as first hurricane in 22 years approaches
  - A person is standing underneath an overpass near a highway.
  - His position is the way it is currently.
- source_sentence: The commission estimates California lost $1.34 billion -- the most
    of any state -- to tax shelters in 2001.
  sentences:
  - Voters in Myanmar hopeful as Suu Kyi's party claims win
  - Death toll from Egypt violence rises to 638
  - The commission estimated California lost $937 million to corporate tax shelters
    in 2001.
- source_sentence: A man is eating.
  sentences:
  - They underwent more tests over the weekend, and are now warded at Raffles Hospital.
  - a man wearing a black and white shirt jumping on a dogs back
  - A woman is rock climbing.
- source_sentence: 3 Chinese tourists killed in Pakistan
  sentences:
  - Seven kidnappers killed in southern Nigeria
  - 'Glasgow Helicopter Crash: Woman PC Is Victim'
  - A woman is ridint a horse.
pipeline_tag: sentence-similarity
library_name: sentence-transformers
metrics:
- pearson_cosine
- spearman_cosine
model-index:
- name: SentenceTransformer based on sentence-transformers/all-MiniLM-L6-v2
  results:
  - task:
      type: semantic-similarity
      name: Semantic Similarity
    dataset:
      name: sts dev
      type: sts-dev
    metrics:
    - type: pearson_cosine
      value: 0.7418173403172724
      name: Pearson Cosine
    - type: spearman_cosine
      value: 0.745488341550169
      name: Spearman Cosine
---

# SentenceTransformer based on sentence-transformers/all-MiniLM-L6-v2

This is a [sentence-transformers](https://www.SBERT.net) model finetuned from [sentence-transformers/all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2). It maps sentences & paragraphs to a 384-dimensional dense vector space and can be used for semantic textual similarity, semantic search, paraphrase mining, text classification, clustering, and more.

## Model Details

### Model Description
- **Model Type:** Sentence Transformer
- **Base model:** [sentence-transformers/all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) <!-- at revision c9745ed1d9f207416be6d2e6f8de32d1f16199bf -->
- **Maximum Sequence Length:** 256 tokens
- **Output Dimensionality:** 384 dimensions
- **Similarity Function:** Cosine Similarity
<!-- - **Training Dataset:** Unknown -->
<!-- - **Language:** Unknown -->
<!-- - **License:** Unknown -->

### Model Sources

- **Documentation:** [Sentence Transformers Documentation](https://sbert.net)
- **Repository:** [Sentence Transformers on GitHub](https://github.com/UKPLab/sentence-transformers)
- **Hugging Face:** [Sentence Transformers on Hugging Face](https://huggingface.co/models?library=sentence-transformers)

### Full Model Architecture

```
SentenceTransformer(
  (0): Transformer({'max_seq_length': 256, 'do_lower_case': False}) with Transformer model: BertModel 
  (1): Pooling({'word_embedding_dimension': 384, 'pooling_mode_cls_token': False, 'pooling_mode_mean_tokens': True, 'pooling_mode_max_tokens': False, 'pooling_mode_mean_sqrt_len_tokens': False, 'pooling_mode_weightedmean_tokens': False, 'pooling_mode_lasttoken': False, 'include_prompt': True})
  (2): Normalize()
)
```

## Usage

### Direct Usage (Sentence Transformers)

First install the Sentence Transformers library:

```bash
pip install -U sentence-transformers
```

Then you can load this model and run inference.
```python
from sentence_transformers import SentenceTransformer

# Download from the 🤗 Hub
model = SentenceTransformer("sentence_transformers_model_id")
# Run inference
sentences = [
    '3 Chinese tourists killed in Pakistan',
    'Seven kidnappers killed in southern Nigeria',
    'Glasgow Helicopter Crash: Woman PC Is Victim',
]
embeddings = model.encode(sentences)
print(embeddings.shape)
# [3, 384]

# Get the similarity scores for the embeddings
similarities = model.similarity(embeddings, embeddings)
print(similarities.shape)
# [3, 3]
```

<!--
### Direct Usage (Transformers)

<details><summary>Click to see the direct usage in Transformers</summary>

</details>
-->

<!--
### Downstream Usage (Sentence Transformers)

You can finetune this model on your own dataset.

<details><summary>Click to expand</summary>

</details>
-->

<!--
### Out-of-Scope Use

*List how the model may foreseeably be misused and address what users ought not to do with the model.*
-->

## Evaluation

### Metrics

#### Semantic Similarity

* Dataset: `sts-dev`
* Evaluated with [<code>EmbeddingSimilarityEvaluator</code>](https://sbert.net/docs/package_reference/sentence_transformer/evaluation.html#sentence_transformers.evaluation.EmbeddingSimilarityEvaluator)

| Metric              | Value      |
|:--------------------|:-----------|
| pearson_cosine      | 0.7418     |
| **spearman_cosine** | **0.7455** |

<!--
## Bias, Risks and Limitations

*What are the known or foreseeable issues stemming from this model? You could also flag here known failure cases or weaknesses of the model.*
-->

<!--
### Recommendations

*What are recommendations with respect to the foreseeable issues? For example, filtering explicit content.*
-->

## Training Details

### Training Dataset

#### Unnamed Dataset

* Size: 5,749 training samples
* Columns: <code>sentence_0</code>, <code>sentence_1</code>, and <code>label</code>
* Approximate statistics based on the first 1000 samples:
  |         | sentence_0                                                                        | sentence_1                                                                        | label                                                          |
  |:--------|:----------------------------------------------------------------------------------|:----------------------------------------------------------------------------------|:---------------------------------------------------------------|
  | type    | string                                                                            | string                                                                            | float                                                          |
  | details | <ul><li>min: 6 tokens</li><li>mean: 14.46 tokens</li><li>max: 47 tokens</li></ul> | <ul><li>min: 6 tokens</li><li>mean: 14.49 tokens</li><li>max: 51 tokens</li></ul> | <ul><li>min: 0.0</li><li>mean: 0.11</li><li>max: 0.2</li></ul> |
* Samples:
  | sentence_0                                                                                                                                                                   | sentence_1                                                                                                                                            | label              |
  |:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------|:-------------------|
  | <code>If convicted of the spying charges, he could face the death penalty.</code>                                                                                            | <code>The charges of espionage and aiding the enemy can carry the death penalty.</code>                                                               | <code>0.144</code> |
  | <code>A man is frying a tortilla.</code>                                                                                                                                     | <code>A person is performing a card trick.</code>                                                                                                     | <code>0.0</code>   |
  | <code>Bush plans to meet with Israeli Prime Minister Ariel Sharon and the new Palestinian prime minister, Mahmoud Abbas, in the Jordanian port of Aqaba on Wednesday.</code> | <code>On Wednesday next week, Mr Bush will meet Israeli Prime Minister Ariel Sharon and new Palestinian leader Mahmoud Abbas in Aqaba, Jordan.</code> | <code>0.2</code>   |
* Loss: [<code>CosineSimilarityLoss</code>](https://sbert.net/docs/package_reference/sentence_transformer/losses.html#cosinesimilarityloss) with these parameters:
  ```json
  {
      "loss_fct": "torch.nn.modules.loss.MSELoss"
  }
  ```

### Training Hyperparameters
#### Non-Default Hyperparameters

- `eval_strategy`: steps
- `per_device_train_batch_size`: 16
- `per_device_eval_batch_size`: 16
- `num_train_epochs`: 8
- `multi_dataset_batch_sampler`: round_robin

#### All Hyperparameters
<details><summary>Click to expand</summary>

- `overwrite_output_dir`: False
- `do_predict`: False
- `eval_strategy`: steps
- `prediction_loss_only`: True
- `per_device_train_batch_size`: 16
- `per_device_eval_batch_size`: 16
- `per_gpu_train_batch_size`: None
- `per_gpu_eval_batch_size`: None
- `gradient_accumulation_steps`: 1
- `eval_accumulation_steps`: None
- `torch_empty_cache_steps`: None
- `learning_rate`: 5e-05
- `weight_decay`: 0.0
- `adam_beta1`: 0.9
- `adam_beta2`: 0.999
- `adam_epsilon`: 1e-08
- `max_grad_norm`: 1
- `num_train_epochs`: 8
- `max_steps`: -1
- `lr_scheduler_type`: linear
- `lr_scheduler_kwargs`: {}
- `warmup_ratio`: 0.0
- `warmup_steps`: 0
- `log_level`: passive
- `log_level_replica`: warning
- `log_on_each_node`: True
- `logging_nan_inf_filter`: True
- `save_safetensors`: True
- `save_on_each_node`: False
- `save_only_model`: False
- `restore_callback_states_from_checkpoint`: False
- `no_cuda`: False
- `use_cpu`: False
- `use_mps_device`: False
- `seed`: 42
- `data_seed`: None
- `jit_mode_eval`: False
- `use_ipex`: False
- `bf16`: False
- `fp16`: False
- `fp16_opt_level`: O1
- `half_precision_backend`: auto
- `bf16_full_eval`: False
- `fp16_full_eval`: False
- `tf32`: None
- `local_rank`: 0
- `ddp_backend`: None
- `tpu_num_cores`: None
- `tpu_metrics_debug`: False
- `debug`: []
- `dataloader_drop_last`: False
- `dataloader_num_workers`: 0
- `dataloader_prefetch_factor`: None
- `past_index`: -1
- `disable_tqdm`: False
- `remove_unused_columns`: True
- `label_names`: None
- `load_best_model_at_end`: False
- `ignore_data_skip`: False
- `fsdp`: []
- `fsdp_min_num_params`: 0
- `fsdp_config`: {'min_num_params': 0, 'xla': False, 'xla_fsdp_v2': False, 'xla_fsdp_grad_ckpt': False}
- `tp_size`: 0
- `fsdp_transformer_layer_cls_to_wrap`: None
- `accelerator_config`: {'split_batches': False, 'dispatch_batches': None, 'even_batches': True, 'use_seedable_sampler': True, 'non_blocking': False, 'gradient_accumulation_kwargs': None}
- `deepspeed`: None
- `label_smoothing_factor`: 0.0
- `optim`: adamw_torch
- `optim_args`: None
- `adafactor`: False
- `group_by_length`: False
- `length_column_name`: length
- `ddp_find_unused_parameters`: None
- `ddp_bucket_cap_mb`: None
- `ddp_broadcast_buffers`: False
- `dataloader_pin_memory`: True
- `dataloader_persistent_workers`: False
- `skip_memory_metrics`: True
- `use_legacy_prediction_loop`: False
- `push_to_hub`: False
- `resume_from_checkpoint`: None
- `hub_model_id`: None
- `hub_strategy`: every_save
- `hub_private_repo`: None
- `hub_always_push`: False
- `gradient_checkpointing`: False
- `gradient_checkpointing_kwargs`: None
- `include_inputs_for_metrics`: False
- `include_for_metrics`: []
- `eval_do_concat_batches`: True
- `fp16_backend`: auto
- `push_to_hub_model_id`: None
- `push_to_hub_organization`: None
- `mp_parameters`: 
- `auto_find_batch_size`: False
- `full_determinism`: False
- `torchdynamo`: None
- `ray_scope`: last
- `ddp_timeout`: 1800
- `torch_compile`: False
- `torch_compile_backend`: None
- `torch_compile_mode`: None
- `include_tokens_per_second`: False
- `include_num_input_tokens_seen`: False
- `neftune_noise_alpha`: None
- `optim_target_modules`: None
- `batch_eval_metrics`: False
- `eval_on_start`: False
- `use_liger_kernel`: False
- `eval_use_gather_object`: False
- `average_tokens_across_devices`: False
- `prompts`: None
- `batch_sampler`: batch_sampler
- `multi_dataset_batch_sampler`: round_robin

</details>

### Training Logs
<details><summary>Click to expand</summary>

| Epoch  | Step | Training Loss | sts-dev_spearman_cosine |
|:------:|:----:|:-------------:|:-----------------------:|
| 0.2778 | 100  | -             | 0.7362                  |
| 0.5556 | 200  | -             | 0.5085                  |
| 0.8333 | 300  | -             | 0.4799                  |
| 1.0    | 360  | -             | 0.5027                  |
| 1.1111 | 400  | -             | 0.5125                  |
| 1.3889 | 500  | 0.0577        | 0.4997                  |
| 1.6667 | 600  | -             | 0.5118                  |
| 1.9444 | 700  | -             | 0.5475                  |
| 2.0    | 720  | -             | 0.5540                  |
| 2.2222 | 800  | -             | 0.5500                  |
| 2.5    | 900  | -             | 0.5534                  |
| 2.7778 | 1000 | 0.0086        | 0.5558                  |
| 3.0    | 1080 | -             | 0.5533                  |
| 0.2778 | 100  | -             | 0.5541                  |
| 0.5556 | 200  | -             | 0.5416                  |
| 0.8333 | 300  | -             | 0.5847                  |
| 1.0    | 360  | -             | 0.5827                  |
| 1.1111 | 400  | -             | 0.5780                  |
| 1.3889 | 500  | 0.0086        | 0.5523                  |
| 1.6667 | 600  | -             | 0.5936                  |
| 1.9444 | 700  | -             | 0.5929                  |
| 2.0    | 720  | -             | 0.5924                  |
| 2.2222 | 800  | -             | 0.6184                  |
| 2.5    | 900  | -             | 0.6292                  |
| 2.7778 | 1000 | 0.008         | 0.6362                  |
| 3.0    | 1080 | -             | 0.6390                  |
| 3.0556 | 1100 | -             | 0.6295                  |
| 3.3333 | 1200 | -             | 0.6236                  |
| 3.6111 | 1300 | -             | 0.6400                  |
| 3.8889 | 1400 | -             | 0.6563                  |
| 4.0    | 1440 | -             | 0.6431                  |
| 4.1667 | 1500 | 0.0072        | 0.6427                  |
| 4.4444 | 1600 | -             | 0.6609                  |
| 4.7222 | 1700 | -             | 0.6619                  |
| 5.0    | 1800 | -             | 0.6670                  |
| 5.2778 | 1900 | -             | 0.6728                  |
| 5.5556 | 2000 | 0.0066        | 0.7015                  |
| 5.8333 | 2100 | -             | 0.6832                  |
| 6.0    | 2160 | -             | 0.6920                  |
| 6.1111 | 2200 | -             | 0.6908                  |
| 6.3889 | 2300 | -             | 0.7098                  |
| 6.6667 | 2400 | -             | 0.7139                  |
| 6.9444 | 2500 | 0.0063        | 0.7171                  |
| 7.0    | 2520 | -             | 0.7144                  |
| 7.2222 | 2600 | -             | 0.7182                  |
| 7.5    | 2700 | -             | 0.7206                  |
| 7.7778 | 2800 | -             | 0.7195                  |
| 8.0    | 2880 | -             | 0.7196                  |
| 0.2778 | 100  | -             | 0.7250                  |
| 0.5556 | 200  | -             | 0.7048                  |
| 0.8333 | 300  | -             | 0.6954                  |
| 1.0    | 360  | -             | 0.7045                  |
| 1.1111 | 400  | -             | 0.7195                  |
| 1.3889 | 500  | 0.0061        | 0.7065                  |
| 1.6667 | 600  | -             | 0.7274                  |
| 1.9444 | 700  | -             | 0.7297                  |
| 2.0    | 720  | -             | 0.7384                  |
| 2.2222 | 800  | -             | 0.7438                  |
| 2.5    | 900  | -             | 0.7316                  |
| 2.7778 | 1000 | 0.0058        | 0.7379                  |
| 3.0    | 1080 | -             | 0.7509                  |
| 3.0556 | 1100 | -             | 0.7452                  |
| 3.3333 | 1200 | -             | 0.7176                  |
| 3.6111 | 1300 | -             | 0.7405                  |
| 3.8889 | 1400 | -             | 0.7318                  |
| 4.0    | 1440 | -             | 0.7194                  |
| 4.1667 | 1500 | 0.0056        | 0.7313                  |
| 4.4444 | 1600 | -             | 0.7428                  |
| 4.7222 | 1700 | -             | 0.7362                  |
| 5.0    | 1800 | -             | 0.7490                  |
| 5.2778 | 1900 | -             | 0.7350                  |
| 5.5556 | 2000 | 0.0051        | 0.7434                  |
| 5.8333 | 2100 | -             | 0.7437                  |
| 6.0    | 2160 | -             | 0.7462                  |
| 6.1111 | 2200 | -             | 0.7457                  |
| 6.3889 | 2300 | -             | 0.7487                  |
| 6.6667 | 2400 | -             | 0.7570                  |
| 6.9444 | 2500 | 0.0049        | 0.7542                  |
| 7.0    | 2520 | -             | 0.7540                  |
| 7.2222 | 2600 | -             | 0.7555                  |
| 7.5    | 2700 | -             | 0.7576                  |
| 7.7778 | 2800 | -             | 0.7565                  |
| 8.0    | 2880 | -             | 0.7561                  |
| 0.2778 | 100  | -             | 0.7404                  |
| 0.5556 | 200  | -             | 0.7054                  |
| 0.8333 | 300  | -             | 0.7129                  |
| 1.0    | 360  | -             | 0.7195                  |
| 1.1111 | 400  | -             | 0.7098                  |
| 1.3889 | 500  | 0.0024        | 0.7014                  |
| 1.6667 | 600  | -             | 0.7229                  |
| 1.9444 | 700  | -             | 0.7267                  |
| 2.0    | 720  | -             | 0.7360                  |
| 2.2222 | 800  | -             | 0.7282                  |
| 2.5    | 900  | -             | 0.7178                  |
| 2.7778 | 1000 | 0.0022        | 0.7309                  |
| 3.0    | 1080 | -             | 0.7322                  |
| 3.0556 | 1100 | -             | 0.7325                  |
| 3.3333 | 1200 | -             | 0.7148                  |
| 3.6111 | 1300 | -             | 0.7266                  |
| 3.8889 | 1400 | -             | 0.7257                  |
| 4.0    | 1440 | -             | 0.7064                  |
| 4.1667 | 1500 | 0.0025        | 0.7305                  |
| 4.4444 | 1600 | -             | 0.7310                  |
| 4.7222 | 1700 | -             | 0.7213                  |
| 5.0    | 1800 | -             | 0.7332                  |
| 5.2778 | 1900 | -             | 0.7165                  |
| 5.5556 | 2000 | 0.003         | 0.7255                  |
| 5.8333 | 2100 | -             | 0.7362                  |
| 6.0    | 2160 | -             | 0.7327                  |
| 6.1111 | 2200 | -             | 0.7317                  |
| 6.3889 | 2300 | -             | 0.7374                  |
| 6.6667 | 2400 | -             | 0.7455                  |

</details>

### Framework Versions
- Python: 3.11.12
- Sentence Transformers: 4.1.0
- Transformers: 4.51.3
- PyTorch: 2.6.0+cu124
- Accelerate: 1.6.0
- Datasets: 3.5.1
- Tokenizers: 0.21.1

## Citation

### BibTeX

#### Sentence Transformers
```bibtex
@inproceedings{reimers-2019-sentence-bert,
    title = "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks",
    author = "Reimers, Nils and Gurevych, Iryna",
    booktitle = "Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing",
    month = "11",
    year = "2019",
    publisher = "Association for Computational Linguistics",
    url = "https://arxiv.org/abs/1908.10084",
}
```

<!--
## Glossary

*Clearly define terms in order to be accessible across audiences.*
-->

<!--
## Model Card Authors

*Lists the people who create the model card, providing recognition and accountability for the detailed work that goes into its construction.*
-->

<!--
## Model Card Contact

*Provides a way for people who have updates to the Model Card, suggestions, or questions, to contact the Model Card authors.*
-->