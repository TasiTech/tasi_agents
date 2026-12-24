import os
import sys

import typer

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(CURRENT_DIR))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from src.cli.logging_utils import configure_cli_logging

configure_cli_logging()

from src.cli import doc_cli, kb_cli, text_chat_cli
from src.cli.local_backend import DesktopLocalBackend

app = typer.Typer(
    no_args_is_help=True,
    help="TASI Agents unified CLI. Use subcommands to access text chat, document, and knowledge-base features.",
)


@app.command()
def health():
    """Check whether the local integrated CLI backend is available."""
    backend = DesktopLocalBackend()
    result = backend.get_agents("111111")
    if result.get("result_code") != 0:
        raise typer.Exit(code=1)
    typer.echo("ok")


app.add_typer(text_chat_cli.app, name="text", help="Text chat commands.")
app.add_typer(doc_cli.app, name="doc", help="Document management commands.")
app.add_typer(kb_cli.app, name="kb", help="Knowledge-base commands.")


if __name__ == "__main__":
    app(prog_name="tasi_cli")
