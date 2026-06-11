from scrapegraphai.graphs import SmartScraperGraph
from llama_index.core.tools import FunctionTool
from langchain_openai import ChatOpenAI
import requests

# Heavily limited in websites it can scrape bc its a free tool
# and most websites have good security (╥‿╥) so no using this for LinkedIn
# WARN: SmartScraperGraph runs its own llm instance
def scrape_contacts(prompt: str, url: str) -> dict:
    """
    Scrape a webpage for contact information based on a natural language prompt.
    Use this to find emails, phone numbers, or other contact details from a URL.
    """

    # this is for bypassing some weird bs with config parameter in SmartScraperGraph
    # POC so efficiency does not matter so just have patients ( -_-)旦~
    lm_studio_client = ChatOpenAI(
        model="google/gemma-4-e4b",
        temperature=0,
        max_tokens=8192,
        api_key="lm-studio",
        base_url="http://localhost:1234/v1",
    )

    graph = SmartScraperGraph(
        prompt=prompt,
        source=url,
        config={
            "llm": {
                "model_instance": lm_studio_client,
                "model_tokens": 8192,
            },
            "embeddings": {
                "model": "ollama/nomic-embed-text",
            },
            "headless": True,
            "verbose": False,
        }
    )
    return graph.run()

def get_github_contact(username: str) -> dict:
    """
    Get contact information for a GitHub user by their username.
    Use this for any GitHub profile URLs.
    """
    response = requests.get(f"https://api.github.com/users/{username}")
    data = response.json()
    return {
        "name": data.get("name"),
        "email": data.get("email"),
        "bio": data.get("bio"),
        "blog": data.get("blog"),
        "location": data.get("location"),
    }

import requests
import hashlib
from llama_index.core.tools import FunctionTool


def get_reddit_contact(username: str) -> dict:
    """
    Get contact info from a Reddit user's bio/about.
    Use this for reddit.com/u/ URLs.
    """
    headers = {"User-Agent": "contact-finder/0.1"}
    response = requests.get(
        f"https://www.reddit.com/user/{username}/about.json",
        headers=headers,
    )
    data = response.json().get("data", {})
    subreddit = data.get("subreddit", {})
    return {
        "username": data.get("name"),
        "bio": subreddit.get("public_description"),  # self-posted contact often here
        "title": subreddit.get("title"),
    }


def get_mastodon_contact(username: str, instance: str = "mastodon.social") -> dict:
    """
    Get contact info from a Mastodon user's bio.
    Use this for any Mastodon instance profile URLs.
    instance example: 'mastodon.social', 'fosstodon.org'
    """
    response = requests.get(
        f"https://{instance}/api/v1/accounts/lookup",
        params={"acct": username},
    )
    data = response.json()
    # strip html tags from note/bio
    import re
    bio = re.sub(r"<[^>]+>", "", data.get("note", ""))
    fields = [
        {"label": f.get("name"), "value": re.sub(r"<[^>]+>", "", f.get("value", ""))}
        for f in data.get("fields", [])
    ]
    return {
        "username": data.get("acct"),
        "display_name": data.get("display_name"),
        "bio": bio,
        "fields": fields,  # users often put email/website here
        "url": data.get("url"),
    }


def get_keybase_contact(username: str) -> dict:
    """
    Get contact info and social proofs for a Keybase user.
    Keybase users explicitly link and verify their identities/contact info.
    Use this for keybase.io profile URLs.
    """
    response = requests.get(f"https://keybase.io/_/api/1.0/user/lookup.json?username={username}")
    data = response.json()
    them = data.get("them", {})
    profile = them.get("profile", {})
    proofs = them.get("proofs_summary", {}).get("all", [])
    emails = [
        p.get("service_url") for p in proofs if p.get("proof_type") == "generic_web_site"
    ]
    return {
        "username": username,
        "full_name": profile.get("full_name"),
        "bio": profile.get("bio"),
        "location": profile.get("location"),
        "twitter": next((p["nametxt"] for p in proofs if p["proof_type"] == "twitter"), None),
        "github": next((p["nametxt"] for p in proofs if p["proof_type"] == "github"), None),
        "reddit": next((p["nametxt"] for p in proofs if p["proof_type"] == "reddit"), None),
        "websites": emails,
    }


def get_gravatar_contact(email: str) -> dict:
    """
    Get public profile info tied to an email via Gravatar.
    Gravatar profiles often contain contact info, location, and linked accounts.
    Use this when you have an email and want to enrich it.
    """
    email_hash = hashlib.md5(email.strip().lower().encode()).hexdigest()
    response = requests.get(f"https://www.gravatar.com/{email_hash}.json")
    if response.status_code != 200:
        return {"error": "No Gravatar profile found for this email"}
    entry = response.json().get("entry", [{}])[0]
    emails = [e.get("value") for e in entry.get("emails", [])]
    phone_numbers = [p.get("value") for p in entry.get("phoneNumbers", [])]
    urls = [u.get("value") for u in entry.get("urls", [])]
    return {
        "display_name": entry.get("displayName"),
        "real_name": entry.get("name", {}).get("formatted"),
        "bio": entry.get("aboutMe"),
        "location": entry.get("currentLocation"),
        "emails": emails,
        "phone_numbers": phone_numbers,      # explicitly public if listed
        "urls": urls,
        "accounts": [                        # linked social accounts
            {"shortname": a.get("shortname"), "url": a.get("url")}
            for a in entry.get("accounts", [])
        ],
    }


def get_pypi_contact(package_name: str) -> dict:
    """
    Get contact info for a PyPI package author.
    Use this for pypi.org package URLs.
    """
    response = requests.get(f"https://pypi.org/pypi/{package_name}/json")
    data = response.json().get("info", {})
    return {
        "package": data.get("name"),
        "author": data.get("author"),
        "author_email": data.get("author_email"),
        "maintainer": data.get("maintainer"),
        "maintainer_email": data.get("maintainer_email"),
        "home_page": data.get("home_page"),
        "project_urls": data.get("project_urls", {}),
    }


def get_hackernews_contact(username: str) -> dict:
    """
    Get contact info from a HackerNews user's bio.
    HN users often post emails directly in their about field.
    Use this for news.ycombinator.com/user URLs.
    """
    response = requests.get(f"https://hacker-news.firebaseio.com/v0/user/{username}.json")
    data = response.json()
    import re
    bio = data.get("about", "")
    bio_clean = re.sub(r"<[^>]+>", "", bio)
    # pull any emails directly out of bio text
    emails_found = re.findall(r"[\w.+-]+@[\w-]+\.[a-zA-Z]+", bio_clean)
    return {
        "username": data.get("id"),
        "bio": bio_clean,
        "emails_found": emails_found,
        "karma": data.get("karma"),
    }


def get_devto_contact(username: str) -> dict:
    """
    Get contact info from a DEV.to user profile.
    Use this for dev.to profile URLs.
    """
    response = requests.get(f"https://dev.to/api/users/by_username?url={username}")
    data = response.json()
    return {
        "username": data.get("username"),
        "name": data.get("name"),
        "bio": data.get("summary"),
        "email": data.get("email"),          # only populated if user made it public
        "location": data.get("location"),
        "website_url": data.get("website_url"),
        "twitter_username": data.get("twitter_username"),
        "github_username": data.get("github_username"),
    }


def get_gitlab_contact(username: str) -> dict:
    """
    Get contact info from a GitLab user profile.
    Use this for gitlab.com profile URLs.
    """
    response = requests.get(f"https://gitlab.com/api/v4/users?username={username}")
    users = response.json()
    if not users:
        return {"error": "User not found"}
    data = users[0]
    return {
        "username": data.get("username"),
        "name": data.get("name"),
        "bio": data.get("bio"),
        "email": data.get("public_email"),   # only if user opted in
        "location": data.get("location"),
        "website": data.get("website_url"),
        "organization": data.get("organization"),
        "linkedin": data.get("linkedin"),
        "twitter": data.get("twitter"),
    }


def get_steam_contact(steam_id: str) -> dict:
    """
    Get contact info from a Steam user profile's summary/bio.
    steam_id can be a 64-bit SteamID or a vanity URL name.
    Use this for store.steampowered.com or steamcommunity.com profile URLs.
    NOTE: Set STEAM_API_KEY env var for best results.
    """
    import os, re
    api_key = os.getenv("STEAM_API_KEY", "")
    # resolve vanity name to steamid64 if needed
    if not steam_id.isdigit():
        resolve = requests.get(
            "https://api.steampowered.com/ISteamUser/ResolveVanityURL/v1/",
            params={"key": api_key, "vanityurl": steam_id},
        )
        steam_id = resolve.json().get("response", {}).get("steamid", steam_id)
    response = requests.get(
        "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v2/",
        params={"key": api_key, "steamids": steam_id},
    )
    data = response.json().get("response", {}).get("players", [{}])[0]
    bio = data.get("summary", "")
    emails_found = re.findall(r"[\w.+-]+@[\w-]+\.[a-zA-Z]+", bio)
    return {
        "username": data.get("personaname"),
        "real_name": data.get("realname"),
        "bio": bio,
        "emails_found": emails_found,
        "profile_url": data.get("profileurl"),
        "location": data.get("loccountrycode"),
    }

scrape_contacts_tool = FunctionTool.from_defaults(fn=scrape_contacts)
reddit_contact_tool = FunctionTool.from_defaults(fn=get_reddit_contact)
mastodon_contact_tool = FunctionTool.from_defaults(fn=get_mastodon_contact)
keybase_contact_tool = FunctionTool.from_defaults(fn=get_keybase_contact)
gravatar_contact_tool = FunctionTool.from_defaults(fn=get_gravatar_contact)
pypi_contact_tool = FunctionTool.from_defaults(fn=get_pypi_contact)
hackernews_contact_tool = FunctionTool.from_defaults(fn=get_hackernews_contact)
devto_contact_tool = FunctionTool.from_defaults(fn=get_devto_contact)
gitlab_contact_tool = FunctionTool.from_defaults(fn=get_gitlab_contact)
steam_contact_tool = FunctionTool.from_defaults(fn=get_steam_contact)
github_contact_tool = FunctionTool.from_defaults(fn=get_github_contact)

contact_scraping_tools = [
  scrape_contacts_tool,
  reddit_contact_tool,
  mastodon_contact_tool,
  keybase_contact_tool,
  gravatar_contact_tool,
  pypi_contact_tool,
  hackernews_contact_tool,
  devto_contact_tool,
  gitlab_contact_tool,
  steam_contact_tool,
  github_contact_tool,
]
