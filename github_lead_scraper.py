import json
import os
import urllib.error
import urllib.request


def scrape_github_leads(query: str, max_pages: int = 2) -> list[dict[str, str]]:
    """Collect public GitHub profile metadata without collecting email addresses."""
    print(f"[*] Collecting public GitHub profile metadata for '{query}'...")
    leads: list[dict[str, str]] = []
    token = os.getenv("GITHUB_TOKEN", "")
    headers = {
        "User-Agent": "M4ST-LeadSniper/2.0",
        "Accept": "application/vnd.github.v3+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    for page in range(1, max_pages + 1):
        url = f"https://api.github.com/search/users?q={query}+type:user&per_page=30&page={page}"
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode())
        except (urllib.error.URLError, json.JSONDecodeError, TimeoutError):
            break

        for item in data.get("items", []):
            try:
                profile_req = urllib.request.Request(item["url"], headers=headers)
                with urllib.request.urlopen(profile_req, timeout=10) as response:
                    profile = json.loads(response.read().decode())
            except (urllib.error.URLError, json.JSONDecodeError, KeyError, TimeoutError):
                continue

            leads.append({
                "Username": item.get("login", ""),
                "Company": profile.get("company") or "N/A",
                "Website/Blog": profile.get("blog") or "N/A",
                "GitHub URL": item.get("html_url", ""),
            })

    return leads


if __name__ == "__main__":
    print("=" * 60)
    print("   M4ST PUBLIC GITHUB PROFILE METADATA")
    print("=" * 60)
    all_leads = scrape_github_leads("AI+Agency", max_pages=1)
    print(f"Collected {len(all_leads)} public profiles; no email addresses collected.")
