import base64
import os
import sys
from datetime import datetime

import typer
from rich.console import Console
from rich.panel import Panel

from src.cli.agent_utils import resolve_agent_name

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(CURRENT_DIR))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from src.cli.local_backend import DesktopLocalBackend
from src.common.messages import AppRequestMessage, Message

if sys.stdin and hasattr(sys.stdin, "reconfigure"):
    sys.stdin.reconfigure(encoding="utf-8", errors="ignore")
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="ignore")

app = typer.Typer(no_args_is_help=True)
console = Console()
backend = None

LOGO = r"""
 _____  _    ____ ___        _    ____ _____ _   _ _____ ____         ____ _   _    _  _____
|_   _|/ \  / ___|_ _|      / \  / ___| ____| \ | |_   _/ ___|       / ___| | | |  / \|_   _|
  | | / _ \ \___ \| |_____ / _ \| |  _|  _| |  \| | | | \___ \ _____| |   | |_| | / _ \ | |
  | |/ ___ \ ___) | |_____/ ___ \ |_| | |___| |\  | | |  ___) |_____| |___|  _  |/ ___ \| |
  |_/_/   \_\____/___|   /_/   \_\____|_____|_| \_| |_| |____/       \____|_| |_/_/   \_\_|
"""

stop = False


def get_backend() -> DesktopLocalBackend:
    global backend
    if backend is None:
        backend = DesktopLocalBackend()
    return backend


def show_logo():
    console.print(Panel.fit(LOGO, title="[bold blue]Text Chat CLI[/bold blue]", border_style="bright_blue"))


def interact_chat(text: str, image: bytes = None, user_id: str = "111111", agent_name: str = "simple_agent"):
    req = AppRequestMessage(
        user_id=user_id,
        session_id="test_session",
        response_type="text",
        agent_name=agent_name,
        agent_args={"kb_id": f"kb_{user_id}"},
        message=Message(
            text=text or None,
            image=base64.b64encode(image).decode("utf-8") if image else None,
        ),
        history=[],
    )

    try:
        console.print(f"[cyan][{datetime.now()}]Sending request to local app...[/cyan]")
        console.print(f"[bold green][{datetime.now()}]AI:[/bold green]", end="")
        first_chunk = True

        for app_resp in get_backend().stream_interactive_chat(req):
            if stop:
                console.print(f"[yellow][{datetime.now()}]Stop signal detected, interrupting output.[/yellow]")
                break

            chunk = app_resp.chunk_message
            if chunk.chunk_type != "final_chunk" or chunk.data_type != "text" or not chunk.content:
                continue
            if app_resp.agent_name == "asr":
                continue

            if first_chunk:
                first_chunk = False
                console.print(f"[cyan][{datetime.now()}]Receiving AI response...[/cyan]")
            console.print(str(chunk.content).replace("\\n", "\n"), end="")

        console.print("")
    except Exception as exc:
        console.print(f"[bold red]Request failed: {exc}[/bold red]")


@app.command()
def test():
    """Test whether the integrated local backend is available."""
    show_logo()
    console.print("[bold green]Testing local backend...[/bold green]")
    try:
        resp = get_backend().get_agents("111111")
        if resp.get("result_code") == 0:
            console.print("[bold green]Local backend is available.[/bold green]")
        else:
            console.print(f"[bold red]Local backend test failed: {resp}[/bold red]")
    except Exception as exc:
        console.print(f"[bold red]Local backend test failed: {exc}[/bold red]")


@app.command()
def chat(
    user_id: str = "111111",
    agent_name: str | None = typer.Option(None, "--agent", "-a", help="Agent name. If omitted, choose interactively."),
):
    """Interactive text chat."""
    global stop
    show_logo()
    agent_name = resolve_agent_name(console=console, backend=get_backend(), user_id=user_id, agent_name=agent_name)
    console.print(f"[bold cyan]Current agent: {agent_name}[/bold cyan]")
    console.print(Panel("Press [bold cyan]t[/bold cyan] to interrupt output, [bold cyan]q[/bold cyan] to quit.", style="bold cyan"))
    while True:
        prompt = console.input(f"[bold blue][{datetime.now()}]You[/bold blue] ")
        if prompt.lower() == "q":
            stop = True
            console.print(f"[yellow][{datetime.now()}]Exit text chat.[/yellow]")
            break
        if prompt.strip() == "t":
            stop = True
            console.print(f"[yellow][{datetime.now()}]Interrupt output.[/yellow]")
            continue

        stop = False
        interact_chat(text=prompt, user_id=user_id, agent_name=agent_name)


if __name__ == "__main__":
    show_logo()
    app(prog_name="text_chat_cli")
