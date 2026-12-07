# Training applications

A training application runs one training job on your cluster and saves the
model it trains. Each run is a version of the application.

| File | Trains |
|---|---|
| [`hf-trainer.yaml`](hf-trainer.yaml) | Your own Hugging Face Trainer script, [`hf-trainer/train.py`](hf-trainer/train.py), checked out from this repository: SmolLM2 135M Instruct on part of the Alpaca (cleaned) dataset, on CPU |
| [`oumi-sft.yaml`](oumi-sft.yaml) | An [Oumi](https://oumi.ai/docs) config, [`oumi-sft/train.yaml`](oumi-sft/train.yaml), run with `oumi train` by [`oumi-sft/run.sh`](oumi-sft/run.sh), checked out from this repository: SmolLM2 135M Instruct on part of the Alpaca (cleaned) dataset, on CPU |
| [`qlora.yaml`](qlora.yaml) | QLoRA in your own image: [`qlora/qlora.py`](qlora/qlora.py) in an image you build from [`qlora/Dockerfile`](qlora/Dockerfile) and push to your registry, on your data in a bucket: SmolLM2 135M Instruct on one NVIDIA L4 GPU |

## Before you apply

- A profile ([`../../profiles/`](../../profiles/)).
- The `model-training` add-on, with `workspace.storage` set to one of the
  cluster's storage bindings.

## What the script does

The run downloads the base model to `/workspace/model` before it starts.
`hf-trainer` and `qlora` also get the dataset in `/workspace/data`; `oumi-sft`
downloads the dataset its `train.yaml` names from Hugging Face as it trains.
`qlora` saves its adapter with the checkpoints and writes the base model with
the adapter merged in. Each saves checkpoints to `ASTRO_CHECKPOINT_DIR`,
resumes from the latest one there, and writes the final model, in Hugging Face
layout, to `ASTRO_OUTPUT_DIR`.

## Apply

```bash
astroctl app apply -f hf-trainer.yaml --dry-run
astroctl app apply -f hf-trainer.yaml
astroctl app get hf-trainer
```

Docs: [Your own code](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training/your-own-code)
