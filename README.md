# Court Judgment Summarization Prototype

**More Clarity at :** https://siddhubn.github.io/Working/

An experiment in presenting court judgments in two formats: plain-language stories and structured legal summaries. It contains a Django demo, a separate Python PDF-to-annotation script, and exploratory Gemma and Mistral fine-tuning scripts.

## Run the web demo locally

Use Python 3.10–3.12 in a virtual environment. From the repository root:

```sh
python -m pip install 'Django>=4.2,<4.3'
cd display
python manage.py migrate
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). The app uses Django templates and SQLite. The upload and results screens are a prototype: the web interface does not send uploads to a model and shows sample results.

## Generate annotations from PDFs

From the repository root, install `pdfplumber` and `google-generativeai` in your virtual environment. Put text-based PDFs in `1950/` and set `GEMINI_API_KEY` in your environment before running `python process_judgments.py`. Do not put the key in source control.

The script extracts text, sends the cleaned text to Gemini for two draft summaries, writes cleaned text to `1950_clean/`, and replaces `annotations.jsonl`. Back up any annotations you want to keep and use only documents you are allowed to send to an external provider. Review generated summaries before relying on them.

The training experiments are optional and require compatible model access, GPU resources, and local path configuration. This prototype is not a legal service.
