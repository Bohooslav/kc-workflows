# kc-workflows

Mistral Workflows worker that extracts generalized, curriculum-independent
knowledge components (KCs) from assessment items with a fresh-context model
call.

## Workflow

`kc-extraction` takes four inputs and returns the raw KC list text:

| Input | Type | Default | Description |
| --- | --- | --- | --- |
| `prompt` | string | required | Instructions the model must follow to extract KCs. |
| `items` | list of strings | required | Assessment items as text, one per item. |
| `model` | string | `mistral-large-latest` | Model used for the generation. |
| `temperature` | number | `0` | Sampling temperature. |

The prompt and items are both inputs, so the workflow is subject-agnostic: no
curriculum, dataset, or prompt is hard-coded in the worker.

## Run

```bash
curl -X POST https://api.mistral.ai/v1/workflows/kc-extraction/execute \
  -H "Authorization: Bearer $MISTRAL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"input": {"prompt": "...", "items": ["..."]}}'
```

## Deploy

Managed deployment built from this repository:

- Build directory: repository root
- Dockerfile: `deploy/docker/Dockerfile.worker`
- Container command starts the worker: `python -m worker.entrypoints.worker`

The deployed worker authenticates with the service-account token the platform
mounts; no API key lives in the repository.
