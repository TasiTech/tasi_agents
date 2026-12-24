import json
import os
import sys
from typing import List

import typer
from rich.console import Console
from rich.panel import Panel

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(CURRENT_DIR))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from src.cli.local_backend import DesktopLocalBackend

app = typer.Typer(no_args_is_help=True)
console = Console()
backend = None

LOGO = r"""
 _____  _    ____ ___        _    ____ _____ _   _ _____ ____
|_   _|/ \  / ___|_ _|      / \  / ___| ____| \ | |_   _/ ___|
  | | / _ \ \___ \| |_____ / _ \| |  _|  _| |  \| | | | \___ \
  | |/ ___ \ ___) | |_____/ ___ \ |_| | |___| |\  | | |  ___) |
  |_/_/   \_\____/___|   /_/   \_\____|_____|_| \_| |_| |____/
"""


def get_backend() -> DesktopLocalBackend:
    global backend
    if backend is None:
        backend = DesktopLocalBackend()
    return backend


def show_logo():
    console.print(Panel.fit(LOGO, title="[bold blue]Document CLI[/bold blue]", border_style="bright_blue"))


@app.command()
def upload_doc(user_id: str, file_paths: List[str]):
    """Upload documents."""
    show_logo()
    console.print(f"Uploading documents to user_id {user_id} ...")
    resp_obj = get_backend().upload_docs(user_id, file_paths)
    if resp_obj.get("result_code") != 0:
        console.print(f"[bold red]Failed to upload documents: {resp_obj}[/bold red]")
        return
    console.print(f"Uploaded document IDs: {resp_obj.get('doc_ids', [])}")


@app.command()
def doc_list(user_id: str):
    """List documents."""
    show_logo()
    resp_obj = get_backend().list_docs(user_id)
    if resp_obj.get("result_code") != 0:
        console.print(f"[red]Response content: {resp_obj}[/red]")
        return
    console.print(f"[bold cyan]Response content: {json.dumps(resp_obj, indent=2, ensure_ascii=False)}[/bold cyan]")


@app.command()
def delete_doc(user_id: str, doc_id: str):
    """Delete one document."""
    show_logo()
    resp_obj = get_backend().delete_doc(user_id, doc_id)
    if resp_obj.get("result_code") != 0:
        console.print(f"[red]Response content: {resp_obj}[/red]")
        return
    console.print(f"[bold cyan]Response content: {json.dumps(resp_obj, indent=2, ensure_ascii=False)}[/bold cyan]")


@app.command()
def doc_info(user_id: str, doc_id: str):
    """Show document info."""
    show_logo()
    console.print(f"Fetching document info for user_id {user_id} and doc_id {doc_id}")
    docs_resp = get_backend().list_docs(user_id)
    if docs_resp.get("result_code") != 0:
        console.print(f"[red]Response content: {docs_resp}[/red]")
        return
    doc_infos = docs_resp.get("doc_infos", {})
    if doc_id not in doc_infos:
        console.print(f"[red]Document {doc_id} not found.[/red]")
        return
    console.print(
        f"[bold cyan]Response content: {json.dumps({'doc_info': doc_infos[doc_id]}, indent=2, ensure_ascii=False)}[/bold cyan]"
    )


if __name__ == "__main__":
    show_logo()
    app()
