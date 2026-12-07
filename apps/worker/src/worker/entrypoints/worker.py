"""Worker entrypoint: discovers all workflows in the package and runs the worker.

The managed deployment runs the image as-is, so the container command starts
this module: ``python -m worker.entrypoints.worker``.
"""

import asyncio

import mistralai.workflows as workflows


async def main() -> None:
    workflow_classes = workflows.discover_all_workflows_in_package("worker.workflows")
    await workflows.run_worker(workflow_classes)


if __name__ == "__main__":
    asyncio.run(main())
