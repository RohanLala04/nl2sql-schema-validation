# LLM-Driven Natural Language to SQL Pipeline

A Python pipeline that translates natural-language business questions into validated, executable SQL through schema-aware prompt engineering with local LLM inference via Ollama.

## Architecture

```
                     ┌──────────────────────────────────┐
                     │        NL2SQLPipeline             │
                     │  (orchestration + retry logic)    │
                     └──────────┬───────────────────────┘
                                │
    ┌───────────┬───────────────┼───────────────┬──────────────┐
    ▼           ▼               ▼               ▼              ▼
┌────────┐ ┌──────────┐ ┌────────────┐ ┌────────────┐ ┌───────────┐
│ Schema │ │ Prompt   │ │    LLM     │ │ Validator  │ │ Executor  │
│Manager │→│ Builder  │→│  (Ollama)  │→│ (syntax +  │→│ (SQLite)  │
│        │ │          │ │            │ │  schema)   │ │           │
└────────┘ └──────────┘ └────────────┘ └────────────┘ └───────────┘
     ↑                                       │
     │            retry with error           │
     └───────────────feedback────────────────┘
```

**Pipeline per query:**
1. **Schema Manager** — loads table/column metadata from the database
2. **Prompt Builder** — constructs a schema-aware prompt with sample data and the question
3. **LLM Generation** — Ollama generates SQL from the prompt
4. **Validator** — checks syntax via `EXPLAIN` and verifies table/column references against schema
5. **Executor** — runs the SQL and returns results
6. **Retry** — if validation or execution fails, feeds the error back to the LLM (up to 2 retries)

## Sample Database

The included sample database models a medical/dental clinic with 6 tables spanning 5 query categories:

| Category | Tables | Example Question |
|----------|--------|-----------------|
| Financial | `loans`, `loan_payments` | "How much of the $300K loan have we paid off?" |
| HR/Staff | `staff` | "Which staff licenses expire next year?" |
| Operations | `procedures` | "How many procedures did we perform last year?" |
| Insurance | `patients` | "List the insurance companies our patients use" |
| Scheduling | `appointments` | "How many patients are scheduled for next 3 months?" |

## Prerequisites

- **Python 3.10+**
- **Ollama** ([install](https://ollama.com/)) or Docker

## Setup

### 1. Start Ollama

**Option A — Docker:**
```bash
docker compose up -d
docker exec ollama-server ollama pull llama3.2
```

**Option B — Local:**
```bash
ollama pull llama3.2
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create the sample database

```bash
python create_sample_db.py
```

## Usage

### Interactive Q&A

```bash
python main.py --db clinic.db
```

```
Q: How much of the equipment loan have we paid off?

[SUCCESS] How much of the equipment loan have we paid off?
SQL: SELECT SUM(principal_portion) as total_principal_paid FROM loan_payments WHERE loan_id = 1
Validation: OK
Retries: 0
Columns: ['total_principal_paid']
Rows (1):
  [137897.37]
```

### Single query

```bash
python main.py --db clinic.db --query "Which insurance company covers the most patients?"
```

### Configuration

| Flag | Default | Description |
|------|---------|-------------|
| `--db` | `clinic.db` | Path to SQLite database |
| `--ddl` | — | Path to DDL file (alternative schema source) |
| `--query` | — | Single query mode |
| `--model` | `llama3.2` | Ollama model name |
| `--log` | `logs/queries.json` | Query log output |

### Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | `llama3.2` | Model for SQL generation |

## Evaluation

The evaluation framework runs 25 test queries across all 5 categories:

```bash
python evaluate.py
```

```
[ 1/25] [financial   ] How much of the $300,000 equipment loan have we pa... PASS (rows=1, 2340ms)
[ 2/25] [financial   ] What is the total interest we have paid on all loa... PASS (rows=1, 1890ms)
...
============================================================
EVALUATION SUMMARY
============================================================
  SQL Generation Success:  23/25 (92%)
  Full Pass (+ row check): 21/25 (84%)
  Average Latency:         2150ms
  Average Retries:         0.2

  Per-category breakdown:
    financial   : 5/5 pass
    hr_staff    : 4/5 pass
    insurance   : 5/5 pass
    operations  : 4/5 pass
    scheduling  : 3/5 pass
```

## Project Structure

```
├── pipeline.py          # Core: schema loading, prompt building, LLM client,
│                        #   SQL validation, execution, retry orchestration
├── main.py              # CLI interface (interactive + single query)
├── evaluate.py          # Evaluation framework (25 queries, 5 categories)
├── create_sample_db.py  # Sample clinic database generator (6 tables, ~100 rows)
├── docker-compose.yml   # Ollama container setup
├── requirements.txt
└── .gitignore
```

## Key Design Decisions

- **Schema-aware prompting** — the full DDL + sample rows are injected into every prompt so the LLM knows exact table/column names and data types
- **Retry with error feedback** — if SQL fails validation or execution, the error message is fed back to the LLM for self-correction (up to 2 retries)
- **SQLite for portability** — no external database server needed; the pipeline works with any SQLite database file
- **Minimal dependencies** — only `requests` (for Ollama HTTP calls); everything else is Python stdlib
- **Separation of concerns** — schema management, prompt construction, LLM calls, validation, and execution are independent modules

## Tech Stack

- **Python 3.10+**
- **Ollama** — local LLM inference
- **Llama 3.2** — language model
- **SQLite** — embedded database
- **Docker** — containerized Ollama deployment
