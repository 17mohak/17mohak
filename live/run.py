"""Runs in GitHub Actions. Updates the `live` branch, which holds the pictures the profile README points at.
Keeping them off the default branch means the game never adds to the contribution graph it sits next to."""
import datetime as dt, json, os, pathlib, random, subprocess, sys, tempfile, time, urllib.request
import game, record

REPO, EVENT = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_EVENT_NAME"]
API, GRAPHQL = os.environ["GITHUB_API_URL"], os.environ["GITHUB_GRAPHQL_URL"]
today = dt.datetime.now(dt.timezone.utc).date().isoformat()

def call(method, url, body):
    req = urllib.request.Request(url, json.dumps(body).encode(), method=method, headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read() or b"{}")

def git(*a, cwd=None, check=True):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode: sys.exit(f"git {a[0]} failed: {r.stderr}")
    return r

def update(change, extra):
    """Apply `change` to the newest state and push. If another run got there first, start again from its result."""
    who = ["-c", f"user.name={git('log', '-1', '--format=%an').stdout.strip()}", "-c", f"user.email={git('log', '-1', '--format=%ae').stdout.strip()}"]
    for attempt in range(12):
        with tempfile.TemporaryDirectory() as tmp:
            tree = pathlib.Path(tmp) / "live"
            exists = git("ls-remote", "--exit-code", "--heads", "origin", "live", check=False).returncode == 0
            if exists:
                git("fetch", "--depth=1", "origin", "live"); git("worktree", "add", "--detach", str(tree), "FETCH_HEAD")
                state = json.loads((tree / "state.json").read_text(encoding="utf8"))
            else:
                git("worktree", "add", "--detach", str(tree)); git("checkout", "--orphan", f"seed{os.getpid()}", cwd=tree); git("rm", "-rfq", ".", cwd=tree)
                state = {}
            try:
                state = game.upgrade(state, today); result = change(state); files = {**game.render(state), **extra}
                for old in tree.iterdir():   # clear out pictures nothing draws any more; the record is only redrawn daily
                    if old.name not in {*files, ".git", "record.svg"}: old.unlink()
                for name, text in files.items(): (tree / name).write_text(text, encoding="utf8", newline="\n")
                git("add", "-A", cwd=tree)
                if git("diff", "--cached", "--quiet", cwd=tree, check=False).returncode == 0: return result
                git(*who, "commit", "-qm", "Update the live pictures", cwd=tree)
                if git("push", "-q", "origin", "HEAD:refs/heads/live", cwd=tree, check=False).returncode == 0: return result
            finally:
                git("worktree", "remove", "--force", str(tree), check=False)
        time.sleep(random.uniform(.3, 1.5) * (attempt + 1))
    sys.exit("could not push after 12 tries")

if EVENT == "issues":
    issue = json.loads(pathlib.Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf8"))["issue"]
    def change(state):
        reply = game.play(state, issue["user"]["login"], issue["title"], issue["number"])   # judge against the player they saw,
        game.advance(state, today)   # then catch up if the daily run is late
        return reply
    reply = update(change, {})
    here = f"{API}/repos/{REPO}/issues/{issue['number']}"
    call("POST", f"{here}/comments", {"body": reply}); call("PATCH", here, {"state": "closed", "state_reason": "completed"})
else:
    user = call("POST", GRAPHQL, {"query": record.QUERY, "variables": {"login": REPO.split("/")[0]}})["data"]["user"]
    update(lambda state: game.advance(state, today), {"record.svg": record.draw(user)})
