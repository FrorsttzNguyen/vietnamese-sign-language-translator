# System Design Notes

## Functional Requirements

- User uploads one sign-language video.
- System predicts raw Vietnamese text from the video.
- System optionally normalizes the raw text with an LLM.
- System returns raw text, normalized text, confidence, and model metadata.

## Non-Functional Requirements

- Keep video files private and local to inference.
- Do not send video to external LLM APIs.
- Return predictable JSON errors.
- Support local development without paid APIs.
- Keep model checkpoint configurable.
- Make the architecture easy to explain in interviews.

## Main Trade-Offs

### Local Process vs ML Service

Local process is simpler for MVP:

```text
backend -> python script
```

ML service is better after the MVP:

```text
backend -> FastAPI ML service
```

The ML service avoids loading the model for every request.

### Gloss-Free First vs Continuous Gloss First

Gloss-free first is faster because the model path already exists.

Continuous gloss is more explainable but should be a future phase because the model is not trained yet.

### LLM Normalization vs Raw Output

LLM normalization improves Vietnamese readability, but it must be optional and conservative.

The system must always preserve raw model output for debugging and evaluation.

