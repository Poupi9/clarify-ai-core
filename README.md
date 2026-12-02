# Clarify AI Core

AI experiments built around [Clarify: Couple Dairy](https://apps.apple.com/us/app/clarify-couple-dairy/id6761012915), a mobile app that helps couples communicate with the principles of Nonviolent Communication (NVC).

This repository holds two projects:

1. **Emotion classifier**: a DistilBERT model fine-tuned to detect the emotion behind a message, with an API and a web demo.
2. **Prompt evaluator**: a small pipeline that checks the output of an NVC reformulation prompt.

> **Status: prototype.** The classifier is not integrated into the App Store app because its performance was not good enough, and the hosted demo is no longer maintained.

## 1. Emotion classifier

### How it works

```
message or screenshot
        |
        |  screenshot only: Gemini 2.5 Flash extracts the text
        v
DistilBERT (fine-tuned)  ->  emotion + confidence
        |
        v
Gemini 2.5 Flash         ->  short explanation of the subtext
        |
        v
web demo                 ->  user feedback stored in Supabase
```

Five classes: `JOY_AFFECTION`, `SADNESS_PAIN`, `ANGER_HOSTILITY`, `FEAR_ANXIETY`, `COMPLEX_SURPRISE`.

Model on Hugging Face: [poupi9/clarify-emotion-classifier](https://huggingface.co/poupi9/clarify-emotion-classifier)

### Data and training

| Item | Value |
|---|---|
| Data | 100 synthetic messages generated with Gemini, 20 per class |
| Base model | `distilbert-base-uncased` |
| Split | 80% training, 20% test (`random_state=42`) |
| Training | 3 epochs, batch size 8 |
| Metrics computed | accuracy, weighted F1 |

### Limitations

- The dataset is very small, and the test set holds only 20 messages.
- All data is synthetic, so it does not reflect the variety of real conversations.
- The model is trained on English text only.

### Next steps

- Grow the dataset and review the synthetic labels by hand.
- Report accuracy, F1 and a confusion matrix.
- Use the feedback collected by the demo to find the classes the model confuses.
- Compare with a baseline (TF-IDF and logistic regression) and with an LLM prompt.

### Files

| File | Role |
|---|---|
| `emotion_classifier/data_generator.py` | Generates the synthetic dataset |
| `emotion_classifier/labels.py` | Names of the five classes |
| `emotion_classifier/preprocessor.py` | Cleans the text and encodes labels |
| `emotion_classifier/trainer.py` | Fine-tunes and evaluates the model |
| `emotion_classifier/push_to_hub.py` | Publishes the model to Hugging Face |
| `emotion_classifier/api.py` | FastAPI service (`/predict`, `/health`) |
| `emotion_classifier/rate_limit.py` | Request limits of the API |
| `clarify-frontend/index.html` | Web demo with a feedback loop |

### Run the API locally

```bash
cd emotion_classifier
pip install -r requirements.txt python-dotenv
echo "GEMINI_API_KEY=your_key" > .env
uvicorn api:app --reload
```

The model is downloaded from Hugging Face on the first request.

```bash
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"text": "have fun tonight, do not worry about me"}'
```

`/predict` accepts 10 requests per minute per client and 200 per day in total (`RATE_LIMIT_PER_MINUTE`, `RATE_LIMIT_PER_DAY`). Text is limited to 2,000 characters and screenshots to about 5 MB. The counters are kept in memory.

To use the web demo with this local server, set `API_URL` in `clarify-frontend/index.html` to `http://127.0.0.1:8000/predict`.

## 2. Prompt evaluator

An object-oriented pipeline that sends raw notes to Gemini 2.5 Flash, asks for an NVC reformulation in JSON, and checks each answer:

- **Schema**: the keys `original`, `nvc` and `mood_category` are present.
- **Category**: the emotion belongs to the five allowed classes.
- **Length**: the reformulation stays within a ratio of the original length.

Results are exported to CSV and plotted with Matplotlib. The report currently in the repository covers two sample notes, so it shows that the pipeline works, not how good the prompt is.

| File | Role |
|---|---|
| `prompt_evaluator/main.py` | Runs the pipeline |
| `prompt_evaluator/BaseEvaluator.py` | Checks and report export |
| `prompt_evaluator/PromptEvaluator.py` | Gemini calls and JSON parsing |
| `prompt_evaluator/dataset_loader.py` | Loads the input notes |
| `prompt_evaluator/visualizer.py` | Draws the pass-rate chart |
| `data/raw_data.json` | Input notes |

## Tech stack

Python, PyTorch, Hugging Face Transformers and Datasets, scikit-learn, pandas, Matplotlib, FastAPI, Gemini API, Supabase.
