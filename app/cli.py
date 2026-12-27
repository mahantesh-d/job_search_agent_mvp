import typer
from rich.console import Console
from rich.table import Table
from app.orchestrator import run_pipeline, run_discovery
from app.sources import csv_jobs
from app.storage import list_jobs
from app.scoring import load_profile, score_job


app = typer.Typer()
console = Console()

@app.command()
def ingest(path: str):
    """Run the pipeline against a CSV file."""
    result = run_pipeline(path)
    console.print(f"[green]Discovered {result['discovered']} jobs; processed {result['processed']}.[/green]")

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
        f"{result['processed']} processed, "
        f"{result['rejected']} rejected.[/green]"
    )  

@app.command()
def report(min_score: float = 40):
    """Show ranked jobs."""
    table = Table(title=f"Ranked Jobs (score >= {min_score})")
    for col in ["Score", "Title", "Company", "Location", "Salary LPA", "Apply URL"]:
        table.add_column(col)
    for title, company, location, remote, salary, score, reasons, url in list_jobs(min_score):
        table.add_row(str(round(score,1)), title, company, location, str(salary or "Unknown"), url)
    console.print(table)

if __name__ == "__main__":
    app()
