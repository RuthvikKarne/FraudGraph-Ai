"""Collect public repository metadata for a reproducible reference review.

Uses GitHub's unauthenticated API. Never installs or executes downloaded code.
"""
import concurrent.futures
import datetime
import json
from pathlib import Path
import urllib.request

REPOS = '''donnemartin/system-design-primer binhnguyennus/awesome-scalability joelparkerhenderson/architecture-decision-record fastapi/full-stack-fastapi-template GokuMohandas/Made-With-ML anthropics/skills nextlevelbuilder/ui-ux-pro-max-skill vercel-labs/agent-skills shadcn-ui/ui tremorlabs/tremor cytoscape/cytoscape.js recharts/recharts TanStack/table pyg-team/pytorch_geometric twitter-research/tgn YingtongDou/CARE-GNN online-ml/river ContinualAI/avalanche microsoft/graphrag neo4j/neo4j-graphrag-python langchain-ai/langgraph explodinggradients/ragas mlflow/mlflow'''.split()

def get(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'FraudGraph-reference-review', 'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(request, timeout=25) as response:
        return response.read()

def review(repo):
    result = {'repository': repo, 'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        meta = json.loads(get('https://api.github.com/repos/' + repo))
        result.update({k: meta.get(k) for k in ['html_url', 'default_branch', 'pushed_at', 'archived', 'license']})
        commits = json.loads(get('https://api.github.com/repos/' + repo + '/commits?per_page=1'))
        result['commit'] = commits[0]['sha']
        result['commit_date'] = commits[0]['commit']['committer']['date']
        readme = json.loads(get('https://api.github.com/repos/' + repo + '/readme?ref=' + result['commit']))
        import base64
        result['readme'] = base64.b64decode(readme['content']).decode('utf-8', errors='replace')
        result['readme_url'] = readme['html_url']
    except Exception as exc:
        result['error'] = str(exc)
    return result

if __name__ == '__main__':
    target = Path('docs/reference-audit.json')
    target.parent.mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(review, REPOS))
    target.write_text(json.dumps(records, indent=2), encoding='utf-8')
    for item in records:
        print(item['repository'], item.get('commit', 'UNRESOLVED'), item.get('error', 'OK'))
