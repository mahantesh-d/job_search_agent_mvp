
import typer
from rich.console import Console
from rich.table import Table

from app.orchestrator import run_pipeline, run_discovery
from app.sources import csv_jobs
from app.storage import list_jobs


app = typer.Typer()
console = Console()


@app.command()
def ingest(path: str):
    """Run the pipeline against a CSV file."""
    result = run_pipeline(path)

    console.print(
        f"[green]Discovered {result['discovered']} jobs; "
        f"processed {result['processed']}.[/green]"
    )


@app.command()
def run():
    """Score all jobs in the sample input file."""
    result = run_pipeline("data/sample_jobs.csv")

    console.print(f"[green]Pipeline complete: {result}[/green]")


@app.command()
def discover():
    """Discover jobs from configured Greenhouse and Lever sources."""
    result = run_discovery()

    console.print(
        f"[green]Discovery complete: "
        f"{result['discovered']} discovered, "
        f"{result['processed']} recommended, "
        f"{result['rejected']} rejected.[/green]"
    )

    console.print(
        f"Priority: {result['priority']} | "
        f"Strong Match: {result['strong_match']} | "
        f"Manual Review: {result['manual_review']} | "
        f"Needs eligibility verification: "
        f"{result['needs_verification']}"
    )


@app.command()
def report(
    min_score: float = 40,
    all: bool = typer.Option(
        False,
        "--all",
        help="Include historical jobs from previous runs."
    )
):
    """Show ranked jobs from the latest discovery run."""
    table = Table(
        title=(
            f"Ranked Jobs (score >= {min_score}; "
            f"{'all records' if all else 'latest discovery'})"
        )
    )

    for col in [
        "Score",
        "Title",
        "Company",
        "Location",
        "Salary LPA",
        "Apply URL"
    ]:
        table.add_column(col)

    jobs = list_jobs(
        min_score=min_score,
        latest_only=not all
    )

    for title, company, location, remote, salary, score, reasons, url in jobs:
        table.add_row(
            str(round(score, 1)),
            title,
            company,
            location,
            str(salary if salary is not None else "Unknown"),
            url
        )

    if not jobs:
        console.print("[yellow]No jobs found for this report.[/yellow]")
    else:
        console.print(table)


if __name__ == "__main__":
    app()
