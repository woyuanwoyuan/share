#!/usr/bin/env python3
"""Upload the current repository to GitHub without relying on git HTTPS.

The uploader commits the working tree locally, then creates the exact same
commit objects through GitHub's REST Git Data API. This device can reach
api.github.com reliably even when github.com's Git HTTPS endpoint stalls.

Usage:
    python scripts/github_upload.py upload [--message TEXT] [--repo OWNER/NAME]
    python scripts/github_upload.py status
    python scripts/github_upload.py login --start
    python scripts/github_upload.py login --finish [--wait SECONDS]

The GitHub token is kept in .git/github-upload-token (never committed).
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

API = "https://api.github.com"
GITHUB = "https://github.com"
CLIENT_ID = "178c6fc778ccc68e1d6a"
DEFAULT_REPO = "woyuanwoyuan/share"
DEFAULT_BRANCH = "main"
SCOPE = "repo"
MAX_BLOB_BYTES = 100 * 1024 * 1024
TOKEN_FILE = "github-upload-token"
DEVICE_FILE = "github-upload-device.json"
ROOT = ""
GIT_DIR = ""


class UploadError(RuntimeError):
    pass


class ApiError(UploadError):
    def __init__(self, status, message, method="GET", path=""):
        self.status = status
        self.message = message
        super().__init__(f"{method} {path} -> HTTP {status}: {message}")


def _git_run(args, *, env=None, input_data=None, cwd=None):
    proc_env = os.environ.copy()
    if env:
        proc_env.update(env)
    return subprocess.run(
        ["git", *args],
        cwd=cwd or ROOT,
        input=input_data,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=proc_env,
    )


def git(*args, env=None, input_data=None, check=True):
    cp = _git_run(args, env=env, input_data=input_data)
    if check and cp.returncode != 0:
        raise UploadError(
            f"git {' '.join(args)} failed: "
            + cp.stderr.decode("utf-8", "replace").strip()
        )
    return cp.stdout.decode("utf-8", "replace").strip()


def git_bytes(*args):
    cp = _git_run(args)
    if cp.returncode != 0:
        raise UploadError(
            f"git {' '.join(args)} failed: "
            + cp.stderr.decode("utf-8", "replace").strip()
        )
    return cp.stdout


def git_optional(*args):
    cp = _git_run(args)
    if cp.returncode != 0:
        return None
    return cp.stdout.decode("utf-8", "replace").strip()


def init_context(directory):
    global ROOT, GIT_DIR
    directory = os.path.abspath(directory)
    if not os.path.isdir(directory):
        raise UploadError(f"目录不存在：{directory}")
    os.chdir(directory)
    cp = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if cp.returncode != 0:
        raise UploadError(
            "当前目录不是 Git 仓库。请先在这个目录执行 git init 并配置 origin，"
            "或在本工作区运行上传脚本。"
        )
    ROOT = cp.stdout.decode("utf-8", "replace").strip()
    git_dir = subprocess.run(
        ["git", "-C", ROOT, "rev-parse", "--git-dir"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if git_dir.returncode != 0:
        raise UploadError("无法定位 .git 目录。")
    GIT_DIR = os.path.abspath(os.path.join(ROOT, git_dir.stdout.decode("utf-8", "replace").strip()))


def token_path():
    return os.path.join(GIT_DIR, TOKEN_FILE)


def device_path():
    return os.path.join(GIT_DIR, DEVICE_FILE)


def read_token():
    env_token = os.environ.get("GITHUB_TOKEN", "").strip()
    if env_token:
        return env_token
    path = token_path()
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            token = f.read().strip()
        if token:
            return token
    raise UploadError(
        "未找到 GitHub 授权 token。先运行 "
        "`python scripts/github_upload.py login --start`，"
        "把返回的代码交给用户确认，再运行 `login --finish`。"
    )


def write_secret(path, content):
    # hostfs may not support chmod; the file is inside .git and never written
    # to the work tree or Git history.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, content.encode("utf-8"))
    finally:
        os.close(fd)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def _request_json(
    url,
    method="GET",
    payload=None,
    *,
    token=None,
    form=False,
    timeout=45,
    retries=4,
    absolute_url=False,
):
    last = None
    for attempt in range(1, retries + 1):
        if payload is None:
            body = None
        elif form:
            body = urllib.parse.urlencode(payload).encode("utf-8")
        else:
            body = json.dumps(payload).encode("utf-8")
        headers = {
            "Accept": "application/json",
            "User-Agent": "dsh-github-upload",
        }
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if payload is not None:
            headers["Content-Type"] = (
                "application/x-www-form-urlencoded" if form else "application/json"
            )
        request = urllib.request.Request(url, data=body, method=method, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                raw = response.read()
                if not raw:
                    return None
                return json.loads(raw.decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", "replace")
            try:
                data = json.loads(raw)
                message = data.get("message") or raw
            except Exception:
                message = raw
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries:
                last = ApiError(exc.code, message[:500], method, url)
                time.sleep(2 * attempt)
                continue
            raise ApiError(exc.code, message[:800], method, url) from None
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = exc
            if attempt < retries:
                time.sleep(2 * attempt)
                continue
            raise UploadError(f"网络请求失败：{method} {url}: {exc}") from None
    raise UploadError(f"网络请求失败：{last}")


def api(method, path, payload=None, *, token=None, timeout=45):
    return _request_json(
        API + path,
        method,
        payload,
        token=token,
        timeout=timeout,
    )


def repo_info(token, repo):
    try:
        return api("GET", f"/repos/{repo}", token=token)
    except ApiError as exc:
        if exc.status == 404:
            raise UploadError(
                f"仓库 {repo} 不存在，或当前 GitHub 账号无权访问。"
            ) from None
        if exc.status == 401:
            raise UploadError("GitHub token 无效或已过期，请重新运行 login。") from None
        raise


def api_user(token):
    try:
        return api("GET", "/user", token=token)
    except ApiError as exc:
        if exc.status == 401:
            raise UploadError("GitHub token 无效或已过期，请重新运行 login。") from None
        raise


def current_branch():
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    if branch == "HEAD":
        raise UploadError("当前处于 detached HEAD，无法确定要上传的分支。")
    return branch


def remote_branch_sha(token, repo, branch):
    path = f"/repos/{repo}/git/ref/heads/{urllib.parse.quote(branch, safe='')}"
    try:
        ref = api("GET", path, token=token)
        return ref["object"]["sha"]
    except ApiError as exc:
        if exc.status == 409 and "empty" in exc.message.lower():
            return None
        if exc.status == 404:
            # A missing ref can mean an empty repository or a missing branch.
            try:
                api("GET", f"/repos/{repo}/commits?per_page=1", token=token)
            except ApiError as inner:
                if inner.status == 409 or "empty" in inner.message.lower():
                    return None
            raise UploadError(
                f"远端分支 {branch} 不存在（仓库不是空仓库）。"
            ) from None
        raise


def get_commit_object(token, repo, sha):
    return api("GET", f"/repos/{repo}/git/commits/{sha}", token=token)


def list_tree(token, repo, tree_sha):
    res = api(
        "GET",
        f"/repos/{repo}/git/trees/{tree_sha}?recursive=1",
        token=token,
    )
    return res.get("tree", [])


def remote_blob_set(token, repo, commit_sha):
    try:
        commit = get_commit_object(token, repo, commit_sha)
        tree_sha = commit["tree"]["sha"]
        return {
            entry["sha"]
            for entry in list_tree(token, repo, tree_sha)
            if entry.get("type") == "blob"
        }
    except (ApiError, KeyError):
        # Existing blobs are an optimization only; uploads work without them.
        return set()


def parse_commit(sha):
    raw = git_bytes("cat-file", "commit", sha)
    if b"\n\n" not in raw:
        raise UploadError(f"无法解析提交 {sha}")
    header, message = raw.split(b"\n\n", 1)
    tree_sha = None
    parents = []
    author = None
    committer = None
    for line in header.splitlines():
        if line.startswith(b"tree "):
            tree_sha = line[5:].decode()
        elif line.startswith(b"parent "):
            parents.append(line[7:].decode())
        elif line.startswith(b"author "):
            author = parse_ident(line[7:])
        elif line.startswith(b"committer "):
            committer = parse_ident(line[10:])
        elif line.startswith(b"gpgsig "):
            raise UploadError(
                f"提交 {sha[:7]} 带 GPG 签名，当前上传脚本不重建签名提交。"
            )
        else:
            raise UploadError(
                f"提交 {sha[:7]} 含不支持的头部字段："
                + line.decode("utf-8", "replace")[:80]
            )
    if not tree_sha or not author or not committer:
        raise UploadError(f"提交 {sha[:7]} 信息不完整。")
    return {
        "sha": sha,
        "tree": tree_sha,
        "parents": parents,
        "author": author,
        "committer": committer,
        "message": message.decode("utf-8"),
    }


def parse_ident(value):
    m = re.match(rb"^(.*) <([^>]*)> (\d+) ([+-]\d{4})$", value)
    if not m:
        raise UploadError("无法解析 Git 提交者信息。")
    return {
        "name": m.group(1).decode("utf-8"),
        "email": m.group(2).decode("utf-8"),
        "timestamp": int(m.group(3)),
        "tz": m.group(4).decode(),
    }


def iso_date(ident, use_utc):
    if use_utc:
        return datetime.fromtimestamp(
            ident["timestamp"], timezone.utc
        ).strftime("%Y-%m-%dT%H:%M:%SZ")
    tz = ident["tz"]
    sign = 1 if tz.startswith("+") else -1
    offset = sign * (int(tz[1:3]) * 3600 + int(tz[3:5]) * 60)
    dt = datetime.fromtimestamp(ident["timestamp"], timezone.utc).replace(tzinfo=None)
    return (
        (dt + timedelta(seconds=offset)).strftime("%Y-%m-%dT%H:%M:%S")
        + tz[:3]
        + ":"
        + tz[3:]
    )


def tree_entries(commit_sha):
    raw = git_bytes("ls-tree", "-r", "-z", commit_sha)
    entries = []
    for rec in raw.split(b"\0"):
        if not rec:
            continue
        meta, path = rec.split(b"\t", 1)
        mode, typ, sha = meta.decode().split()
        if typ != "blob":
            raise UploadError(
                f"无法上传非文件条目（{typ}）：{path.decode('utf-8', 'replace')}"
            )
        entries.append({
            "path": path.decode("utf-8"),
            "mode": mode,
            "sha": sha,
        })
    return entries


def ensure_blob(token, repo, sha, existing_blobs):
    if sha in existing_blobs:
        return
    data = git_bytes("cat-file", "blob", sha)
    if len(data) > MAX_BLOB_BYTES:
        raise UploadError(f"文件超过 GitHub 100MB 限制（blob {sha[:10]}）。")
    res = api(
        "POST",
        f"/repos/{repo}/git/blobs",
        {
            "content": base64.b64encode(data).decode("ascii"),
            "encoding": "base64",
        },
        token=token,
    )
    if res.get("sha") != sha:
        raise UploadError(
            f"GitHub 返回的 blob SHA 不一致：local={sha} remote={res.get('sha')}"
        )
    existing_blobs.add(sha)


def create_tree(token, repo, entries, existing_blobs):
    root = {}
    for entry in entries:
        node = root
        parts = entry["path"].split("/")
        for part in parts[:-1]:
            node = node.setdefault(part, {})
        node[parts[-1]] = ("file", entry)

    def walk(node):
        api_entries = []
        for name, value in node.items():
            if isinstance(value, dict):
                child = walk(value)
                api_entries.append({
                    "path": name,
                    "mode": "040000",
                    "type": "tree",
                    "sha": child,
                })
            else:
                _, entry = value
                ensure_blob(token, repo, entry["sha"], existing_blobs)
                api_entries.append({
                    "path": name,
                    "mode": entry["mode"],
                    "type": "blob",
                    "sha": entry["sha"],
                })
        res = api(
            "POST",
            f"/repos/{repo}/git/trees",
            {"tree": api_entries},
            token=token,
        )
        return res["sha"]

    return walk(root)


def create_commit_exact(token, repo, commit, tree_sha):
    messages = [("as-is", commit["message"])]
    if commit["message"].rstrip("\n") != commit["message"]:
        messages.append(("strip-trailing-newline", commit["message"].rstrip("\n")))
    for message_label, message in messages:
        for utc in (False, True):
            payload = {
                "tree": tree_sha,
                "parents": commit["parents"],
                "message": message,
                "author": {
                    "name": commit["author"]["name"],
                    "email": commit["author"]["email"],
                    "date": iso_date(commit["author"], utc),
                },
                "committer": {
                    "name": commit["committer"]["name"],
                    "email": commit["committer"]["email"],
                    "date": iso_date(commit["committer"], utc),
                },
            }
            res = api(
                "POST",
                f"/repos/{repo}/git/commits",
                payload,
                token=token,
            )
            if res.get("sha") == commit["sha"]:
                return
    raise UploadError(
        f"GitHub 创建的提交 SHA 与本地不一致（本地 {commit['sha']}）。"
        "拒绝更新远端分支。"
    )


def bootstrap_empty_repo(token, repo, branch):
    entries = tree_entries("HEAD")
    chosen = next(
        (entry for entry in entries if entry["path"] == ".gitignore"),
        entries[0] if entries else None,
    )
    if chosen:
        path = chosen["path"]
        content = git_bytes("cat-file", "blob", chosen["sha"])
    else:
        path = ".github-upload-bootstrap"
        content = b"bootstrap\n"
    res = api(
        "PUT",
        f"/repos/{repo}/contents/{urllib.parse.quote(path, safe='/')}",
        {
            "message": "chore: initialize repository",
            "content": base64.b64encode(content).decode("ascii"),
            "branch": branch,
        },
        token=token,
    )
    return res.get("commit", {}).get("sha")


def file_size(blob_sha):
    cp = _git_run(["cat-file", "-s", blob_sha])
    if cp.returncode != 0:
        raise UploadError(f"无法读取 blob 大小：{blob_sha}")
    return int(cp.stdout.decode().strip())


def check_file_sizes(commits):
    seen = set()
    for commit_sha in commits:
        for entry in tree_entries(commit_sha):
            if entry["sha"] in seen:
                continue
            seen.add(entry["sha"])
            size = file_size(entry["sha"])
            if size > MAX_BLOB_BYTES:
                raise UploadError(
                    f"文件 {entry['path']} 为 {size / 1024 / 1024:.1f}MB，"
                    "超过 GitHub 单文件 100MB 限制。请先把它加入 .gitignore。"
                )


def ensure_identity(token):
    name = git_optional("config", "--get", "user.name")
    email = git_optional("config", "--get", "user.email")
    if name and email:
        return name, email
    user = api_user(token)
    name = name or user["login"]
    email = email or f"{user['id']}+{user['login']}@users.noreply.github.com"
    return name, email


def cmd_status(args):
    token = read_token()
    user = api_user(token)
    info = repo_info(token, args.repo)
    branch = args.branch
    remote_sha = remote_branch_sha(token, args.repo, branch)
    local_head = git_optional("rev-parse", "HEAD")
    tracking = git_optional("rev-parse", f"refs/remotes/origin/{branch}")
    print(f"账号：{user.get('login')}")
    print(f"仓库：{info.get('full_name')}（{'private' if info.get('private') else 'public'}）")
    print(f"分支：{branch}")
    print(f"推送权限：{'yes' if info.get('permissions', {}).get('push') else 'no'}")
    print(f"本地 HEAD：{local_head or '(无提交)'}")
    print(f"远端 HEAD：{remote_sha or '(空仓库)'}")
    print(f"本地跟踪：{tracking or '(未设置)'}")
    pending = git_optional("status", "--porcelain")
    print(f"未提交改动：{'yes' if pending else 'no'}")
    if remote_sha and tracking and remote_sha != tracking:
        print("注意：远端分支与本地跟踪引用不一致，upload 会拒绝覆盖。")
    elif remote_sha and tracking and local_head and remote_sha != local_head:
        print("注意：本地有尚未上传的提交。")


def cmd_login(args):
    if args.start and args.finish:
        raise UploadError("login 用 --start 或 --finish，不要同时使用。")
    if not args.start and not args.finish:
        raise UploadError("login 需要 --start 或 --finish。")
    if args.start:
        payload = {
            "client_id": CLIENT_ID,
            "scope": SCOPE,
        }
        res = _request_json(
            GITHUB + "/login/device/code",
            "POST",
            payload,
            form=True,
            timeout=60,
            retries=3,
        )
        if "device_code" not in res:
            raise UploadError(
                f"无法获取设备登录码：{res.get('error')} {res.get('error_description', '')}"
            )
        state = {
            "device_code": res["device_code"],
            "user_code": res["user_code"],
            "verification_uri": res.get("verification_uri", "https://github.com/login/device"),
            "interval": int(res.get("interval", 5)),
            "expires_in": int(res.get("expires_in", 900)),
            "created_at": int(time.time()),
            "client_id": CLIENT_ID,
            "scope": SCOPE,
        }
        write_secret(device_path(), json.dumps(state, indent=2))
        print("请打开：" + state["verification_uri"])
        print("输入一次性代码：" + state["user_code"])
        print("代码约 " + str(state["expires_in"] // 60) + " 分钟内有效。")
        print("用户确认后运行：python scripts/github_upload.py login --finish")
        return
    if not os.path.exists(device_path()):
        raise UploadError("没有待完成的设备登录。请先运行 login --start。")
    with open(device_path(), "r", encoding="utf-8") as f:
        state = json.load(f)
    deadline = time.time() + max(0, args.wait)
    interval = int(state.get("interval", 5))
    token = None
    while True:
        payload = {
            "client_id": state.get("client_id", CLIENT_ID),
            "device_code": state["device_code"],
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
        }
        res = _request_json(
            GITHUB + "/login/oauth/access_token",
            "POST",
            payload,
            form=True,
            timeout=45,
            retries=3,
        )
        if res.get("access_token"):
            token = res["access_token"]
            break
        error = res.get("error")
        if error == "authorization_pending":
            if time.time() >= deadline:
                print("尚未收到授权。请在浏览器完成授权后再运行 login --finish。")
                return
            time.sleep(interval)
            continue
        if error == "slow_down":
            interval += 5
            if time.time() >= deadline:
                print("尚未收到授权。请在浏览器完成授权后再运行 login --finish。")
                return
            time.sleep(interval)
            continue
        raise UploadError(
            f"GitHub 设备登录未完成：{error} {res.get('error_description', '')}"
        )
    write_secret(token_path(), token)
    try:
        os.unlink(device_path())
    except OSError:
        pass
    user = api_user(token)
    print(f"登录成功：{user.get('login')}")
    print(f"token 已保存到 {token_path()}（不会提交到 Git）。")


def cmd_upload(args):
    token = read_token()
    user = api_user(token)
    info = repo_info(token, args.repo)
    if not info.get("permissions", {}).get("push"):
        raise UploadError("当前 GitHub token 对该仓库没有推送权限。")
    branch = args.branch
    local_branch = current_branch()
    if local_branch != branch:
        raise UploadError(
            f"当前本地分支是 {local_branch}，要上传的是 {branch}。请先切换分支。"
        )
    remote_sha = remote_branch_sha(token, args.repo, branch)
    tracking = git_optional("rev-parse", f"refs/remotes/origin/{branch}")
    local_head = git_optional("rev-parse", "HEAD")

    if remote_sha:
        if not tracking:
            if local_head != remote_sha:
                raise UploadError(
                    "本地没有 origin/" + branch + " 跟踪引用，且本地 HEAD 与远端不一致。"
                )
            git("update-ref", f"refs/remotes/origin/{branch}", remote_sha)
            tracking = remote_sha
        if tracking != remote_sha:
            if local_head == remote_sha:
                # The previous upload may have updated the remote and then
                # been interrupted before the local tracking ref was written.
                git("update-ref", f"refs/remotes/origin/{branch}", remote_sha)
                tracking = remote_sha
            else:
                raise UploadError(
                    "远端分支与本地跟踪引用不一致（可能被其他设备更新）。"
                    "请先同步/核对后再上传；为避免覆盖，脚本不会强制推送。"
                )
        if local_head and local_head != remote_sha:
            ancestor = _git_run(["merge-base", "--is-ancestor", remote_sha, "HEAD"])
            if ancestor.returncode != 0:
                raise UploadError(
                    "本地提交历史与远端分叉，无法安全快速前进。请先同步。"
                )

    identity_name, identity_email = ensure_identity(token)
    commit_env = {
        "GIT_AUTHOR_NAME": identity_name,
        "GIT_AUTHOR_EMAIL": identity_email,
        "GIT_COMMITTER_NAME": identity_name,
        "GIT_COMMITTER_EMAIL": identity_email,
    }

    git("add", "-A")
    staged = _git_run(["diff", "--cached", "--quiet"])
    if staged.returncode == 1:
        message = args.message or (
            "Upload from DSH " + datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S")
        )
        git("commit", "-m", message, env=commit_env)
        print("已创建提交：" + message)
    elif staged.returncode not in (0, 1):
        raise UploadError(
            "git diff --cached failed: "
            + staged.stderr.decode("utf-8", "replace").strip()
        )

    if remote_sha:
        chain = git("rev-list", "--reverse", f"{remote_sha}..HEAD").splitlines()
    else:
        chain = git("rev-list", "--reverse", "HEAD").splitlines()

    if not chain:
        if remote_sha and local_head == remote_sha:
            print("没有需要上传的变更。")
            return
        raise UploadError("没有可上传的提交，但本地与远端状态不正常。")

    # Refuse merge commits in the new range; linear history is how the
    # uploader can reproduce commits exactly.
    for index, commit_sha in enumerate(chain):
        parsed = parse_commit(commit_sha)
        if len(parsed["parents"]) > 1:
            raise UploadError("待上传提交包含合并提交，当前脚本只支持线性历史。")
        if remote_sha:
            expected_parent = remote_sha if index == 0 else chain[index - 1]
            if parsed["parents"] != [expected_parent]:
                raise UploadError(
                    f"提交 {commit_sha[:7]} 的父提交与预期不一致，拒绝上传。"
                )
        else:
            expected_parent = None if index == 0 else chain[index - 1]
            if parsed["parents"] != ([] if expected_parent is None else [expected_parent]):
                raise UploadError(
                    f"提交 {commit_sha[:7]} 的父提交与预期不一致，拒绝上传。"
                )

    check_file_sizes(chain)

    existing_blobs = set()
    empty_repo = remote_sha is None
    if remote_sha:
        existing_blobs = remote_blob_set(token, args.repo, remote_sha)
    else:
        bootstrap_empty_repo(token, args.repo, branch)
        print("远端为空仓库，已创建初始化基线。")

    created = []
    for commit_sha in chain:
        parsed = parse_commit(commit_sha)
        entries = tree_entries(commit_sha)
        tree_sha = create_tree(token, args.repo, entries, existing_blobs)
        create_commit_exact(token, args.repo, parsed, tree_sha)
        created.append(commit_sha)
        print(f"已上传提交：{commit_sha[:7]}")

    final_sha = chain[-1]
    if empty_repo:
        api(
            "PATCH",
            f"/repos/{args.repo}/git/refs/heads/{urllib.parse.quote(branch, safe='')}",
            {"sha": final_sha, "force": True},
            token=token,
        )
    else:
        api(
            "PATCH",
            f"/repos/{args.repo}/git/refs/heads/{urllib.parse.quote(branch, safe='')}",
            {"sha": final_sha, "force": False},
            token=token,
        )
    remote_now = api(
        "GET",
        f"/repos/{args.repo}/commits/{urllib.parse.quote(branch, safe='')}",
        token=token,
    )
    if remote_now.get("sha") != final_sha:
        raise UploadError(
            f"上传后远端 SHA 不一致：期望 {final_sha}，实际 {remote_now.get('sha')}"
        )
    git("update-ref", f"refs/remotes/origin/{branch}", final_sha)
    print(f"上传完成：{len(created)} 个提交")
    print(f"远端分支：{info.get('full_name')}@{branch} -> {final_sha}")
    print(f"GitHub：{GITHUB}/{args.repo}/commit/{final_sha}")


def build_parser():
    parser = argparse.ArgumentParser(
        description="Commit and upload the current Git repository to GitHub via API."
    )
    parser.add_argument("--dir", default=".", help="要上传的 Git 仓库目录（默认当前目录）")
    sub = parser.add_subparsers(dest="command", required=True)

    upload = sub.add_parser("upload", help="提交并上传当前改动")
    upload.add_argument("--repo", default=DEFAULT_REPO)
    upload.add_argument("--branch", default=DEFAULT_BRANCH)
    upload.add_argument("--message", default=None)
    upload.set_defaults(func=cmd_upload)

    status = sub.add_parser("status", help="查看认证、仓库和本地/远端状态")
    status.add_argument("--repo", default=DEFAULT_REPO)
    status.add_argument("--branch", default=DEFAULT_BRANCH)
    status.set_defaults(func=cmd_status)

    login = sub.add_parser("login", help="GitHub 设备登录")
    login.add_argument("--start", action="store_true")
    login.add_argument("--finish", action="store_true")
    login.add_argument("--wait", type=int, default=0)
    login.set_defaults(func=cmd_login)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        init_context(args.dir)
        args.func(args)
        return 0
    except ApiError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    except UploadError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
