#!/usr/bin/env python3
import os
import sys
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from jira import JIRA
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich import print as rprint

# --- CONFIGURATION ---
load_dotenv()

STORY_POINT_FIELD_ID = "customfield_10021"
BOARD_ID = os.getenv("BOARD_ID")
JIRA_SERVER = "https://r3-cev.atlassian.net"
JIRA_USER = os.getenv("JIRA_USER")
JIRA_TOKEN = os.getenv("JIRA_TOKEN")

TO_DO_STATUSES = ["To Do", "Backlog", "Open"]
IN_PROGRESS_STATUSES = [
    "In Progress", "In progress", "In Development", "Blocked", "On Hold",
    "For Review", "READY FOR REVIEW", "In Review", "In Test"
]
DONE_STATUSES = ["Done", "Closed", "Resolved", "Complete", "Descoped"]

def validate_env():
    if not JIRA_USER or not JIRA_TOKEN:
        print("Error: JIRA_USER and JIRA_TOKEN environment variables are required.")
        sys.exit(1)
    if not BOARD_ID:
        return 960
    try:
        return int(BOARD_ID)
    except ValueError:
        print("Error: BOARD_ID must be a valid integer.")
        sys.exit(1)

def get_active_sprint(jira: JIRA, board_id: int):
    try:
        sprints = jira.sprints(board_id, state='active')
        return sprints[0] if sprints else None
    except Exception as e:
        print(f"Failed to get sprints: {e}")
        return None

def get_sprint_dates(sprint):
    now = datetime.now(timezone.utc)
    dates = {
        "start": "N/A",
        "end": "N/A",
        "days_remaining": 0,
        "days_elapsed": 0
    }
    
    if hasattr(sprint, 'startDate') and sprint.startDate:
        start_date = datetime.fromisoformat(sprint.startDate.replace('Z', '+00:00'))
        dates["start"] = start_date.strftime('%Y-%m-%d')
        dates["days_elapsed"] = (now - start_date).days

    if hasattr(sprint, 'endDate') and sprint.endDate:
        end_date = datetime.fromisoformat(sprint.endDate.replace('Z', '+00:00'))
        dates["end"] = end_date.strftime('%Y-%m-%d')
        dates["days_remaining"] = (end_date - now).days
    
    return dates

def get_sprint_issues(jira: JIRA, sprint_id: int) -> List[Any]:
    try:
        return jira.search_issues(f'sprint={sprint_id}', fields='*all', maxResults=1000)
    except Exception as e:
        print(f"Failed to get issues: {e}")
        return []

def get_story_points(issue) -> float:
    try:
        points = getattr(issue.fields, STORY_POINT_FIELD_ID, 0)
        return float(points) if points is not None else 0.0
    except Exception:
        return 0.0

def calculate_metrics(issues: List[Any]) -> Dict[str, Any]:
    metrics = {
        "total_sp": 0.0, "done_sp": 0.0, "in_progress_sp": 0.0, "todo_sp": 0.0, "unmapped_sp": 0.0,
        "total_count": len(issues), "done_count": 0, "in_progress_count": 0, "todo_count": 0, "unmapped_count": 0,
        "unmapped_issues": []
    }

    for issue in issues:
        sp = get_story_points(issue)
        status = issue.fields.status.name.strip()
        metrics["total_sp"] += sp

        if status in DONE_STATUSES:
            metrics["done_sp"] += sp
            metrics["done_count"] += 1
        elif status in IN_PROGRESS_STATUSES:
            metrics["in_progress_sp"] += sp
            metrics["in_progress_count"] += 1
        elif status in TO_DO_STATUSES:
            metrics["todo_sp"] += sp
            metrics["todo_count"] += 1
        else:
            metrics["unmapped_sp"] += sp
            metrics["unmapped_count"] += 1
            metrics["unmapped_issues"].append(f"{issue.key} ({status})")

    return metrics

def print_rich_report(sprint_name: str, metrics: Dict[str, Any], date_info: Dict[str, Any]):
    console = Console()
    console.print(f"\n [bold bright_white]Sprint: {sprint_name}[/bold bright_white]", justify="left")
    
    console.print(f" 📅 Start: [white]{date_info['start']}[/white] | End: [white]{date_info['end']}[/white]")
    console.print(f" ⏳ Days Remaining: [bold bright_green]{date_info['days_remaining']}[/bold bright_green] | Elapsed: [white]{date_info['days_elapsed']}[/white]")
    
    # Use bright_magenta for the header
    table = Table(title="Status Breakdown", show_header=True, header_style="bold bright_magenta")
    table.add_column("Category", style="bright_white")
    table.add_column("Issues", justify="right", style="bold white")
    table.add_column("Points", justify="right", style="bold white")

    # UPDATED COLORS: Using 'bright_' variants and 'bold' for better visibility
    table.add_row("Done", str(metrics['done_count']), str(metrics['done_sp']), style="bold bright_green")
    table.add_row("In Progress", str(metrics['in_progress_count']), str(metrics['in_progress_sp']), style="bold bright_yellow")
    # Switched Blue to Cyan for better contrast on dark backgrounds
    table.add_row("To Do", str(metrics['todo_count']), str(metrics['todo_sp']), style="bold bright_cyan")
    
    if metrics['unmapped_count'] > 0:
        table.add_row("Unmapped", str(metrics['unmapped_count']), str(metrics['unmapped_sp']), style="bold bright_red")

    table.add_section()
    table.add_row("TOTAL", str(metrics['total_count']), str(metrics['total_sp']), style="bold white")

    console.print(table)

    remaining_sp = metrics['total_sp'] - metrics['done_sp']
    console.print("\n[bold underline]Sprint Velocity Summary[/bold underline]")
    console.print(f"Total Committed:  {metrics['total_sp']}")
    console.print(f"Done Points:      {metrics['done_sp']}")
    console.print(f"[bold bright_yellow]Remaining Points: {remaining_sp}[/bold bright_yellow]")
    
    if metrics['unmapped_count'] > 0:
        console.print(f"\n[bold bright_red]Warning: Unmapped Issues Detected:[/bold bright_red]")
        for item in metrics['unmapped_issues']:
            console.print(f"  - {item}")

def print_text_report(sprint_name: str, metrics: Dict[str, Any], date_info: Dict[str, Any]):
    print("-" * 40)
    print(f"SPRINT: {sprint_name}")
    print(f"Start: {date_info['start']} | End: {date_info['end']}")
    print(f"Days Remaining: {date_info['days_remaining']} | Elapsed: {date_info['days_elapsed']}")
    print("-" * 40)
    print(f"{'CATEGORY':<15} | {'ISSUES':<8} | {'POINTS':<8}")
    print("-" * 40)
    print(f"{'Done':<15} | {metrics['done_count']:<8} | {metrics['done_sp']:<8}")
    print(f"{'In Progress':<15} | {metrics['in_progress_count']:<8} | {metrics['in_progress_sp']:<8}")
    print(f"{'To Do':<15} | {metrics['todo_count']:<8} | {metrics['todo_sp']:<8}")
    
    if metrics['unmapped_count'] > 0:
        print(f"{'UNMAPPED':<15} | {metrics['unmapped_count']:<8} | {metrics['unmapped_sp']:<8}")
        
    print("-" * 40)
    print(f"{'TOTAL':<15} | {metrics['total_count']:<8} | {metrics['total_sp']:<8}")
    
    remaining_sp = metrics['total_sp'] - metrics['done_sp']
    print("\n--- SPRINT VELOCITY SUMMARY ---")
    print(f"Total Committed:  {metrics['total_sp']}")
    print(f"Done Points:      {metrics['done_sp']}")
    print(f"Remaining Points: {remaining_sp}")
    print("-------------------------------")
    
    if metrics['unmapped_issues']:
        print("\nWARNING: Fix these unmapped statuses:")
        for issue in metrics['unmapped_issues']:
            print(f" - {issue}")

def main():
    board_id = validate_env()
    
    try:
        jira = JIRA(server=JIRA_SERVER, basic_auth=(JIRA_USER, JIRA_TOKEN))
    except Exception as e:
        print(f"Connection failed: {e}")
        return

    active_sprint = get_active_sprint(jira, board_id)
    if not active_sprint:
        print(f"No active sprint found for board {board_id}.")
        return

    date_info = get_sprint_dates(active_sprint)
    issues = get_sprint_issues(jira, active_sprint.id)
    
    if not issues:
        print("No issues found in the active sprint.")
        return

    metrics = calculate_metrics(issues)

    print_rich_report(active_sprint.name, metrics, date_info)


if __name__ == "__main__":
    main()