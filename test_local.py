import os
from dotenv import load_dotenv
from scripter import create_github_repo, create_jira_project, link_to_airtable
from synthesis import synthesize_project_brief

# Load environment variables
load_dotenv()

def run_local_test():
    print("🧪 Starting Local Dry-Run Test")
    print("---------------------------------")
    
    # 1. Check which credentials are set
    print("Checking Credentials:")
    creds = {
        "Airtable": bool(os.getenv("AIRTABLE_API_KEY") and os.getenv("AIRTABLE_BASE_ID")),
        "GitHub": bool(os.getenv("GITHUB_TOKEN") and os.getenv("GITHUB_ORG")),
        "Jira": bool(os.getenv("JIRA_SERVER") and os.getenv("JIRA_EMAIL") and os.getenv("JIRA_API_TOKEN")),
        "Anthropic": bool(os.getenv("ANTHROPIC_API_KEY"))
    }
    
    for service, is_set in creds.items():
        status = "✅ Set" if is_set else "❌ Missing"
        print(f" - {service}: {status}")
        
    print("\n---------------------------------")
    
    # 2. Mock Lead Data
    mock_lead = {
        "record_id": "recTEST123",  # We will just use a fake ID for the dry run
        "lead_name": "Acme Corp Migration",
        "account_name": "Acme Corp",
        "remarks": "Client needs to migrate their legacy on-prem database to AWS RDS. High priority, they mentioned wanting zero downtime if possible."
    }
    
    print(f"📦 Simulating Lead Won: {mock_lead['lead_name']}")
    print(f"📝 Sales Notes: {mock_lead['remarks']}\n")
    
    # 3. Simulate Scaffolding
    print("🏗️  Simulating Scaffolding (Skipping real API calls)...")
    fake_github_url = f"https://github.com/org/{mock_lead['lead_name'].replace(' ', '-').lower()}"
    fake_jira_key = "ACME"
    print(f"   -> Created Repo: {fake_github_url}")
    print(f"   -> Created Jira: {fake_jira_key}")
    
    print("\n🧠 Simulating AI Synthesis...")
    
    # We will run the synthesis, but we'll mock the Airtable fetch part inside it 
    # to avoid needing a real lead ID to test the prompt.
    if creds["Anthropic"]:
        from anthropic import Anthropic
        client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        prompt = f"""
        You are an expert Technical Project Manager.
        A new Lead has just been won and we need to kick off the engineering project.
        
        Here is the raw data from the CRM/Airtable Lead:
        - Lead Name: {mock_lead['lead_name']}
        - Account: {mock_lead['account_name']}
        - Sales Notes/Remarks: {mock_lead['remarks']}
        
        Please write a structured Project Brief. Include:
        1. Executive Summary
        2. High-Level Engineering Goals
        3. Suggested Initial Jira Epics
        4. Questions for the Kickoff Meeting
        
        Keep it concise, professional, and formatted in Markdown.
        """
        print("   -> Sending data to Claude...")
        response = client.messages.create(
            model="claude-3-5-sonnet-latest",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        )
        print("\n================ PROJECT BRIEF ================\n")
        print(response.content[0].text)
        print("\n===============================================\n")
    else:
        print("   -> Skipping Claude synthesis (Missing ANTHROPIC_API_KEY)")

if __name__ == "__main__":
    run_local_test()
