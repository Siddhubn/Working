import os
import re
import json
import time
import pdfplumber
import google.generativeai as genai

# --- 1. CONFIGURATION ---
INPUT_DIR = "1950"
CLEAN_TEXT_DIR = "1950_clean"
ANNOTATIONS_FILE = "annotations.jsonl"

# --- 2. THE CLEANING FUNCTION ---
def clean_judgment_text(text):
    """Cleans the raw text extracted from a judgment PDF."""
    # Find the start of the actual judgment to remove metadata
    start_match = re.search(r"(JUDGMENT:|KANIA, HIRALAL J\.|S\.R\. Das, J\.)", text)
    if start_match:
        text = text[start_match.start():]

    # Remove repeating headers
    text = re.sub(r"^.*? vs .*? on \d{1,2} \w+ \d{4}", "", text, flags=re.MULTILINE)
    text = re.sub(r"^.*? vs .*? \.\.\. on \d{1,2} \w+ \d{4}", "", text, flags=re.MULTILINE)

    # Remove footers (fixed the typo in MULTILINE flag)
    text = re.sub(
        r"Indian Kanoon - http://indiankanoon\.org/doc/\d+/?\s*\d*",
        "",
        text,
        flags=re.MULTILINE,
    )

    # <<<--- CORRECTION 1: Fixed invalid regex ---
    # Remove stray tags or unwanted characters
    text = re.sub(r"[‘’“”\"\'<>]", "", text)

    # Remove page break markers
    text = re.sub(r"--- PAGE \d+ ---", "", text)

    # Normalize whitespace
    text = re.sub(r"\n\s*\n", "\n\n", text)
    text = text.strip()
    return text

# --- 3. THE API FUNCTION (WITH UPDATED PROMPT) ---
def generate_summaries_with_gemini(api_key, judgment_text):
    """Uses the Gemini API to generate both a simple and a legal summary."""
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.5-pro")

        # Simple story-like summary
        prompt_simple = f"""
        Your task is to summarize the following court judgment as a simple story that anyone can understand. 
        First, identify the main groups of people involved and give them simple names like 'the Buyer', 'the Seller', 'the Tenant', or 'the Family'. 
        Then, use these names to explain the real-life situation: what was the conflict, what did each side argue, and how did the court finally resolve the problem? 
        Tell it like you're explaining an actual incident, avoiding all complex legal jargon.
        
        Judgment Text:
        {judgment_text}
        """

        # Legal expert summary
        prompt_legal = f"""
        Summarize the following court judgment using precise legal terminology. 
        Identify the key legal issues, the procedural history, the court's holding, and the ratio decidendi.
        
        Judgment Text:
        {judgment_text}
        """

        print("    -> Generating simple 'story' summary with Gemini...")
        response_simple = model.generate_content(prompt_simple)
        summary_simple = response_simple.text if response_simple else "[EMPTY]"

        time.sleep(2)

        print("    -> Generating 'expert' legal summary with Gemini...")
        response_legal = model.generate_content(prompt_legal)
        summary_legal = response_legal.text if response_legal else "[EMPTY]"

        return summary_simple, summary_legal

    except Exception as e:
        print(f"    -> An error occurred with the Gemini API: {e}")
        return "[DRAFT-ERROR] Could not generate summary.", "[DRAFT-ERROR] Could not generate summary."

# --- 4. THE MAIN PROCESSING LOGIC ---
def process_all_pdfs():
    """Main function to loop through PDFs, clean them, and create the annotation file."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Set GEMINI_API_KEY in your environment before running this script.")

    if not os.path.exists(CLEAN_TEXT_DIR):
        os.makedirs(CLEAN_TEXT_DIR)

    all_annotations = []
    try:
        pdf_files = [f for f in os.listdir(INPUT_DIR) if f.lower().endswith(".pdf")]
        print(f"Found {len(pdf_files)} PDF(s) in '{INPUT_DIR}' folder.")
    except FileNotFoundError:
        print(f"Error: The directory '{INPUT_DIR}' was not found. Please make sure it exists.")
        return

    for filename in pdf_files:
        print(f"Processing: {filename}...")
        pdf_path = os.path.join(INPUT_DIR, filename)
        
        # <<<--- CORRECTION 2: Logic to ensure output is always a .txt file ---
        base_filename, _ = os.path.splitext(filename)
        clean_text_filename = f"{base_filename}.txt"
        clean_text_path = os.path.join(CLEAN_TEXT_DIR, clean_text_filename)

        raw_text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        raw_text += page_text + "\n"
        except Exception as e:
            print(f"  -> Could not process {filename}. Error: {e}")
            continue

        cleaned_text = clean_judgment_text(raw_text)

        with open(clean_text_path, "w", encoding="utf-8") as f_out:
            f_out.write(cleaned_text)

        summary_simple, summary_legal = generate_summaries_with_gemini(
            api_key, cleaned_text
        )
        print("    -> Draft summaries generated.")

        annotation_data = {
            "file_name": pdf_path,
            "full_text": cleaned_text,
            "summary_simple": summary_simple,
            "summary_legal": summary_legal,
        }
        all_annotations.append(annotation_data)

    with open(ANNOTATIONS_FILE, "w", encoding="utf-8") as f_jsonl:
        for entry in all_annotations:
            json.dump(entry, f_jsonl)
            f_jsonl.write("\n")

    print(f"\nProcessing complete! Clean text files are in '{CLEAN_TEXT_DIR}'.")
    print(f"Annotation file with AI-generated drafts is ready in '{ANNOTATIONS_FILE}'.")

# --- 5. SCRIPT EXECUTION ---
if __name__ == "__main__":
    process_all_pdfs()