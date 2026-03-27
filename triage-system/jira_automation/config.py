import os

GCP_PROJECT    = os.environ["GCP_PROJECT"]
BQ_DATASET     = os.environ["BQ_DATASET"]
BQ_TABLE       = os.environ.get("BQ_TABLE", "backlog_prioritization")

JIRA_BASE_URL  = os.environ["JIRA_BASE_URL"]    # e.g. "https://mycompany.atlassian.net"
JIRA_EMAIL     = os.environ["JIRA_EMAIL"]
JIRA_API_TOKEN = os.environ["JIRA_API_TOKEN"]   # store in Secret Manager
JIRA_PROJECT   = os.environ["JIRA_PROJECT"]     # e.g. "ENG"
JIRA_ISSUE_TYPE = os.environ.get("JIRA_ISSUE_TYPE", "Bug")

SCORE_THRESHOLD = int(os.environ.get("SCORE_THRESHOLD", "80"))
