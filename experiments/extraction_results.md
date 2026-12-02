# AB#17 – Extraction approach comparison

Tested all three approaches against a 40-skill list (`skills.txt`) on three inputs:

1. **Resume 1** (`sample_resume.txt`): the spaCy synonym list was built from this resume, so spaCy scoring 30/30 here doesn't prove much.
2. **Resume 2** (`sample_resume_2.txt`): a held-out resume that was *not* used to build the synonym list. It uses common wordings such as "K8s", "ReactJS", "NodeJS", "Mongo", "Ubuntu" and "statistical analysis", and it includes one trap ("networking events", where Networking isn't a real skill).
3. **Job description** (`examples/job_descriptions/sample_job.txt`): the only posting in that folder so far.

The answer keys list the skills a human would pick out. The LLM runs used `gemini-3.5-flash`, because the default `gemini-3.8-flash` was still returning 503 "high demand" errors.

## Results

### Resume 1 (synonym list built from it), 30 skills

| Method | Correct | Missed | Wrong/extra | Time |
|---|---|---|---|---|
| Keyword matching | 19 | 11 | 0 | 0.00s |
| spaCy + synonyms | 30 | 0 | 0 | 1s |
| LLM (Gemini 3.5 Flash) | 30 | 0 | 1 (Data Visualization) | 13s |

### Resume 2 (held out), 22 skills

| Method | Correct | Missed | Wrong/extra | Time |
|---|---|---|---|---|
| Keyword matching | 12 | 10 | 1 (Networking) | 0.00s |
| spaCy + synonyms | 12 | 10 | 1 (Networking) | 1s |
| LLM (Gemini 3.5 Flash) | **22** | 0 | 1 (Deep Learning) | 37s* |

### Job description, 7 skills

| Method | Correct | Missed | Wrong/extra | Time |
|---|---|---|---|---|
| Keyword matching | 7 | 0 | 0 | 0.00s |
| spaCy + synonyms | 7 | 0 | 0 | 1s |
| LLM (Gemini 3.5 Flash) | 7 | 0 | 0 | 11s |

\*LLM times include waiting on Gemini so the times differ.

| Method | Cost | Setup |
|---|---|---|
| Keyword matching | Free | Very low |
| spaCy + synonyms | Free | Medium (synonym list has to be maintained) |
| LLM (Gemini) | A few cents per resume | API key + billing, and it can be unavailable (503) |

## What we learned

- **On the held-out resume, spaCy didn't do better than plain keyword matching (12/22 each).** None of that resume's wordings were in the synonym list, so the synonyms added nothing. It missed Kubernetes, ReactJS  React, NodeJS  Node.js, Mongo, MongoDB, RESTful API, REST APIs, Ubuntu etc.
- **Both keyword matching and spaCy fell for "networking events"** and reported Networking. The LLM didn't.
- **The LLM found every skill on all three inputs.** Its two extras were okay rather than wrong fully
- **The job description was easy for all three methods.** The postings tend to name skills directly while resumes use more varied wording. We have only one posting so far, so we should retest when more are added to `examples/job_descriptions/`.
- The 30/30 spaCy score on resume 1 came from building the synonym list on that resume, so it doesn't predict how spaCy will do on new resumes.

## Suggestion

**Use the LLM (Gemini) as the main extractor for resumes, with spaCy + synonyms as the fallback** for when the API is down or busy or done.

- The LLM is the only method that held up on a resume it hadn't seen (22/22 compared with 12/22). A synonym list will always lag behind the ways people actually write their resumes.
- We still check the LLM output against `skills.txt` (the script already keeps only names from the master list), so it can't make up skills outside the list.
- Because we saw 503 errors from Gemini, the app needs retries plus the spaCy rather than relying on the LLM alone.
- For job descriptions, spaCy or keyword matching may be enough since the postings name the skills directly.
- If cost or setup an issue, spaCy is still the best free option. 

# AB#21 – Extraction accuracy on the sample files

Ran `skill_gap.extractor.extract_skills` on every file in `examples/resumes/` (read with `load_resume`) and `examples/job_descriptions/`, and compared each result with its answer key (`answer_key_<name>.txt`). Script: `check_accuracy.py`. Names are compared in lowercase, and a few spellings count as the same skill (for example "rest api" and "REST APIs"). The full list is `SAME_SKILL` in the script.

**Read this first:** `skill_gap/llm_client.py` uses `gemini-2.5-flash`, and Gemini now returns **404 "no longer available"** for that model. `extract_skills` catches the error and quietly falls back to spaCy, so **right now the app never uses the LLM**. The LLM numbers below were measured with `--model gemini-3.5-flash`, which overrides the model for this check only. `llm_client.py` still needs a one-line fix in its own ticket.

"Wrong type" counts skills that were found but marked Required instead of Preferred, or the other way around. It only matters for job descriptions.

## LLM (gemini-3.5-flash), after the prompt fix

| File | Skills in key | Correct | Missed | Wrong/extra | Wrong type |
|---|---|---|---|---|---|
| `plain_resume.pdf` | 5 | 5 | 0 | 0 | 0 |
| `plain_resume.docx` | 5 | 5 | 0 | 0 | 0 |
| `skills_table_resume.pdf` | 8 | 8 | 0 | 0 | 0 |
| `skills_table_resume.docx` | 8 | 8 | 0 | 0 | 0 |
| `two_column_resume.pdf` | 5 | 5 | 0 | 0 | 0 |
| `ai_intern_nvidia.txt` | 19 | 19 | 0 | 0 | 0 |
| `ce_intern_ti.txt` | 24 | 23 | 1 (PCB Design) | 0 | 1 (Firmware Development) |
| `sample_job.txt` | 7 | 6 | 1 (Machine Learning) | 0 | 0 |
| `swe_intern_google.txt` | 12 | 12 | 0 | 1 (Web Services) | 0 |
| **Total** | **93** | **91** | **2** | **1** | **1** |

## spaCy fallback (what the app uses today, while the LLM call fails)

| File | Skills in key | Correct | Missed | Wrong/extra | Wrong type |
|---|---|---|---|---|---|
| `plain_resume.pdf` | 5 | 5 | 0 | 0 | 0 |
| `plain_resume.docx` | 5 | 5 | 0 | 0 | 0 |
| `skills_table_resume.pdf` | 8 | 7 | 1 (Jira) | 0 | 0 |
| `skills_table_resume.docx` | 8 | 7 | 1 (Jira) | 0 | 0 |
| `two_column_resume.pdf` | 5 | 4 | 1 (Bash) | 0 | 0 |
| `ai_intern_nvidia.txt` | 19 | 10 | 9 | 0 | 1 (GitHub) |
| `ce_intern_ti.txt` | 24 | 1 | 23 | 0 | 0 |
| `sample_job.txt` | 7 | 7 | 0 | 0 | 0 |
| `swe_intern_google.txt` | 12 | 5 | 7 | 0 | 1 (Linux) |
| **Total** | **93** | **51** | **42** | **0** | **2** |

spaCy missed on the NVIDIA posting: C, CUDA, Large Language Models, Linear Algebra, Probability, Prompt Engineering, RAG, Statistics, TensorRT. It missed every skill on the TI posting except C++. It missed on the Google posting: Algorithms, Data Structures, Distributed Systems, Go, Object-Oriented Design, REST APIs (written "RESTful APIs"), Shell Scripting.

## What was missed or wrong, and why

**LLM, before the prompt fix:** the first run had **6 extras across 2 files**, all the same kind of mistake. The LLM added a broad category next to a specific skill that already covered it:

- `ai_intern_nvidia.txt`: Artificial Intelligence (next to Machine Learning), Neural Networks (next to Deep Learning), Data Analysis (next to Pandas/NumPy)
- `swe_intern_google.txt`: Version Control (next to Git), Cloud Computing (next to Distributed Systems), Web Services (next to REST APIs)

The two LLM extras in AB#17 (Data Visualization, Deep Learning) were the same kind. This matters because each extra on a job posting shows up as a fake missing skill for the student.

**Fix:** added one rule to `prompts/extract_skills.txt`: do not add a broad category when a more specific skill already covers it, with Version Control/Git, AI/ML and Neural Networks/Deep Learning as examples. Reran only those two files. Extras went from 6 to 1 (Web Services is still there), and nothing new was missed. Test: `test_prompt_tells_llm_to_skip_broad_categories` in `tests/test_extractor.py`.

**LLM mistakes that only happened once (not changed):**

- `sample_job.txt`: missed Machine Learning. It only appears in the title "Machine Learning Engineer", and the prompt says not to include job titles, so this is arguably correct. Deep Learning was found.
- `ce_intern_ti.txt`: missed PCB Design ("custom PCB integration").
- `ce_intern_ti.txt`: marked Firmware Development as Preferred. It is in the "About the Role" section and also in Preferred as "bare-metal firmware development", so this one is a judgment call.

**spaCy fallback:** the problem is not the synonym list. spaCy can only find the 40 skills in `experiments/skills.txt`. That list has no embedded skills (UART, RTOS, Verilog...), no Jira or Bash, and no Go, CUDA or Statistics. It does fine on resumes (28/31) but finds only 23/62 skills on the four job postings (16/55 on the three new ones). It also marks everything Required, which is why GitHub and Linux have the wrong type. Adding synonyms would not help. If we want a better fallback, the skills list has to grow, for example from the skills in `roles.json`.

## Takeaways

- With a working model, the LLM got **91/93 skills (98%)** with 1 extra, on resumes in all three layouts (plain, two columns, table) and on both file types.
- The PDF and DOCX copies of each resume gave the same results, so `load_resume` is not losing any skills.
- **Most urgent fix:** update `MODEL` in `skill_gap/llm_client.py` (Gemini suggests `gemini-3.5-flash-lite`; this test used `gemini-3.5-flash`). Until then every student gets spaCy results.
- The fallback hides LLM failures, so nobody noticed the 404. It should probably also show a warning in the app, not just in the logs.
- `compare_skills` matches names exactly. The LLM wrote "rest api" here, while other files use "REST APIs", so a student who lists "REST APIs" would get a fake gap. It only happened once in this run, so nothing was changed. If it shows up again, run the LLM names through `SYNONYMS` in `clean_skills`.
- The LLM can give different results on each run. Each file was run once (twice for the two rerun files), so treat a single-file difference of ±1 as noise.
