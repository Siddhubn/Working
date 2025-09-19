import os
import torch
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TrainingArguments,
    pipeline,
)
from peft import LoraConfig, PeftModel, get_peft_model
from huggingface_hub import notebook_login
import json

# --- 1. LOGIN TO HUGGING FACE ---
# This allows you to download the model and save your trained adapter later.
# You'll need a free Hugging Face account and an access token.
print("Logging into Hugging Face...")
notebook_login()

# --- 2. CONFIGURATION ---
# The base model we are going to fine-tune. Mistral-7B is a powerful choice.
base_model_name = "mistralai/Mistral-7B-Instruct-v0.2"

# The name for our fine-tuned model adapter
adapter_model_name = "LegalCaseCompass-v1" 

# The name of your dataset file you uploaded to Colab
dataset_file = "/content/annotations.jsonl" 

# --- 3. DATASET PREPARATION ---
# Load your perfected dataset
print(f"Loading dataset from {dataset_file}...")
dataset = load_dataset('json', data_files=dataset_file, split='train')

# This function formats your data into the prompt structure the model expects
def format_prompt(example):
    # Randomly choose between the simple and legal prompts to make the model versatile
    if torch.rand(1).item() > 0.5:
        # Format for the simple story-like summary
        return f"""<s>[INST] Your task is to summarize the following court judgment as a simple story that anyone can understand. First, identify the main groups of people involved and give them simple names like 'the Buyer', 'the Seller', or 'the Family'. Then, use these names to explain the real-life situation: what was the conflict, what did each side argue, and how did the court finally resolve the problem? Tell it like you're explaining an actual incident, avoiding all complex legal jargon.

### Judgment Text:
{example['full_text']} [/INST]
{example['summary_simple']}</s>"""
    else:
        # Format for the expert legal summary
        return f"""<s>[INST] Summarize the following court judgment using precise legal terminology. Identify the key legal issues, the procedural history, the court's holding, and the ratio decidendi.

### Judgment Text:
{example['full_text']} [/INST]
{example['summary_legal']}</s>"""

print("Dataset loaded and formatting function is ready.")

# --- 4. MODEL LOADING (with QLoRA) ---
# Configure the model to load in 4-bit (QLoRA) to save memory
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_use_double_quant=False,
)

print(f"Loading base model: {base_model_name}...")
model = AutoModelForCausalLM.from_pretrained(
    base_model_name,
    quantization_config=bnb_config,
    device_map="auto", # Automatically use the GPU
)
model.config.use_cache = False
model.config.pretraining_tp = 1

# Load the tokenizer
tokenizer = AutoTokenizer.from_pretrained(base_model_name, trust_remote_code=True)
tokenizer.pad_token = tokenizer.eos_token
tokenizer.padding_side = "right"

print("Base model and tokenizer loaded.")

# --- 5. PEFT (LORA) CONFIGURATION ---
# Configure the LoRA adapter
lora_config = LoraConfig(
    lora_alpha=16,
    lora_dropout=0.1,
    r=64,
    bias="none",
    task_type="CAUSAL_LM",
)

# Apply the LoRA config to the model
model = get_peft_model(model, lora_config)
print("PEFT model configured.")

# --- 6. TRAINING ---
# Set the training arguments
training_args = TrainingArguments(
    output_dir="./results",
    num_train_epochs=1, # Start with 1 epoch. You can increase to 2 or 3 for better results.
    per_device_train_batch_size=2, # A small batch size to fit in memory
    gradient_accumulation_steps=1,
    optim="paged_adamw_32bit",
    learning_rate=2e-4,
    weight_decay=0.001,
    fp16=False,
    bf16=True, # Use bfloat16 for T4 GPUs
    max_grad_norm=0.3,
    max_steps=-1,
    warmup_ratio=0.03,
    group_by_length=True,
    lr_scheduler_type="constant",
)

# Import the trainer from the transformers library
from trl import SFTTrainer

# Create the trainer
trainer = SFTTrainer(
    model=model,
    train_dataset=dataset,
    peft_config=lora_config,
    dataset_text_field="full_text", # This is not used when a formatting_func is provided
    formatting_func=format_prompt, # Use our custom formatting function
    max_seq_length=2048, # Max sequence length
    tokenizer=tokenizer,
    args=training_args,
)

print("Trainer initialized. Starting the fine-tuning process...")

# Start the training
trainer.train()

print("Training complete!")

# --- 7. SAVE THE MODEL ---
# Save the trained adapter to the Colab environment
trainer.model.save_pretrained(adapter_model_name)
print(f"Model adapter saved locally to the '{adapter_model_name}' folder.")

# Optional: You can also push your adapter to the Hugging Face Hub
# trainer.model.push_to_hub(adapter_model_name)
# print(f"Model adapter pushed to Hugging Face Hub as '{adapter_model_name}'.")