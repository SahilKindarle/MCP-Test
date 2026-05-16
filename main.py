import os
from fastapi import FastAPI, BackgroundTasks, Request
from pydantic import BaseModel
from dotenv import load_dotenv
from scripter import create_github_repo, create_jira_project, link_to_airtable

# Load environment variables
load_dotenv()

app = FastAPI(title="DigitalTwin Automator")

class LeadPayload(BaseModel):
    record_id: str
    lead_name: str
    account_name: str | None = None
    pm_name: str | None = None

def provision_infrastructure(lead: LeadPayload):
    """Background task to provision standard infrastructure."""
    print(f"\n🚀 [START] Provisioning for Lead: {lead.lead_name}")

    github_info = {}
    jira_info = {}

    # 1. Create GitHub Repo
    gh_token = os.getenv("GITHUB_TOKEN")
    gh_org = os.getenv("GITHUB_ORG")
    if gh_token and gh_org:
        github_info = create_github_repo(lead.lead_name, gh_org, gh_token)
    else:
        print("⚠️ Skipping GitHub: Missing GITHUB_TOKEN or GITHUB_ORG")

    # 2. Create Jira Project
    jira_server = os.getenv("JIRA_SERVER")
    jira_email = os.getenv("JIRA_EMAIL")
    jira_token = os.getenv("JIRA_API_TOKEN")
    if jira_server and jira_email and jira_token:
        # In a real scenario, you'd look up the PM's Jira Account ID
        jira_info = create_jira_project(lead.lead_name, "assignee_account_id", jira_server, jira_email, jira_token)
    else:
        print("⚠️ Skipping Jira: Missing JIRA credentials")

    # 3. Create Airtable Project Record
    airtable_key = os.getenv("AIRTABLE_API_KEY")
    base_id = os.getenv("AIRTABLE_BASE_ID")
    if airtable_key and base_id:
        link_to_airtable(lead.lead_name, lead.record_id, github_info, jira_info, base_id, airtable_key)
    else:
        print("⚠️ Skipping Airtable update: Missing AIRTABLE_API_KEY")

    print(f"✅ [DONE] Provisioning complete for: {lead.lead_name}\n")

@app.post("/webhooks/lead-won")
async def lead_won_webhook(payload: LeadPayload, background_tasks: BackgroundTasks):
    """Airtable calls this endpoint when a Lead changes to 'Won'."""
    background_tasks.add_task(provision_infrastructure, payload)
    return {
        "status": "success",
        "message": f"Infrastructure scaffolding started for {payload.lead_name}"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
