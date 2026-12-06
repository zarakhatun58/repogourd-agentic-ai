
import asyncio
import json
from pathlib import Path

from app.services.scraper.manager import (
    ScrapeManager,
    ScrapeManagerConfig,
)


# Structured fields extracted from the controlled demo target.
SELECTOR_MAP = {
    "title": ".item-title",
    "description": ".item-description",
    "price": ".price",
    "category": ".category",
    "item_id": ".item-id",
}


async def handle_result(result):
    """Print each completed result while the scraper is running."""

    item = result.url.rsplit("/", 1)[-1]

    if result.status == "success":
        print(
            f"[{result.worker_id}] ✓ "
            f"item/{item:<2} "
            f"{result.http_status} "
            f"{result.latency_ms:.0f}ms"
        )
    else:
        print(
            f"[{result.worker_id}] ✗ "
            f"item/{item:<2} "
            f"{result.status} "
            f"{result.error}"
        )


async def main():
    # Controlled, authorized local targets.
    urls = [
        f"http://127.0.0.1:8100/item/{i}"
        for i in range(1, 31)
    ]

    # Bounded concurrency and reliability controls.
    config = ScrapeManagerConfig(
        worker_count=3,
        max_retries=1,
        retry_delay_ms=250,
        navigation_timeout_ms=15000,
        headless=False,
    )

    print()
    print("=" * 70)
    print("CAREERPILOT AI — SCRAPING ENGINE DEMO")
    print("=" * 70)
    print()
    print("Target:       Controlled authorized test site")
    print(f"Workers:      {config.worker_count}")
    print(f"Targets:      {len(urls)}")
    print(f"Retries:      {config.max_retries}")
    print("Browser:      Chromium")
    print(f"Headless:     {config.headless}")
    print()

    manager = ScrapeManager(
        config=config,
        selector_map=SELECTOR_MAP,
        on_result=handle_result,
    )

    print("Starting concurrent scraping...")
    print()

    run = await manager.run(
        urls,
        run_id="loom-demo",
    )

    metrics = manager.metrics.snapshot()

    # ---------------------------------------------------------
    # Pretty terminal summary
    # ---------------------------------------------------------

    print()
    print("=" * 70)
    print("SCRAPE COMPLETE")
    print("=" * 70)

    print()
    print("┌─ RUN SUMMARY " + "─" * 55 + "┐")
    print(f"│ Run ID:          {run.run_id:<42}│")
    print(f"│ Status:          {run.status:<42}│")
    print(f"│ Targets:         {len(urls):<42}│")
    print(f"│ Processed:       {metrics['processed_count']:<42}│")
    print(f"│ Successful:      {metrics['success_count']:<42}│")
    print(f"│ Failed:          {metrics['failed_count']:<42}│")
    print(f"│ Blocked:         {metrics['blocked_count']:<42}│")
    print(f"│ Retries:         {metrics['retry_count']:<42}│")
    print(f"│ Timeouts:        {metrics['timeout_count']:<42}│")
    print("└" + "─" * 68 + "┘")

    print()
    print("┌─ PERFORMANCE " + "─" * 52 + "┐")
    print(
        f"│ Throughput:      {metrics['records_per_second']:.2f} records/sec"
        + " " * 19
        + "│"
    )
    print(
        f"│ Average latency: {metrics['average_latency_ms']:.2f} ms"
        + " " * 20
        + "│"
    )
    print(
        f"│ P50 latency:     {metrics['p50_latency_ms']:.2f} ms"
        + " " * 20
        + "│"
    )
    print(
        f"│ P95 latency:     {metrics['p95_latency_ms']:.2f} ms"
        + " " * 20
        + "│"
    )
    print(
        f"│ P99 latency:     {metrics['p99_latency_ms']:.2f} ms"
        + " " * 20
        + "│"
    )
    print(
        f"│ Elapsed:         {metrics['elapsed_seconds']:.3f} sec"
        + " " * 20
        + "│"
    )
    print("└" + "─" * 68 + "┘")

    # ---------------------------------------------------------
    # Structured JSON output
    # ---------------------------------------------------------

    output = {
        "run_id": run.run_id,
        "status": run.status,
        "target_count": len(run.targets),
        "result_count": len(run.results),
        "metrics": metrics,
        "results": [
            {
                "url": result.url,
                "status": result.status,
                "http_status": result.http_status,
                "worker_id": result.worker_id,
                "latency_ms": result.latency_ms,
                "data": result.data,
                "error": result.error,
            }
            for result in run.results
        ],
    }

    output_path = Path("scrape_demo_results.json")

    output_path.write_text(
        json.dumps(output, indent=2, default=str),
        encoding="utf-8",
    )

    # ---------------------------------------------------------
    # Attractive JSON preview in terminal
    # ---------------------------------------------------------

    print()
    print("=" * 70)
    print("STRUCTURED JSON OUTPUT")
    print("=" * 70)
    print()

    # Show a small preview so the terminal stays readable.
    preview = {
    "run_id": output["run_id"],
    "status": output["status"],
    "target_count": output["target_count"],
    "result_count": output["result_count"],
    "metrics": {
        "processed": metrics["processed_count"],
        "successful": metrics["success_count"],
        "failed": metrics["failed_count"],
        "blocked": metrics["blocked_count"],
        "retries": metrics["retry_count"],
        "throughput_records_per_sec": metrics["records_per_second"],
        "p50_latency_ms": metrics["p50_latency_ms"],
        "p95_latency_ms": metrics["p95_latency_ms"],
        "p99_latency_ms": metrics["p99_latency_ms"],
        "elapsed_seconds": metrics["elapsed_seconds"],
    },
    "sample_result": {
        "url": output["results"][0]["url"],
        "status": output["results"][0]["status"],
        "http_status": output["results"][0]["http_status"],
        "worker_id": output["results"][0]["worker_id"],
        "latency_ms": output["results"][0]["latency_ms"],
        "data": {
            "title": output["results"][0]["data"].get("title"),
            "price": output["results"][0]["data"].get("price"),
            "category": output["results"][0]["data"].get("category"),
            "item_id": output["results"][0]["data"].get("item_id"),
        },
    },
    "total_results": len(output["results"]),
}

    print(json.dumps(preview, indent=2, default=str))

    print()
    print(
    f"Preview: 1 representative record shown | "
    f"Complete dataset: {len(output['results'])} records"
        )

    print()
    print("=" * 70)
    print("JSON FILE SAVED")
    print("=" * 70)
    print()
    print(f"Path: {output_path.resolve()}")
    print(f"Records: {len(output['results'])}")
    print()

    print("=" * 70)
    print("DEMO FINISHED")
    print("=" * 70)
    print()


if __name__ == "__main__":
    asyncio.run(main())

