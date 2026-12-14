# Training applications

A training application runs one training job on your cluster and saves the
model it trains. Each run is a version of the application.

Start with a recipe: a training program the cluster offers, so you write no
code. Name the recipe, a base model and a dataset; the recipe sizes the run
for the model.

| File | Trains | Docs |
|---|---|---|
| [`sft.yaml`](sft.yaml) | A built-in recipe, `astro-sft`: SmolLM2 135M Instruct on the recipe's sample dataset of everyday conversations, every weight, on CPU. Saves a full model | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training/recipes) |
| [`sft-lora.yaml`](sft-lora.yaml) | The LoRA recipe, `astro-sft-lora`: the same run, training a small adapter instead. Saves the adapter | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training/recipes) |
| [`hf-trainer.yaml`](hf-trainer.yaml) | Your own Hugging Face Trainer script, [`hf-trainer/train.py`](hf-trainer/train.py), checked out from this repository: SmolLM2 135M Instruct on part of the Alpaca (cleaned) dataset, on CPU | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training/your-own-code) |
| [`oumi-sft.yaml`](oumi-sft.yaml) | An [Oumi](https://oumi.ai/docs) config, [`oumi-sft/train.yaml`](oumi-sft/train.yaml), run with `oumi train` by [`oumi-sft/run.sh`](oumi-sft/run.sh), checked out from this repository: SmolLM2 135M Instruct on part of the Alpaca (cleaned) dataset, on CPU | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training/your-own-code) |
| [`qlora.yaml`](qlora.yaml) | QLoRA in your own image: [`qlora/qlora.py`](qlora/qlora.py) in an image you build from [`qlora/Dockerfile`](qlora/Dockerfile) and push to your registry, on your data in a bucket: SmolLM2 135M Instruct on one NVIDIA L4 GPU | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training/your-own-code) |

To serve what a run saved, see
[`../model/from-training-run.yaml`](../model/from-training-run.yaml) for a
full model and
[`../model/from-training-run-adapter.yaml`](../model/from-training-run-adapter.yaml)
for an adapter on its base model.

## Before you apply

- A profile ([`../../profiles/`](../../profiles/)).
- The `model-training` add-on, with `workspace.storage` set to one of the
  cluster's storage bindings ([`../../add-ons/model-training.yaml`](../../add-ons/model-training.yaml)).
- To serve a run's model: the add-on publishes models to a bucket, or its
  `workspace.storage` is a `Shared` binding, set before the application's
  first run, since an application keeps the workspace it got first. The dry
  run warns when neither is true.
- The built-in recipes run on x86-64 (`amd64`) nodes.

## What your own code does

The run downloads the base model to `/workspace/model` before it starts.
`hf-trainer` and `qlora` also get the dataset in `/workspace/data`; `oumi-sft`
downloads the dataset its `train.yaml` names from Hugging Face as it trains.
`qlora` saves its adapter with the checkpoints and writes the base model with
the adapter merged in. Each saves checkpoints to `ASTRO_CHECKPOINT_DIR`,
resumes from the latest one there, and writes the final model, in Hugging Face
layout, to `ASTRO_OUTPUT_DIR`.

## Apply

```bash
astroctl infra k8s training-recipes <YOUR_CLUSTER_NAME>   # the recipes the cluster offers
astroctl app apply -f sft.yaml --dry-run                  # says the resources the run takes
astroctl app apply -f sft.yaml
astroctl app get chat-sft
```

In the console: Workloads > Training, then **Deploy training application**.

Docs: [Train a model](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training),
[Recipes](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training/recipes),
[Your own code](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training/your-own-code),
[Serve a trained model](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training/serving),
[Model Training add-on](https://astropulse.io/docs/latest/platform/cluster-pipeline/add-ons/model-training)
