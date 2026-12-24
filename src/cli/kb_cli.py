import json
import os
import sys
import time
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
    console.print(Panel.fit(LOGO, title="[bold blue]Knowledge Base CLI[/bold blue]", border_style="bright_blue"))


def check_tasks_info(task_ids: List[str], user_id: str):
    while task_ids:
        resp_obj = get_backend().kb_tasks_info(user_id, task_ids)
        if resp_obj.get("result_code") != 0:
            console.print(f"[bold red]Failed to get task status: {resp_obj}[/bold red]")
        else:
            task_infos = resp_obj.get("task_infos", [])
            console.print(f"[bold cyan]Task Infos: {json.dumps(task_infos, indent=2, ensure_ascii=False)}[/bold cyan]")
            for task_info in task_infos:
                if task_info.get("progress") >= 100 or task_info.get("progress") < 0:
                    task_id = task_info.get("task_id")
                    if task_id in task_ids:
                        task_ids.remove(task_id)
        time.sleep(1)


@app.command()
def kb_add(user_id: str, kb_id: str, doc_id: str):
    """Add one document into KB."""
    show_logo()
    console.print(f"[bold blue]Adding document to user_id {user_id} kb_id {kb_id} doc_id {doc_id}...[/bold blue]")
    resp_obj = get_backend().add_docs_to_kb(user_id, kb_id, [doc_id])
    if resp_obj.get("result_code") != 0:
        console.print(
            f"[bold red]Failed to add documents result {resp_obj.get('result_code')} message {resp_obj.get('result_message')}.[/bold red]"
        )
        return

    doc_tasks = resp_obj.get("doc_tasks", [])
    if len(doc_tasks) == 0:
        console.print("[bold yellow]No document tasks to process.[/bold yellow]")
        return

    console.print(f"[bold cyan]Document Tasks: {json.dumps(doc_tasks, indent=2, ensure_ascii=False)}[/bold cyan]")
    task_ids = [task["task_id"] for task in doc_tasks if task.get("task_id")]
    check_tasks_info(task_ids, user_id)


@app.command()
def kb_retrieval(user_id: str, kb_id: str, query: str, doc_ids: List[str] = None, top_k: int = 5):
    """Search KB by text query."""
    show_logo()
    console.print(f"[bold cyan]Retrieving from kb_id {kb_id} for query '{query}'...[/bold cyan]")
    resp_obj = get_backend().search_kb(user_id=user_id, kb_id=kb_id, query=query, top_k=top_k)
    if resp_obj.get("result_code") != 0:
        console.print(f"[bold red]Failed to retrieve knowledge: {resp_obj}[/bold red]")
        return
    console.print(f"[bold cyan]References: {json.dumps(resp_obj.get('reference_list', []), indent=2, ensure_ascii=False)}[/bold cyan]")


@app.command()
def kb_picture_retrieval(
    user_id: str,
    kb_id: str,
    picture_url: str = None,
    picture_data: str = None,
    top_k: int = 5,
    doc_ids: List[str] = None,
):
    """Search KB by image base64."""
    show_logo()
    if picture_url and not picture_data:
        console.print("[bold yellow]Local CLI currently supports base64 picture_data directly; picture_url will be ignored.[/bold yellow]")
    resp_obj = get_backend().search_kb_image(
        user_id=user_id,
        kb_id=kb_id,
        picture_data=picture_data or "",
        top_k=top_k,
    )
    if resp_obj.get("result_code") != 0:
        console.print(f"[bold red]Failed to retrieve knowledge by picture: {resp_obj}[/bold red]")
        return
    console.print("[bold cyan]Successfully retrieved knowledge by picture.[/bold cyan]")
    console.print(f"[bold cyan]References: {json.dumps(resp_obj.get('reference_list', []), indent=2, ensure_ascii=False)}[/bold cyan]")


@app.command()
def kb_delete_doc(user_id: str, kb_id: str, doc_id: str):
    """Delete one KB document mapping."""
    show_logo()
    console.print(f"[bold blue]Deleting document from user_id {user_id} kb_id {kb_id} doc_id {doc_id}...[/bold blue]")
    resp_obj = get_backend().delete_doc_from_kb(user_id, kb_id, doc_id)
    if resp_obj.get("result_code") != 0:
        console.print(f"[bold red]Failed to delete documents: {resp_obj}[/bold red]")
        return
    console.print(f"[bold cyan]Successfully deleted documents {json.dumps(resp_obj, indent=2, ensure_ascii=False)}[/bold cyan]")


@app.command()
def kb_delete(user_id: str, kb_id: str):
    """Delete KB."""
    show_logo()
    resp_obj = get_backend().delete_kb(user_id, kb_id)
    if resp_obj.get("result_code") != 0:
        console.print(f"[bold red]Response content: {resp_obj}[/bold red]")
        return
    console.print(f"[bold cyan]Response content: {json.dumps(resp_obj, indent=2, ensure_ascii=False)}[/bold cyan]")


if __name__ == "__main__":
    show_logo()
    app()
