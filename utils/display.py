from rich import box
from rich.align import Align
from rich.columns import Columns
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from config.settings import CRITERIA

console = Console()


def _winner_label(winner: str):
    labels = {
        "groq": "[groq]Groq[/groq]",
        "deepseek": "[openrouter]OpenRouter[/openrouter]",
        "tie": "[muted]Tie[/muted]",
    }
    return labels.get(winner, winner.upper())


def _score_winner(groq_score: int, deepseek_score: int):
    if groq_score > deepseek_score:
        return "[groq]Groq[/groq]"
    if deepseek_score > groq_score:
        return "[openrouter]OpenRouter[/openrouter]"
    return "[muted]Tie[/muted]"


def _preview(text: str, limit: int = 550):
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + "\n\n[muted]... truncated ...[/muted]"


def print_header(text: str):
    title = Text(text, style="bold white")
    console.print()
    console.print(
        Panel(
            Align.center(title),
            border_style="cyan",
            box=box.HEAVY,
            padding=(0, 2),
        )
    )


def print_dashboard():
    menu = Table.grid(padding=(0, 2))
    menu.add_column(style="bold cyan", justify="center", width=8)
    menu.add_column(style="white")
    menu.add_row("1", "Evaluate single question")
    menu.add_row("2", "Evaluate multiple questions")
    menu.add_row("3", "View recent evaluations")
    menu.add_row("4", "View winner stats")
    menu.add_row("5", "Exit")

    console.print()
    console.print(
        Panel(
            menu,
            title="[bold white]LLM Evaluation Dashboard[/bold white]",
            subtitle="[muted]Compare Groq vs OpenRouter[/muted]",
            border_style="bright_blue",
            box=box.DOUBLE,
            padding=(1, 2),
        )
    )


def print_question(question: str):
    console.print(
        Panel(
            question,
            title="[bold white]Question[/bold white]",
            border_style="magenta",
            box=box.ROUNDED,
            padding=(1, 2),
        )
    )


def print_answers(groq_answer: str, deepseek_answer: str):
    groq_panel = Panel(
        _preview(groq_answer),
        title="[bold orange3]Groq[/bold orange3]",
        border_style="orange3",
        box=box.ROUNDED,
        padding=(1, 2),
    )
    openrouter_panel = Panel(
        _preview(deepseek_answer),
        title="[bold deep_sky_blue1]OpenRouter[/bold deep_sky_blue1]",
        border_style="deep_sky_blue1",
        box=box.ROUNDED,
        padding=(1, 2),
    )

    console.print()
    console.print(
        Panel(
            Columns([groq_panel, openrouter_panel], equal=True, expand=True),
            title="[bold white]Model Answers[/bold white]",
            border_style="cyan",
            box=box.HEAVY_EDGE,
        )
    )


def print_scores_table(processed: dict):
    table = Table(
        title="Score Breakdown",
        box=box.SIMPLE_HEAVY,
        border_style="cyan",
        header_style="bold white",
        title_style="bold white",
        expand=True,
    )
    table.add_column("Criteria", style="bold")
    table.add_column("Groq", justify="center", style="orange3")
    table.add_column("OpenRouter", justify="center", style="deep_sky_blue1")
    table.add_column("Winner", justify="center")

    for criterion in CRITERIA:
        groq_score = processed["breakdown"][criterion]["groq"]
        deepseek_score = processed["breakdown"][criterion]["deepseek"]
        table.add_row(
            criterion.capitalize(),
            f"{groq_score}/5",
            f"{deepseek_score}/5",
            _score_winner(groq_score, deepseek_score),
        )

    table.add_section()
    table.add_row(
        "Total",
        f"{processed['groq']['total']}/20",
        f"{processed['deepseek']['total']}/20",
        _winner_label(processed["winner"]),
        style="bold",
    )
    table.add_row(
        "Percentage",
        f"{processed['groq']['percentage']}%",
        f"{processed['deepseek']['percentage']}%",
        "",
        style="bold",
    )

    console.print()
    console.print(table)


def print_winner(processed: dict):
    winner = processed["winner"]
    reason = processed["winner_reason"] or "No reason provided."
    style = "orange3" if winner == "groq" else "deep_sky_blue1" if winner == "deepseek" else "grey62"
    label = "Groq Wins" if winner == "groq" else "OpenRouter Wins" if winner == "deepseek" else "It Is a Tie"

    console.print()
    console.print(
        Panel(
            f"[bold]{label}[/bold]\n\n{reason}",
            title="[bold white]Winner[/bold white]",
            border_style=style,
            box=box.DOUBLE_EDGE,
            padding=(1, 2),
        )
    )


def print_explanations(processed: dict):
    groq_panel = Panel(
        processed["groq"]["explanation"] or "No explanation provided.",
        title="[bold orange3]Groq Judge Note[/bold orange3]",
        border_style="orange3",
        box=box.ROUNDED,
        padding=(1, 2),
    )
    deepseek_panel = Panel(
        processed["deepseek"]["explanation"] or "No explanation provided.",
        title="[bold deep_sky_blue1]OpenRouter Judge Note[/bold deep_sky_blue1]",
        border_style="deep_sky_blue1",
        box=box.ROUNDED,
        padding=(1, 2),
    )

    console.print()
    console.print(Columns([groq_panel, deepseek_panel], equal=True, expand=True))


def print_full_result(result: dict):
    print_question(result["question"])
    print_answers(result["groq_answer"], result["deepseek_answer"])
    print_scores_table(result["scores"])
    print_explanations(result["scores"])
    print_winner(result["scores"])


def print_batch_summary(summary: dict):
    table = Table(
        title="Batch Summary",
        box=box.SIMPLE_HEAVY,
        border_style="cyan",
        expand=True,
    )
    table.add_column("Metric", style="bold")
    table.add_column("Value", justify="right")
    table.add_row("Total Questions", str(summary["total_questions"]))
    table.add_row("Groq Wins", f"[groq]{summary['groq_wins']}[/groq]")
    table.add_row("OpenRouter Wins", f"[openrouter]{summary['deepseek_wins']}[/openrouter]")
    table.add_row("Ties", str(summary["ties"]))
    table.add_row("Groq Avg Score", f"{summary['groq_avg_score']}%")
    table.add_row("OpenRouter Avg Score", f"{summary['deepseek_avg_score']}%")
    table.add_row("Overall Winner", _winner_label(summary["overall_winner"]))
    console.print()
    console.print(table)


def print_recent_table(results: list):
    table = Table(
        title="Recent Evaluations",
        box=box.SIMPLE_HEAVY,
        border_style="cyan",
        expand=True,
    )
    table.add_column("#", justify="right", style="bold")
    table.add_column("Question", overflow="fold")
    table.add_column("Winner", justify="center")
    table.add_column("Groq", justify="right", style="orange3")
    table.add_column("OpenRouter", justify="right", style="deep_sky_blue1")
    table.add_column("Time", justify="center", style="grey70")

    for i, result in enumerate(results, 1):
        table.add_row(
            str(i),
            result["question"],
            _winner_label(result["winner"]),
            f"{result['scores']['groq']['percentage']}%",
            f"{result['scores']['deepseek']['percentage']}%",
            result["timestamp"],
        )

    console.print()
    console.print(table)


def print_stats_summary(total: int, stats: dict):
    leader = "groq" if stats["groq_wins"] > stats["deepseek_wins"] else "deepseek" if stats["deepseek_wins"] > stats["groq_wins"] else "tie"

    summary = Table.grid(expand=True)
    summary.add_column(justify="center")
    summary.add_column(justify="center")
    summary.add_column(justify="center")
    summary.add_row(
        Panel(f"[bold]{total}[/bold]\nTotal Evaluations", border_style="cyan", box=box.ROUNDED),
        Panel(f"[bold orange3]{stats['groq_wins']}[/bold orange3]\nGroq Wins", border_style="orange3", box=box.ROUNDED),
        Panel(f"[bold deep_sky_blue1]{stats['deepseek_wins']}[/bold deep_sky_blue1]\nOpenRouter Wins", border_style="deep_sky_blue1", box=box.ROUNDED),
    )

    console.print()
    console.print(summary)
    console.print(
        Panel(
            f"[bold]Overall Leader:[/bold] {_winner_label(leader)}\n[muted]Ties:[/muted] {stats['ties']}",
            border_style="cyan",
            box=box.HEAVY,
            padding=(1, 2),
        )
    )


def print_notice(message: str, style: str = "cyan"):
    console.print(Panel(message, border_style=style, box=box.ROUNDED, padding=(0, 1)))
