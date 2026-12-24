from typing import List, Optional

import typer
from rich.console import Console
from rich.table import Table

from src.cli.local_backend import DesktopLocalBackend


def fetch_agent_names(backend: DesktopLocalBackend, user_id: str) -> List[str]:
    response = backend.get_agents(user_id)
    if response.get("result_code") != 0:
        raise typer.Exit(code=1)

    agents = response.get("agents") or {}
    return sorted(agents.keys())


def resolve_agent_name(
    *,
    console: Console,
    backend: DesktopLocalBackend,
    user_id: str,
    agent_name: Optional[str],
) -> str:
    if agent_name:
        return agent_name

    agent_names = fetch_agent_names(backend, user_id)
    if not agent_names:
        console.print("[bold red]No available agents found.[/bold red]")
        raise typer.Exit(code=1)

    if len(agent_names) == 1:
        selected_agent = agent_names[0]
        console.print(f"[bold cyan]Using the only available agent: {selected_agent}[/bold cyan]")
        return selected_agent

    table = Table(title="Available Agents")
    table.add_column("#", style="cyan", justify="right")
    table.add_column("Agent", style="green")
    for index, name in enumerate(agent_names, start=1):
        table.add_row(str(index), name)
    console.print(table)

    while True:
        raw_value = console.input("[bold cyan]Select agent by number or name[/bold cyan] ").strip()
        if raw_value in agent_names:
            return raw_value
        if raw_value.isdigit():
            agent_index = int(raw_value) - 1
            if 0 <= agent_index < len(agent_names):
                return agent_names[agent_index]
        console.print("[bold red]Invalid agent selection. Try again.[/bold red]")
