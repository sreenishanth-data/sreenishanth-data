"""Fetch public GitHub metrics for the profile dashboard."""
import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
config = json.loads((ROOT / 'config/statistics.json').read_text())
g = config['github']
username = g['username']
token = os.environ[g['token_environment_variable']]

def request(url, payload=None):
    headers = {'Authorization': f'Bearer {token}', 'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-dashboard', 'Content-Type': 'application/json'}
    for attempt in range(g['max_retries']):
        try:
            with urlopen(Request(url, data=json.dumps(payload).encode() if payload is not None else None, headers=headers), timeout=g['request_timeout_seconds']) as response:
                return json.load(response)
        except (HTTPError, URLError, TimeoutError) as exc:
            if isinstance(exc, HTTPError) and exc.code not in (429, 500, 502, 503, 504):
                raise
            if attempt + 1 == g['max_retries']:
                raise
            time.sleep(2 ** attempt)

def graphql(query, variables):
    result = request(g['graphql_api'], {'query': query, 'variables': variables})
    if result.get('errors'):
        raise RuntimeError(str(result['errors']))
    return result['data']['user']

def main():
    repos = []
    page = 1
    while True:
        batch = request(f"{g['rest_api']}/users/{username}/repos?type=owner&per_page=100&page={page}")
        repos.extend(r for r in batch if not r['private'] and (g['include_forks'] or not r['fork']) and (g['include_archived'] or not r['archived']) and r['name'] not in g['exclude_repositories'])
        if len(batch) < 100:
            break
        page += 1
    languages = Counter()
    for repo in repos:
        languages.update(request(repo['languages_url']))
    limit = config['languages']['max_languages']
    ranked = languages.most_common()
    if len(ranked) > limit:
        ranked = ranked[:limit-1] + [('Other', sum(v for _, v in ranked[limit-1:]))]
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=config['statistics']['commit_period_days']-1)
    query = '''query($login:String!, $from:DateTime!, $to:DateTime!) { user(login:$login) { contributionsCollection(from:$from,to:$to) { totalCommitContributions contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } } } }'''
    collection = graphql(query, {'login':username, 'from':start.replace(hour=0,minute=0,second=0,microsecond=0).isoformat(), 'to':now.isoformat()})['contributionsCollection']
    calendar = collection['contributionCalendar']
    by_date = {d['date']:d['contributionCount'] for w in calendar['weeks'] for d in w['contributionDays']}
    # Twelve calendar weeks, Sunday first, including the current partial week.
    sunday = now.date() - timedelta(days=(now.weekday()+1)%7)
    first = sunday - timedelta(weeks=config['contributions']['display_weeks']-1)
    days = [by_date.get((first+timedelta(days=i)).isoformat()) for i in range(config['contributions']['display_weeks']*7)]
    metrics = {'repositories':len(repos), 'commits':collection['totalCommitContributions'], 'stars':sum(r['stargazers_count'] for r in repos), 'forks':sum(r['forks_count'] for r in repos), 'total_contributions':calendar['totalContributions'], 'languages':dict(ranked), 'contributions':days, 'last_updated':now.isoformat()}
    path = ROOT / config['output']['metrics_file']
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(metrics, indent=2)+'\n', encoding='utf-8')
    temporary.replace(path)
    print('GitHub metrics updated successfully.')

if __name__ == '__main__':
    main()
