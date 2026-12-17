# Fine-Tuning and Quantization

Notebooks for running and fine-tuning [Llama 3.1 8B Instruct](https://huggingface.co/meta-llama/Meta-Llama-3.1-8B-Instruct) with less memory, using Hugging Face Transformers, PEFT, TRL and bitsandbytes.

| Notebook | What it does |
|---|---|
| `Quantization/Quantization.ipynb` | Loads the model unquantized and in 8-bit, and compares data types and memory use |
| `LoRA/fine_tuning_model_using_lora.ipynb` | Fine-tunes the model in 8-bit with LoRA |
| `QLoRA/fine_tuning_model_using_qlora.ipynb` | Fine-tunes the model in 4-bit (NF4, double quantization) with QLoRA |

- **Quantization** stores the model's weights with fewer bits, so it needs less memory.
- **LoRA** trains small added layers (an adapter) and leaves the original weights unchanged.
- **QLoRA** is LoRA on top of a 4-bit model.

## Training setup

Both fine-tuning notebooks use the first 400 training examples of [GSM8K](https://huggingface.co/datasets/openai/gsm8k), a set of grade-school math problems. They ask the same math question before and after fine-tuning so you can compare the answers.

| Setting | Value |
|---|---|
| LoRA rank (`r`) | 16 |
| LoRA alpha | 16 |
| Target modules | `q_proj`, `v_proj` |
| Dropout | 0.1 |
| Learning rate | 3e-4 |
| Epochs | 5 |

The saved LoRA adapter was trained with a dropout of 0.05.

### Training logs

| Run | Batch size | Steps | Logged training loss |
|---|---|---|---|
| LoRA | 2 | 1000 | 1.273 at step 500, 0.863 at step 1000 |
| QLoRA | 4 | 500 | 1.148 at step 500 |

The runs used different batch sizes, and no test-set accuracy was measured, so these numbers don't show which method is better.

## Requirements

- An NVIDIA GPU, for example in Google Colab
- A [Hugging Face](https://huggingface.co/) account and access token
- Approved access to Llama 3.1, requested on its model page

## Run a notebook

1. Open the notebook in Colab or Jupyter with a GPU.
2. In the install cell, add `!` before each `pip3 install` line.
3. Run the cells in order and enter your Hugging Face token when asked.

**To use the adapters in this repo:** skip the cell that saves the model, and set `model_path` to the folder in your copy of the repo:

| Notebook | Change `model_path` to |
|---|---|
| LoRA | `./trained_models/lora/lora_model` |
| QLoRA | `./trained_models/qlora/qlora_model` |

**To train it yourself:** uncomment `trainer.train()` before running the save cell. Otherwise, the notebook saves an untrained adapter. Then set `model_path` to the folder it saved to: `./lora/lora_model` or `./qlora/qlora_model`.

## Saved files

Each `trained_models` folder contains the final adapter (`lora_model` or `qlora_model`), training checkpoints and TensorBoard logs. The adapters don't include Llama itself, which is downloaded from Hugging Face.
