import os, base64, json, urllib.request, urllib.error, urllib.parse

TOKEN = os.environ["GH_PAT"]
OWNER = "guojianjun188"
REPO = "taian-chemical-ai-scenes"
API = "https://api.github.com"
HEADERS = {
    "Authorization": "Bearer " + TOKEN,
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "WorkBuddy-Scenes-Push",
}
BASE = r"C:\Users\18853\WorkBuddy\2026-12-12-10-22-33\taian-chemical-ai-scenes"

FILES = [
    ("README.md", "README.md"),
    (r"data\化工AI场景清单.csv", "data/化工AI场景清单.csv"),
    (r".github\ISSUE_TEMPLATE\scene-proposal.md", ".github/ISSUE_TEMPLATE/scene-proposal.md"),
    (r"docs\GitHub结合岗位职责应用清单.md", "docs/GitHub结合岗位职责应用清单.md"),
]


def req(method, path, data=None):
    url = API + path
    body = json.dumps(data).encode("utf-8") if data is not None else None
    r = urllib.request.Request(url, data=body, method=method, headers=HEADERS)
    if body:
        r.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(r, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))


st, info = req("GET", "/repos/%s/%s" % (OWNER, REPO))
print("REPO", st, info.get("full_name"), "private=", info.get("private"), "branch=", info.get("default_branch"))
if st != 200:
    raise SystemExit("STOP: " + str(info)[:400])

for local, remote in FILES:
    with open(os.path.join(BASE, local), "rb") as f:
        raw = f.read()
    q = urllib.parse.quote(remote)
    st, cur = req("GET", "/repos/%s/%s/contents/%s" % (OWNER, REPO, q))
    sha = cur.get("sha") if st == 200 else None
    payload = {
        "message": "初始化化工 AI 场景清单样板: " + remote,
        "content": base64.b64encode(raw).decode("ascii"),
        "branch": "main",
    }
    if sha:
        payload["sha"] = sha
    st2, res = req("PUT", "/repos/%s/%s/contents/%s" % (OWNER, REPO, q), payload)
    detail = res.get("content", {}).get("path") if isinstance(res.get("content"), dict) else res.get("message")
    print("PUSH", remote, st2, detail)

st, tree = req("GET", "/repos/%s/%s/git/trees/main?recursive=1" % (OWNER, REPO))
if st == 200:
    paths = [t["path"] for t in tree.get("tree", [])]
    print("TREE", json.dumps(paths, ensure_ascii=False))
    for _, remote in FILES:
        print("VERIFY", "OK" if remote in paths else "MISS", remote)
else:
    print("TREE_FAIL", st, str(tree)[:300])
