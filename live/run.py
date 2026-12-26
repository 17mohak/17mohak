"""Runs daily in GitHub Actions. Redraws the pictures on the `live` branch, which the profile README points at.
They stay off the default branch so the daily commit never shows up in the contributions it draws."""
import datetime as dt, json, os, pathlib, subprocess, sys, tempfile, urllib.request
import game, record

def git(*a, cwd=None, check=True):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode: sys.exit(f"git {a[0]} failed: {r.stderr}")
    return r

login = os.environ["GITHUB_REPOSITORY"].split("/")[0]
req = urllib.request.Request(os.environ["GITHUB_GRAPHQL_URL"], json.dumps({"query": record.QUERY, "variables": {"login": login}}).encode(),
                             headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=30) as r: user = json.load(r)["data"]["user"]
files = {**game.render(dt.datetime.now(dt.timezone.utc).date()), "record.svg": record.draw(user)}
who = ["-c", "user.name=" + git("log", "-1", "--format=%an").stdout.strip(), "-c", "user.email=" + git("log", "-1", "--format=%ae").stdout.strip()]

with tempfile.TemporaryDirectory() as tmp:
    tree = pathlib.Path(tmp) / "live"
    if git("ls-remote", "--exit-code", "--heads", "origin", "live", check=False).returncode == 0:
        git("fetch", "--depth=1", "origin", "live"); git("worktree", "add", "--detach", str(tree), "FETCH_HEAD")
    else:
        git("worktree", "add", "--detach", str(tree)); git("checkout", "--orphan", "first", cwd=tree)
    git("rm", "-rfq", "--ignore-unmatch", ".", cwd=tree)   # so pictures nothing draws any more go away
    for name, text in files.items(): (tree / name).write_text(text, encoding="utf8", newline="\n")
    git("add", "-A", cwd=tree)
    if git("diff", "--cached", "--quiet", cwd=tree, check=False).returncode:
        git(*who, "commit", "-qm", "Redraw the live pictures", cwd=tree); git("push", "-q", "origin", "HEAD:refs/heads/live", cwd=tree)
        print("pushed", len(files), "files")
    else: print("nothing changed")
    git("worktree", "remove", "--force", str(tree))
