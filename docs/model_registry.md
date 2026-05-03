# Model Registry

## gloss_free_v1

Task:

```text
video -> raw Vietnamese text
```

Current product role:

```text
MVP inference model
```

Checkpoint path:

```text
ml/checkpoints/gloss_free_best.ckpt
```

Config path:

```text
ml/configs/gloss_free.yaml
```

Expected inference output:

```json
{
  "raw_text": "toi muon hoc lap trinh",
  "confidence": 0.74,
  "model_name": "gloss_free_v1",
  "latency_ms": 1320
}
```

Notes:

- Do not commit checkpoint files.
- Backend reads checkpoint path from environment config.
- LLM receives only `raw_text`, never video.

## continuous_gloss_v1

Status:

```text
planned
```

Future task:

```text
video -> gloss sequence
```

Expected future output:

```json
{
  "gloss_sequence": ["TOI", "MUON", "HOC", "LAP_TRINH"],
  "confidence": 0.68,
  "model_name": "continuous_gloss_v1",
  "latency_ms": 1600
}
```

