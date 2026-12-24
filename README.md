# RunbookQA

Ask a troubleshooting question and get a short, cited answer from Markdown runbooks. A local LLM selects the relevant instructions. Python checks every quotation against the retrieved text before displaying it.

**Example question** · What should I do after HTTP 429?

**Target answer** · [quota] For HTTP 429 responses, wait for the Retry-After interval before retrying.

[Read the sample runbooks](runbooks.md) · [Inspect the prompt and validator](runbook.py) · [Explore the evaluation cases](evaluate.py)

## Try it in one minute

Use Python 3.10+ with no pip dependencies. Search mode works offline without a model.

```sh
git clone https://github.com/ashutosh1890/RunbookQA.git
cd RunbookQA
python runbook.py "What should I do after HTTP 429?" --search
python -m unittest -v
python evaluate.py
```

Search returns two candidates for this question. Both mention HTTP, but only the quota section mentions 429. The next step asks the model to choose the right lines.

## Run the LLM

Install [Ollama](https://ollama.com/), start the local app or run `ollama serve` in another terminal, then run the following commands.

```sh
ollama pull llama3.2:3b
python runbook.py "What should I do after HTTP 429?"
python runbook.py "Who owns the dashboard?"
python evaluate.py --model llama3.2:3b
```

Pass `--model NAME` to use another installed chat model that supports JSON output. The client sends the question and retrieved sections to the local Ollama endpoint. Use a local model for private notes.

## Why extractive RAG?

A paraphrase can silently change a timeout or remove a condition. This project trades conversational flexibility for auditable wording.

1. **Retrieve** · BM25 scores Markdown sections using term rarity and document length. The context builder packs up to three whole sections into 1,800 serialized characters. Oversized sections are skipped.
2. **Select** · A system prompt defines a JSON contract, separates instructions from document data and asks for an empty evidence list when information is missing. Temperature is zero.
3. **Check** · Every source must be in the retrieved set and every quote must match a complete line in that source. One invalid citation rejects the response. Empty retrieval skips inference.
4. **Evaluate** · Compare retrieval ranking with exact evidence selection to distinguish search failures from model errors.

## Reproducible checks

| Check | Offline result |
| --- | --- |
| Unit tests, including a mocked Ollama exchange | 8 passed |
| Expected section ranked first | 12 of 12 answerable questions |
| Expected section in top three | 12 of 12 answerable questions |

The small synthetic set is a regression check. It shares vocabulary with the runbooks and cannot establish production accuracy. The model evaluation separately measures exact evidence match across 16 questions and abstention on four unsupported requests. Invalid responses count as failures. No live model scores are reported.

Try the dashboard ownership question. Search finds a section about stale data, but it names no owner. The desired result is abstention. A genuine quote can still be irrelevant, and the validator cannot detect that mistake or guarantee resistance to prompt injection.

## Use your own notes

Create `private/notes.md` with unique section IDs and one complete instruction per line. Keep each section short enough for the context budget.

```md
## uploads | File uploads
If uploads stall, compare the file size with the configured upload limit.
```

```sh
python runbook.py "Why do uploads stall?" --docs private/notes.md
```

The bundled runbooks are fictional examples. The assistant only reads notes and prints text. It never executes remediation commands.
