import os
import json
from anthropic import Anthropic
from pyairtable import Api

# This script represents the "Synthesis" phase, where we use an LLM
# to read unstructured Lead data and generate a structured project brief.

def synthesize_project_brief(lead_record_id: str, jira_project_key: str):
    print(f"🧠 [SYNTHESIS] Starting AI synthesis for Lead {lead_record_id}...")
    
    # 1. Fetch the raw Lead data from Airtable
    airtable_key = os.getenv("AIRTABLE_API_KEY")
    base_id = os.getenv("AIRTABLE_BASE_ID")
    
    if not airtable_key or not base_id:
        print("⚠️ Missing Airtable credentials for synthesis.")
        return
        
    api = Api(airtable_key)
    leads_table = api.table(base_id, 'tblc1onwQ5TX6IzlG') # Leads table ID
    
    lead_data = leads_table.get(lead_record_id)
    fields = lead_data.get("fields", {})
    
    lead_name = fields.get("Lead Name", "Unknown")
    remarks = fields.get("Remarks", "No remarks provided.")
    account = fields.get("Account", "Unknown")
    
    # 2. Use Claude to synthesize a Project Brief
    # In a full MCP architecture, Claude would use an MCP tool to fetch this data itself.
    # Here, we pass the data directly to Claude for synthesis.
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    if not anthropic_key:
        print("⚠️ Missing ANTHROPIC_API_KEY for synthesis.")
        return
        
    client = Anthropic(api_key=anthropic_key)
    
    prompt = f"""
    You are an expert Technical Project Manager.
    A new Lead has just been won and we need to kick off the engineering project.
    
    Here is the raw data from the CRM/Airtable Lead:
    - Lead Name: {lead_name}
    - Account: {account}
    - Sales Notes/Remarks: {remarks}
    
    Please write a structured Project Brief. Include:
    1. Executive Summary
    2. High-Level Engineering Goals
    3. Suggested Initial Jira Epics
    4. Questions for the Kickoff Meeting
    
    Keep it concise, professional, and formatted in Markdown.
    """
    
    print("🤖 Asking Claude to generate the project brief...")
    response = client.messages.create(
        model="claude-3-5-sonnet-latest",
        max_tokens=1000,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    brief = response.content[0].text
    
    # 3. Output or Push the Brief
    print("\n================ PROJECT BRIEF ================\n")
    print(brief)
    print("\n===============================================\n")
    
    # In a full integration, you would now use the Jira API to create an Epic or 
    # Confluence page with this brief!
    print(f"✅ Synthesis complete. Ready to push to Jira project: {jira_project_key}")

if __name__ == "__main__":
    # Test script locally
    from dotenv import load_dotenv
    load_dotenv()
    # Replace with a real Lead ID to test
    synthesize_project_brief("recXYZ123456", "DTPROJ")
