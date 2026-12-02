# Experiments

Scripts for comparing skill extraction approaches. The results are in [extraction_results.md](extraction_results.md).

## Setup

Run these commands from inside this folder, because the script finds the skills file and the sample files by their relative paths.

```bash
cd experiments
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

You have to run `python -m spacy download en_core_web_sm` first, or the spaCy test fails with "Can't find model 'en_core_web_sm'".

For the LLM test, put `GEMINI_API_KEY=...` in a `.env` file (see `../.env.example`). Without a key, the script skips the LLM test.

## Running

```bash
# Default: sample_resume.txt checked against answer_key.txt
python extraction_comparison.py

# Any other resume or job description, with its own answer key
python extraction_comparison.py --input sample_resume_2.txt --key answer_key_2.txt
python extraction_comparison.py --input ../examples/job_descriptions/sample_job.txt --key answer_key_sample_job.txt

# Skip the LLM test
python extraction_comparison.py --no-llm

# Use a different Gemini model
LLM_MODEL=gemini-3.5-flash python extraction_comparison.py
```

## Files

| File | What it is |
|---|---|
| `skills.txt` |  List of 40 skills |
| `sample_resume.txt` / `answer_key.txt` | First test resume. The spaCy synonym list was built from this one. |
| `sample_resume_2.txt` / `answer_key_2.txt` | Second resume, held out. It was not used to build the synonym list. |
| `answer_key_sample_job.txt` | Answer key for `../examples/job_descriptions/sample_job.txt` |
| `answer_key_<name>.txt` | Answer key for each file in `../examples/resumes/` and `../examples/job_descriptions/` (AB#21). The `.pdf` and `.docx` copies of a resume share one key. In job description keys, preferred skills are written as `Docker \| Preferred`. |
| `check_accuracy.py` | AB#21 script that runs `extract_skills` on every sample file and scores it against the answer keys |
| `accuracy_outputs_llm.json` / `accuracy_outputs_spacy.json` | Saved results from the last `check_accuracy.py` run, so you can rescore with `--saved` without calling the LLM |

## Checking extraction accuracy (AB#21)

Run from the repo root, not this folder:

```bash
PYTHONPATH=. python experiments/check_accuracy.py --model gemini-3.5-flash   # LLM
PYTHONPATH=. python experiments/check_accuracy.py --spacy                    # spaCy fallback only
PYTHONPATH=. python experiments/check_accuracy.py --saved                    # rescore the last LLM run, no API calls
PYTHONPATH=. python experiments/check_accuracy.py --model gemini-3.5-flash --only ce_intern_ti   # rerun one file
```

In LLM mode the spaCy fallback is turned off, so an API error stops the run instead of quietly scoring spaCy output.
