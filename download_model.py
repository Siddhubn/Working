from transformers import AutoModelForCausalLM, AutoTokenizer

# --- CONFIGURATION ---
model_name = "google/gemma-2b-it"
# <<<--- SET YOUR LOCAL PATH HERE ---
local_model_path = r"C:\LCC\models\gemma-2b-it" 

print(f"Starting download for model: {model_name}")
print(f"This will be saved to: {local_model_path}")

# Download and save the model
model = AutoModelForCausalLM.from_pretrained(model_name)
model.save_pretrained(local_model_path)

# Download and save the tokenizer
tokenizer = AutoTokenizer.from_pretrained(model_name)
tokenizer.save_pretrained(local_model_path)

print("\nModel and tokenizer download complete!")
print(f"They are saved in the '{local_model_path}' folder.")