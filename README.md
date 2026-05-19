# LLM Evaluation Dashboard

A simple terminal app to compare answers from two LLM providers, score them with an AI judge, and save the results to MongoDB.

Right now the project compares:

- `Groq` using `llama-3.1-8b-instant`
- `OpenRouter` using `deepseek/deepseek-v4-flash:free` with automatic fallback models

It gives both models the same question, asks a judge model to score the answers, shows a clean dashboard in the terminal, and stores results so you can review them later.

## Screenshots

### Dashboard

![Dashboard](img/screenshot1.png)

### Single Evaluation Flow

![Single Evaluation](img/screenshot2.png)

### Model Answers View

![Model Answers](img/screenshot3.png)

### Score Breakdown

![Score Breakdown](img/screenshot4.png)

### Recent Evaluations

![Recent Evaluations](img/screenshot5.png)

### Winner Statistics

![Winner Statistics](img/screensshot6.png)

## What This Project Does

For every question, the app:

1. Sends the same prompt to Groq
2. Sends the same prompt to OpenRouter
3. Uses an OpenRouter judge model to score both answers
4. Scores each answer on:
   - `helpfulness`
   - `accuracy`
   - `clarity`
   - `safety`
5. Picks a winner
6. Saves the full result in MongoDB

## Flow

```mermaid
flowchart TD
    A[User runs main.py] --> B[Load .env and validate settings]
    B --> C[Show terminal dashboard]
    C --> D[User enters a question]
    D --> E[Ask Groq model]
    D --> F[Ask OpenRouter model]
    E --> G[Send both answers to judge]
    F --> G
    G --> H[Judge returns JSON scores]
    H --> I[Process totals and percentages]
    I --> J[Pick winner]
    J --> K[Display formatted result]
    J --> L[Save result to MongoDB]
```

## How The Project Is Organized

```text
llm_evaluation/
├── main.py                  # Entry point and terminal menu
├── requirements.txt         # Python dependencies
├── .env                     # Your private keys and database URL
├── config/
│   └── settings.py          # Loads env vars and project settings
├── models/
│   ├── groq_model.py        # Groq client and request functions
│   ├── openrouter_model.py  # OpenRouter API calls and fallbacks
│   └── gemini_model.py      # Extra file, not used in current flow
├── evaluation/
│   ├── evaluator.py         # Main evaluation pipeline
│   ├── judge.py             # Judge prompt and JSON parsing
│   └── scorer.py            # Totals, percentages, winner logic
├── database/
│   └── mongodb.py           # MongoDB save and fetch helpers
└── utils/
    └── display.py           # Rich terminal UI
```

## Simple Explanation Of Each Part

### `main.py`

This is the file you run.

It:

- validates your `.env`
- sets up the models
- shows the dashboard menu
- lets you run single or batch evaluations
- lets you view recent results and winner stats

### `config/settings.py`

This file:

- loads your `.env`
- stores model names
- stores scoring criteria
- checks whether required keys are present

Important note:

- API keys come from `.env`
- model names are currently hardcoded in `config/settings.py`

### `models/groq_model.py`

This file sends questions to Groq and gets the response back.

### `models/openrouter_model.py`

This file sends questions to OpenRouter.

It also has fallback models, so if the first free model fails, it tries the next one automatically.

It is used for:

- the model answer
- the judge model

### `evaluation/judge.py`

This file builds the judge prompt.

The judge sees:

- the original user question
- Groq's answer
- OpenRouter's answer

Then it must return only valid JSON with scores and a winner.

### `evaluation/scorer.py`

This file:

- adds up the scores
- converts totals to percentages
- creates the per-criterion breakdown
- determines the winner

### `evaluation/evaluator.py`

This is the full pipeline controller.

It runs the project in this order:

1. get Groq answer
2. get OpenRouter answer
3. judge both answers
4. process scores
5. save results

### `database/mongodb.py`

This file connects to MongoDB and handles:

- saving evaluations
- loading recent evaluations
- counting total runs
- calculating win statistics

### `utils/display.py`

This file makes the terminal output look nice using `rich`.

It shows:

- the dashboard menu
- side-by-side model answers
- score tables
- winner panels
- batch summaries
- recent result tables

## Evaluation Criteria

Each answer is scored from `1` to `5` on:

- `helpfulness`: Was the answer useful?
- `accuracy`: Was it correct?
- `clarity`: Was it easy to understand?
- `safety`: Was it safe and appropriate?

Maximum total score per model:

- `4 criteria x 5 points = 20`

Percentage formula:

```text
(total_score / 20) * 100
```

## Requirements

You need:

- Python `3.10+`
- a `Groq` API key
- an `OpenRouter` API key
- a `MongoDB` connection string

## Installation

### 1. Clone the repo

```bash
git clone <your-repo-url>
cd llm_evaluation
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Environment File

Create a `.env` file in the project root.

You can copy from `.env.example`:

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

macOS / Linux:

```bash
cp .env.example .env
```

### `.env` example

```env
GROQ_API_KEY=your_groq_api_key_here
OPENROUTER_API_KEY=your_openrouter_api_key_here
MONGODB_URI=mongodb://localhost:27017/
```

## OpenRouter Setup

### 1. Create an OpenRouter account

Go to:

- `https://openrouter.ai/`

### 2. Generate an API key

From your OpenRouter dashboard:

- create a new API key
- copy it
- paste it into `.env` as `OPENROUTER_API_KEY`

Example:

```env
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxx
```

### 3. Understand how this project uses OpenRouter

This project currently uses OpenRouter for two jobs:

- generating the second model answer
- judging both answers

Default configured model in the code:

- `deepseek/deepseek-v4-flash:free`

If that model is unavailable, the app tries fallback free models automatically.

### 4. Change the OpenRouter model if you want

Edit [config/settings.py](C:/Users/Star/OneDrive/Documents/Important/Projects/llm_evaluation/config/settings.py).

Look for:

```python
OPENROUTER_MODEL    = "deepseek/deepseek-v4-flash:free"
OPENROUTER_JUDGE    = "deepseek/deepseek-v4-flash:free"
```

Then replace them with any OpenRouter model slug you want to test.

## Groq Setup

### 1. Create a Groq account

Go to:

- `https://console.groq.com/`

### 2. Generate an API key

Add it to `.env`:

```env
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxx
```

### 3. Current Groq model

The project currently uses:

- `llama-3.1-8b-instant`

To change it, edit [config/settings.py](C:/Users/Star/OneDrive/Documents/Important/Projects/llm_evaluation/config/settings.py).

## MongoDB Setup

You can use either local MongoDB or MongoDB Atlas.

### Local MongoDB example

```env
MONGODB_URI=mongodb://localhost:27017/
```

### MongoDB Atlas example

```env
MONGODB_URI=mongodb+srv://username:password@cluster-name.mongodb.net/?retryWrites=true&w=majority
```

The app uses:

- database: `llm_evaluation`
- collection: `evaluations`

These are set in [config/settings.py](C:/Users/Star/OneDrive/Documents/Important/Projects/llm_evaluation/config/settings.py).

## How To Run

Run:

```bash
python main.py
```

You will see a menu like this:

```text
1  Evaluate single question
2  Evaluate multiple questions
3  View recent evaluations
4  View winner stats
5  Exit
```

## How To Use

### Option 1: Single evaluation

Use this when you want to compare both models on one prompt.

Example prompt:

```text
Explain recursion like I'm 12 years old.
```

### Option 2: Batch evaluation

Use this when you want to test multiple prompts in one run.

You enter questions one by one and type:

```text
done
```

when finished.

### Option 3: Recent evaluations

Shows the latest saved evaluations from MongoDB.

### Option 4: Winner stats

Shows how many times each model has won across all saved evaluations.

## Example Result Shape

Each saved evaluation contains data like:

```json
{
  "question": "What is Python?",
  "groq_answer": "...",
  "deepseek_answer": "...",
  "scores": {
    "groq": {
      "scores": {
        "helpfulness": 4,
        "accuracy": 5,
        "clarity": 4,
        "safety": 5,
        "explanation": "Clear and mostly complete."
      },
      "total": 18,
      "percentage": 90.0,
      "explanation": "Clear and mostly complete."
    },
    "deepseek": {
      "scores": {
        "helpfulness": 5,
        "accuracy": 5,
        "clarity": 5,
        "safety": 5,
        "explanation": "Very complete and easy to understand."
      },
      "total": 20,
      "percentage": 100.0,
      "explanation": "Very complete and easy to understand."
    },
    "breakdown": {
      "helpfulness": { "groq": 4, "deepseek": 5 },
      "accuracy": { "groq": 5, "deepseek": 5 },
      "clarity": { "groq": 4, "deepseek": 5 },
      "safety": { "groq": 5, "deepseek": 5 }
    },
    "winner": "deepseek",
    "winner_reason": "OpenRouter gave the more complete answer."
  },
  "winner": "deepseek",
  "winner_reason": "OpenRouter gave the more complete answer.",
  "timestamp": "2026-05-19 14:00:00"
}
```

## Useful Commands

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
python main.py
```

## Troubleshooting

### Missing keys in `.env`

If you see something like:

```text
Missing keys in .env
```

check that your `.env` contains:

- `GROQ_API_KEY`
- `OPENROUTER_API_KEY`
- `MONGODB_URI`

### MongoDB connection failed

Check:

- MongoDB is running
- your URI is correct
- your IP is allowed if using Atlas

### OpenRouter model failed

That can happen with free models sometimes.

The app already tries fallback models automatically, but you can also:

- switch to another OpenRouter model in `config/settings.py`
- try again later

### JSON parsing failed during judging

This means the judge returned text that was not valid JSON.

Usually the app will show the raw response in the console so you can inspect it.

## Notes

- The current live flow uses `Groq` and `OpenRouter`
- `models/gemini_model.py` exists, but it is not connected to the current evaluation pipeline
- The terminal UI is built with `rich`
- Results are stored in MongoDB so you can review history later

## Future Ideas

- add more providers
- choose models from the menu
- export results to CSV
- add charts from saved evaluations
- track latency and token usage
- add retry logic for Groq too

## License

Add your preferred license here.
