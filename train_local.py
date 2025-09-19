import os
import torch
import gc
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer, 
    BitsAndBytesConfig,
    TrainingArguments,
)
from peft import LoraConfig, get_peft_model
import json
from trl import SFTTrainer

# --- 1. SETUP & CONFIGURATION ---
base_model_name = r"C:\LCC\models\gemma-2b-it" 
adapter_model_name = "LegalCompass-Gemma-v1"
dataset_file = "annotations.jsonl"

def setup_environment():
    """Cleans up memory and sets up authentication."""
    print("Flushing GPU memory...")
    gc.collect()
    torch.cuda.empty_cache()
    print("GPU memory flushed.")
    print("\nEnsure you have logged into Hugging Face via the terminal.")
    print("Command: huggingface-cli login")

# --- 2. DATASET PREPARATION ---
def prepare_dataset(file_path):
    """Loads and formats the dataset for training."""
    print(f"\nLoading dataset from {file_path}...")
    dataset = load_dataset('json', data_files=file_path, split='train')

    def create_training_prompt(example):
        if torch.rand(1).item() > 0.5:
            prompt = f"<bos><start_of_turn>user\nYour task is to summarize the following court judgment as a simple story... (full prompt)\n\n### Judgment Text:\n{example['full_text']}<end_of_turn>\n<start_of_turn>model\n{example['summary_simple']}<end_of_turn><eos>"
        else:
            prompt = f"<bos><start_of_turn>user\nSummarize the following court judgment using precise legal terminology... (full prompt)\n\n### Judgment Text:\n{example['full_text']}<end_of_turn>\n<start_of_turn>model\n{example['summary_legal']}<end_of_turn><eos>"
        return {"text": prompt}

    processed_dataset = dataset.map(create_training_prompt)
    print("Dataset processed and formatted with a 'text' field.")
    return processed_dataset

# --- 3. MODEL FINE-TUNING ---
def train_model():
    """Main function to load the model, configure, and run training."""
    processed_dataset = prepare_dataset(dataset_file)

    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16,
        bnb_4bit_use_double_quant=False,
    )

    print(f"\nLoading base model: {base_model_name}...")
    model = AutoModelForCausalLM.from_pretrained(
        base_model_name,
        quantization_config=bnb_config,
        device_map="auto",
    )
    model.config.use_cache = False
    
    tokenizer = AutoTokenizer.from_pretrained(base_model_name, trust_remote_code=True)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    print("Base model and tokenizer loaded.")

    lora_config = LoraConfig(
        lora_alpha=16,
        lora_dropout=0.1,
        r=64,
        bias="none",
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, lora_config)
    model.gradient_checkpointing_enable()
    print("PEFT model configured with gradient checkpointing.")

    training_args = TrainingArguments(
        output_dir="./results",
        num_train_epochs=1,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=4,
        optim="paged_adamw_32bit",
        learning_rate=2e-4,
        weight_decay=0.001,
        fp16=False,
        bf16=True,
        max_grad_norm=0.3,
        max_steps=-1,
        warmup_ratio=0.03,
        group_by_length=True,
        lr_scheduler_type="constant",
    )

    trainer = SFTTrainer(
        model=model,
        train_dataset=processed_dataset,
        peft_config=lora_config,
        dataset_text_field="text",
        max_seq_length=2048,
        tokenizer=tokenizer,
        args=training_args,
        packing=False,
    )

    print("\nTrainer initialized. Starting fine-tuning on your laptop...")
    trainer.train()
    print("\nTraining complete!")

    trainer.model.save_pretrained(adapter_model_name)
    print(f"Model adapter saved locally to the '{adapter_model_name}' folder.")

# --- 4. SCRIPT EXECUTION ---
if __name__ == "__main__":
    setup_environment()
    train_model()