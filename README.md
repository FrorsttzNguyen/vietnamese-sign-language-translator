# Vietnamese Sign Language Translator

Vietnamese Sign Language Translator is a long-term project for building a practical video-to-text translation system for Vietnamese Sign Language (VSL).

The goal is to help reduce communication barriers by translating VSL videos into readable Vietnamese sentences, while keeping the engineering architecture clean enough for real product development, research experiments, and future deployment.

## Motivation

Vietnamese Sign Language translation is still an underdeveloped area compared with spoken-language NLP and general computer vision. A useful VSL translation product should provide more than a model checkpoint. It should support a complete workflow:

```text
upload video
  -> run sign-language inference
  -> inspect raw model output
  -> normalize the sentence
  -> return final Vietnamese text
```

This repository is intended to grow over time into a portfolio-quality system with clear frontend, backend, ML inference, evaluation, and deployment boundaries.

## Planned Architecture

The target pipeline is:

```text
VSL video
  -> trained VSL checkpoint model
  -> raw Vietnamese text or continuous gloss sequence
  -> sentence normalizer
  -> final Vietnamese sentence
```

The project will evolve through several stages:

- baseline video understanding experiments
- trained checkpoint inference integration
- continuous gloss support
- sentence normalization
- evaluation and comparison views
- deployment-ready API and UI

## Branches

`main` is the stable public landing branch for the project overview and shared structure.

Active development happens in feature branches:

```text
feature/vision-baseline-mvp
```

The `feature/vision-baseline-mvp` branch contains the first experimental implementation. It uses a Vision LLM baseline to test the product flow before the trained VSL checkpoint is connected.

That branch is intentionally temporary:

```text
video -> Vision LLM baseline -> Vietnamese text
```

The final product path will replace that middle step with:

```text
video -> trained VSL checkpoint model -> text/gloss -> normalizer
```

## Public Repository Scope

This public repository does not include:

- private VSL videos
- dataset spreadsheets
- model checkpoints
- API keys
- local planning notes

Those files should remain local or be stored in private infrastructure.

## Tech Direction

Current planned stack:

- Frontend: React + Vite + TypeScript
- Backend: FastAPI
- ML inference: Python service or script boundary
- Future model path: custom VSL checkpoint
- Optional text normalization: LLM provider behind a replaceable interface

## Roadmap

- Build and document the Vision Baseline MVP
- Add checkpoint inference contract
- Add local ML inference service
- Add continuous gloss support
- Add evaluation metrics
- Add model comparison UI
- Add Docker-based local production setup
- Prepare public demo deployment after model and safety limits are ready

## Status

This project is in early development. The current public focus is architecture, product flow, and safe experimentation. The trained checkpoint pipeline will be added in a later development phase.

