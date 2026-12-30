"""Refreshes the activity panel from GitHub's own API. Public data only.

    GITHUB_TOKEN=$(gh auth token) python3 scripts/update_activity.py   fetch, then redraw if something changed
    python3 scripts/update_activity.py --draw                          redraw from data/activity.json, no network

Writes data/activity.json, assets/generated/ and the text between the activity markers in README.md, nothing else.
If GitHub can't be reached or sends something odd, it exits with an error before writing, so the last good panel stays up.
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA, OUT, README = ROOT / "data/activity.json", ROOT / "assets/generated", ROOT / "README.md"
LOGIN = "Hariharaaa"
WEEKS = 53  # all that GitHub sends: the last 12 months
RESTAMP_HOURS = 24  # with nothing new, save the sync time this often, so a quiet week is 7 commits and not 168
ROUTINE = re.compile(r"^(initial commit|merge\b|bump\b|chore\(deps|update (readme|license)|update copyright|revert\b)", re.I)

QUERY = """query($login:String!){user(login:$login){
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
 repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){totalCount nodes{
  name isPrivate pushedAt stargazerCount languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}
  releases(first:3,orderBy:{field:CREATED_AT,direction:DESC}){nodes{tagName url publishedAt isDraft isPrerelease}}
  defaultBranchRef{target{... on Commit{history(first:30){nodes{messageHeadline url committedDate parents{totalCount} author{user{login}}}}}}}}}}}"""


def fetch(token):
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    request = urllib.request.Request("https://api.github.com/graphql", body, {
        "Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-readme"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=30) as reply:
                answer = json.load(reply)
            if answer.get("errors"):
                raise ValueError(answer["errors"][0].get("message"))
            return answer["data"]["user"]
        except (OSError, ValueError) as error:
            if attempt == 2:
                raise
            print(f"GitHub didn't answer ({error}), trying again", file=sys.stderr)
            time.sleep(4 * (attempt + 1))


def summarize(user, now):
    """Boil the API answer down to what the panel shows. Raises if the answer is incomplete."""
    calendar = user["contributionsCollection"]["contributionCalendar"]
    days = [[d["date"], d["contributionCount"]] for w in calendar["weeks"][-WEEKS:] for d in w["contributionDays"]]
    repos = [r for r in user["repositories"]["nodes"] if not r["isPrivate"]]
    if len(days) < WEEKS * 7 - 6 or not repos:
        raise ValueError("incomplete answer from GitHub")
    work = [r for r in repos if r["name"] != LOGIN]  # this profile is not a project
    commits = sorted((dict(repo=r["name"], message=c["messageHeadline"], date=c["committedDate"], url=c["url"])
                      for r in work if r["defaultBranchRef"] for c in r["defaultBranchRef"]["target"]["history"]["nodes"]
                      if ((c["author"] or {}).get("user") or {}).get("login") == LOGIN  # leaves out bots
                      and c["parents"]["totalCount"] < 2 and not ROUTINE.match(c["messageHeadline"])), key=lambda c: c["date"], reverse=True)
    timeline = []
    for c in commits:  # two per repository, so one busy afternoon doesn't fill the list
        if len(timeline) < 6 and sum(x["repo"] == c["repo"] for x in timeline) < 2:
            timeline.append(c)
    sizes = {}
    for r in work:
        for e in r["languages"]["edges"]:
            sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    whole = sum(sizes.values()) or 1
    year = (now - dt.timedelta(days=365)).strftime("%Y-%m-%d")
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:3]
    languages = [[name, round(100 * size / whole)] for name, size in top]
    releases = [dict(repo=r["name"], tag=x["tagName"], date=x["publishedAt"][:10], url=x["url"]) for r in work
                for x in r["releases"]["nodes"] if not x["isDraft"] and x["publishedAt"]]
    return dict(refreshed=now.strftime("%Y-%m-%dT%H:%MZ"), total=calendar["totalContributions"], days=days, commits=timeline,
                recent=[dict(repo=r["name"], date=r["pushedAt"][:10]) for r in work[:5]],
                active=sum(r["pushedAt"][:10] >= year for r in repos), repos=user["repositories"]["totalCount"], stars=sum(r["stargazerCount"] for r in repos),
                languages=languages + [["Other", 100 - sum(v for _, v in languages)]],
                releases=sorted(releases, key=lambda x: x["date"], reverse=True)[:3])


def worth_saving(new, old):
    """True when something a visitor can see has changed. A new day with nothing on it doesn't count."""
    if not old:
        return True
    gist = lambda d: [[x for x in d["days"] if x[1]], *(d[k] for k in d if k not in ("days", "refreshed"))]
    stamp = lambda d: dt.datetime.strptime(d["refreshed"], "%Y-%m-%dT%H:%MZ")
    return gist(new) != gist(old) or stamp(new) - stamp(old) >= dt.timedelta(hours=RESTAMP_HOURS)


def save(data):
    from build_readme import fill
    from draw_activity import PANELS
    files = {OUT / name: panel(data) for name, panel in PANELS.items()}  # make everything before writing anything
    files[README] = fill(README.read_text(), data)
    files[DATA] = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    OUT.mkdir(parents=True, exist_ok=True)
    for path, body in files.items():
        path.write_text(body)


def main():
    old = json.loads(DATA.read_text()) if DATA.exists() else None
    if "--draw" in sys.argv:
        return save(old)
    new = summarize(fetch(os.environ["GITHUB_TOKEN"]), dt.datetime.now(dt.timezone.utc))
    if not worth_saving(new, old):
        return print("Nothing new since the last refresh")
    save(new)
    print(f"Refreshed: {new['total']} contributions, {new['repos']} public repositories")


if __name__ == "__main__":
    main()
