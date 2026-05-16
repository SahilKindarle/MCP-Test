import os
import re
from github import Github
from jira import JIRA
from pyairtable import Api

def create_github_repo(repo_name: str, org_name: str, token: str) -> dict:
    """Creates a private GitHub repository in the specified organization."""
    try:
        g = Github(token)
        org = g.get_organization(org_name)

        # Sanitize name
        clean_name = re.sub(r'[^a-zA-Z0-9-]', '-', repo_name).lower()
        clean_name = re.sub(r'-+', '-', clean_name).strip('-')

        print(f"Creating GitHub repo: {clean_name}")
        repo = org.create_repo(
            name=clean_name,
            private=True,
            auto_init=True,
            description=f"Automated setup for project: {repo_name}"
        )
        return {"url": repo.html_url, "name": clean_name}
    except Exception as e:
        print(f"Failed to create GitHub repo: {str(e)}")
        return {"error": str(e)}

def create_jira_project(project_name: str, lead_account_id: str, server: str, email: str, token: str) -> dict:
    """Creates a Jira software project."""
    try:
        jira = JIRA(server=server, basic_auth=(email, token))

        # Generate a key (e.g., "Project Alpha" -> "PA")
        key = ''.join([word[0] for word in project_name.split() if word]).upper()[:5]
        if not key:
            key = project_name[:3].upper()

        # Ensure key is alphanumeric
        key = re.sub(r'[^A-Z0-9]', '', key)

        # If key is too short, pad it
        if len(key) < 2:
            key = (key + "PROJ")[:3]

        print(f"Creating Jira project with key: {key}")

        # This requires Jira Admin rights
        project = jira.create_project(
            key=key,
            name=project_name[:80],
            assignee=lead_account_id,
            projectTemplateKey='com.pyxis.greenhopper.jira:gh-simplified-scrum-classic',
            projectTypeKey='software'
        )

        url = f"{server}/browse/{key}"
        return {"url": url, "key": key, "id": project.id}
    except Exception as e:
        print(f"Failed to create Jira project: {str(e)}")
        return {"error": str(e)}

def link_to_airtable(lead_name: str, lead_record_id: str, github_info: dict, jira_info: dict, base_id: str, api_key: str):
    """Creates the Project record in Airtable and links it back."""
    try:
        api = Api(api_key)
        projects_table = api.table(base_id, 'tblUHgClxsTQ5idMz') # Projects table

        # Prepare the record data
        data = {
            "project_name": lead_name,
            "Description": f"Automatically generated from Lead {lead_record_id}.",
            # Note: Depending on schema, linking to jira_projects and github_repos
            # might require creating records in those tables first, then linking the IDs here.
        }

        print(f"Creating Airtable project record for: {lead_name}")
        record = projects_table.create(data)
        return record
    except Exception as e:
        print(f"Failed to update Airtable: {str(e)}")
        return {"error": str(e)}
