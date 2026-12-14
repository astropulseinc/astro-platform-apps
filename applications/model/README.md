# Model applications

A model application serves a model from Hugging Face (`hf://`), object storage
or a volume behind an OpenAI-compatible API. AstroPulse picks the serving
runtime, checks the cluster can hold the model, and scales its replicas.

| File | Deploys | Docs |
|---|---|---|
| [`cpu-small.yaml`](cpu-small.yaml) | Qwen2.5 0.5B Instruct on CPU, inside the cluster: the simplest model | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model) |
| [`pinned-revision.yaml`](pinned-revision.yaml) | The same model pinned to one Hugging Face commit | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/hugging-face#pin-a-revision) |
| [`from-bucket.yaml`](from-bucket.yaml) | A model from your own bucket, on CPU | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/private-artifacts) |
| [`from-training-run.yaml`](from-training-run.yaml) | The full model a training run saved ([`../training/sft.yaml`](../training/sft.yaml)), on CPU | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training/serving) |
| [`from-training-run-adapter.yaml`](from-training-run-adapter.yaml) | The LoRA adapter a training run saved ([`../training/sft-lora.yaml`](../training/sft-lora.yaml)), on the base model it trained from | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training/serving#serve-an-adapter-on-its-base-model) |
| [`adapters.yaml`](adapters.yaml) | Two LoRA adapters from your bucket beside one base model, each under its own model name | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model#settings) |
| [`sklearn.yaml`](sklearn.yaml) | A scikit-learn model from your bucket on the Open Inference Protocol (V2), scaled on CPU use; other predictive formats work the same way | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/sizing-and-scaling#runtimes) |
| [`serving-limits.yaml`](serving-limits.yaml) | Context length, KV cache and concurrent requests per replica, on CPU | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/sizing-and-scaling#context-length) |
| [`gpu.yaml`](gpu.yaml) | Qwen3 8B on an NVIDIA L4 per replica, 1 to 4 replicas on waiting requests | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/sizing-and-scaling#scaling) |
| [`multi-gpu.yaml`](multi-gpu.yaml) | Qwen3 32B split across 4 L4 GPUs of one node (tensor parallel) | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/sizing-and-scaling#very-large-models) |
| [`spot.yaml`](spot.yaml) | Qwen3 8B on Spot GPUs, two replicas | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/sizing-and-scaling#sizing-a-replica) |
| [`vision.yaml`](vision.yaml) | Qwen2.5 VL 3B, a vision model taking up to 4 images per request | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/sizing-and-scaling#images-video-and-audio) |
| [`cached.yaml`](cached.yaml) | Qwen3 8B with its weights cached on the node's disk | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/download-cost#what-the-weight-cache-does-and-doesnt) |
| [`streamed.yaml`](streamed.yaml) | Qwen3 32B streamed from your bucket straight into GPU memory | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/download-cost) |
| [`queued.yaml`](queued.yaml) | Qwen3 8B taking its GPU through a workload queue | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/sizing-and-scaling#queueing) |
| [`api-keys-endpoint.yaml`](api-keys-endpoint.yaml) | Qwen3 8B at `https://qwen-chat.example.com`, callable with an API key | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/exposing) |
| [`jwt-endpoint.yaml`](jwt-endpoint.yaml) | Qwen3 8B at `https://chat.example.com`, callable with a JWT from your identity provider | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/exposing) |
| [`private-endpoint.yaml`](private-endpoint.yaml) | Qwen2.5 0.5B Instruct at `https://qwen-private.example.com`, reachable only from your network | [Guide](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/exposing#a-private-endpoint) |

## Before you apply

`gpu.yaml`, `api-keys-endpoint.yaml` and `jwt-endpoint.yaml` all deploy
`qwen-chat`: applying one updates the model the previous one deployed.

| Needed for | What |
|---|---|
| every file | A profile ([`../../profiles/`](../../profiles/)); the `cert-manager` and `model-serving` add-ons |
| GPU files (`gpu`, `multi-gpu`, `spot`, `vision`, `cached`, `streamed`, the endpoints, `queued`) | GPU capacity: a GPU node group ([`../../clusters/aws/eks/gpu-node-group.yaml`](../../clusters/aws/eks/gpu-node-group.yaml)) or the Node Autoscaling GPU pool ([`../../add-ons/karpenter-gpu-pool.yaml`](../../add-ons/karpenter-gpu-pool.yaml)) |
| scaling on waiting requests | The `cost-visibility` and `workload-autoscaling` add-ons |
| endpoints | Your domain verified (Integrations > Domains); the `gateway` add-on and cert-manager with a DNS solver ([`../../add-ons/cert-manager-letsencrypt-dns.yaml`](../../add-ons/cert-manager-letsencrypt-dns.yaml)); the access policy ([`../../access-policies/`](../../access-policies/)) |
| `from-training-run*.yaml` | The training run succeeded; the `model-training` add-on publishes models to a bucket the `model-serving` add-on can read, or keeps workspaces on `Shared` storage ([`../../add-ons/model-training.yaml`](../../add-ons/model-training.yaml)) |
| `from-bucket.yaml`, `adapters.yaml`, `sklearn.yaml`, `streamed.yaml` | The bucket folder under the `model-serving` add-on's `buckets` ([`../../add-ons/model-serving.yaml`](../../add-ons/model-serving.yaml)) |
| `cached.yaml` | The `model-serving` add-on's `modelCache` on the GPU nodes, on a cluster AstroPulse created |
| `spot.yaml` | GPU capacity that buys Spot, such as the Node Autoscaling GPU pool with `Spot` in `gpuCapacityTypes`, on a cluster AstroPulse created |
| `multi-gpu.yaml`, `streamed.yaml` | Nodes with 4 L4 GPUs each, such as the Node Autoscaling GPU pool with `gpuLimit` at least 4 |
| `queued.yaml` | The `workload-queueing` add-on with an `inference` queue ([`../../add-ons/workload-queueing.yaml`](../../add-ons/workload-queueing.yaml)) |
| gated models | Hugging Face connected once for your organization: `echo "$HF_TOKEN" | astroctl integrations huggingface connect --token-stdin` or Integrations > Hugging Face |

## Not a model application

- Scaling to zero: a model runs at least one replica.
- A model larger than one node, canary traffic or your own serving runtime:
  apply a KServe `InferenceService` through the YAML source
  ([`../yaml/`](../yaml/)). See
  [Very large models](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model/sizing-and-scaling#very-large-models).

## Apply

```bash
astroctl app apply -f cpu-small.yaml --dry-run   # says where it would run and on which runtime
astroctl app apply -f cpu-small.yaml
astroctl app get qwen-small
```

Call an endpoint with the key or token its policy accepts:

```bash
curl https://qwen-chat.example.com/v1/models -H "Authorization: Bearer <YOUR_API_KEY>"
```

In the console: Workloads > Models, then **Deploy model**.

Docs: [Model source](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/model),
[Serve a trained model](https://astropulse.io/docs/latest/platform/application-pipeline/application-resource/source/training/serving)
