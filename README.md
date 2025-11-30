# Jira Sprint Summary CLI

A Python script to fetch and display a summary of the active sprint for a given Jira board. It provides a quick overview of total story points, progress, and issue distribution.

## Description

This tool is designed for managers and teams who want a quick, terminal-based view of their current sprint's status. It connects to the Jira API to pull data for the active sprint on a specified board and calculates:

-   Total committed story points.
-   Completed vs. remaining story points.
-   A breakdown of story points that are "To Do" vs. "In Progress".
-   A count of issues in each status category ("To Do", "In Progress", "Done").

This is a read-only tool and will not make any modifications to your Jira board.

## Installation

1.  **Clone the repository or download the script.**

2.  **Install the required Python packages:**

    ```bash
    pip install -r requirements.txt
    ```

## Configuration

This script relies on environment variables for configuration. You must set the following variables in your shell environment before running the script:

-   `JIRA_USER`: The email address you use to log into Jira.
-   `JIRA_TOKEN`: Your Jira API token. You can generate one [here](https://support.atlassian.com/atlassian-account/docs/manage-api-tokens-for-your-atlassian-account/).
-   `JIRA_SERVER`: The full URL of your Jira instance.
-   `BOARD_ID`: The ID of the Jira board you want to query. You can find this in the URL of your Jira board (e.g., `.../boards/960`).

You can set them in your shell like this:

```bash
export JIRA_USER="your-email@example.com"
export JIRA_TOKEN="your_jira_api_token"
export JIRA_SERVER="https://your-domain.atlassian.net"
export BOARD_ID="123"
```

## Usage

Once the installation and configuration are complete, simply run the script from your terminal:

```bash
python main.py
```

The script will output the summary of the currently active sprint directly to your console.

### Example Output

```
Active Sprint: Sprint Name (ID: 123)
------------------------------
WARNING: Unmapped Status found: 'QA' on issue PROJ-456
------------------------------
--- SPRINT VELOCITY SUMMARY ---
Total Committed Points:   50.0
Done Points:              20.0
Remaining Points:         30.0
-------------------------------
Total Story Points:       50.0
In Progress Points:       15.0
To Do Points:             15.0
------------------------------
Total Issues:             25
Issues In Progress:       8
Issues To Do:             10
Issues Done:              6
Issues Unmapped:          1 (Check 'WARNING' logs above)
```

## Dependencies

-   `jira`
