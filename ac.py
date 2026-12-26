"""AtCoder 精進用ツール。使い方は README.md を参照。"""
import argparse
import ast
import json
import math
import os
import re
import subprocess
import sys
import time
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
CONTESTS = ROOT / "contests"
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


# ---------- 問題フォルダ ----------


def resolve(args):
    """`abc400 a` またはフォルダ／ファイルのパスを問題フォルダにする。"""
    if len(args) == 2:
        d = CONTESTS / args[0].lower() / args[1].lower()
    else:
        d = Path(args[0]).resolve()
        if d.is_file():
            d = d.parent
    if not (d / "main.py").exists():
        sys.exit(f"main.py がありません: {d}")
    return d


def create(contest, letter, meta, samples):
    d = CONTESTS / contest / letter
    if not (d / "main.py").exists():
        write(d / "main.py", (ROOT / "template.py").read_text(encoding="utf-8"))
    write(d / "meta.json", json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
    for i, (a, b) in enumerate(samples, 1):
        write(d / "tests" / f"{i}.in", a)
        write(d / "tests" / f"{i}.out", b)
    return d


def cmd_new(a):
    contest = a.contest.lower()
    for letter in a.letters.lower():
        if (CONTESTS / contest / letter / "main.py").exists():
            print(f"既にあります: {contest}/{letter}")
            continue
        url = f"https://atcoder.jp/contests/{contest}/tasks/{contest.replace('-', '_')}_{letter}"
        create(contest, letter, {"url": url, "timeLimit": 2000}, [("", "")])
        print(f"作成: {contest}/{letter}")


def place(data):
    """Competitive Companion の JSON から (コンテスト, 問題記号) を決める。"""
    u = urlparse(data["url"])
    m = re.fullmatch(r"/contests/([\w-]+)/tasks/(\w+)", u.path)
    if u.hostname != "atcoder.jp" or not m:
        return None
    # 古いABCはURL末尾と問題記号が食い違うので、問題名の「C - 」を優先する
    n = re.match(r"(\w+)\s*-", data.get("name", ""))
    letter = n.group(1) if n else m.group(2).rsplit("_", 1)[-1]
    return m.group(1).lower(), letter.lower()


def cmd_get(a):
    state = {"left": None}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            self.send_response(200)
            self.end_headers()
            try:
                data = json.loads(body.decode("utf-8"))
                where = place(data)
                samples = [(t["input"], t["output"]) for t in data["tests"]]
            except (ValueError, KeyError, TypeError, AttributeError):
                print("読めないデータを受け取ったので無視しました。")
                return
            if where is None:
                print(f"AtCoderの問題ではないので無視しました: {data['url']}")
            else:
                meta = {k: data.get(k) for k in ("name", "url", "timeLimit", "interactive")}
                create(*where, meta, samples)
                print(f"受信: {'/'.join(where)}  サンプル{len(samples)}件")
            if state["left"] is None:
                state["left"] = (data.get("batch") or {}).get("size", 1)
            state["left"] -= 1

        def log_message(self, *_):
            pass

    server = HTTPServer(("127.0.0.1", CONFIG["port"]), Handler)
    server.timeout = 0.5
    print("待機中です。ブラウザで問題かコンテストのページを開き、Competitive Companion の＋を押してください。")
    print("中止は Ctrl+C です。")
    try:
        while state["left"] is None or state["left"] > 0:
            server.handle_request()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


# ---------- ライブラリの埋め込み ----------


def bundle(path):
    """`from lib.xxx import ...` と `from my.xxx import ...` を、そのファイルの中身に置き換えたソースを返す。"""
    done = set()

    def expand(p):
        src = p.read_text(encoding="utf-8")
        lines = src.splitlines()
        for node in reversed(ast.parse(src).body):
            if isinstance(node, ast.Import) and any(
                x.name.split(".")[0] in ("lib", "my") for x in node.names
            ):
                sys.exit(f"{p.name}:{node.lineno} 「from lib.xxx import 名前」の形で書いてください。")
            if not isinstance(node, ast.ImportFrom) or not (node.module or "").startswith(("lib.", "my.")):
                continue
            if any(x.asname or x.name == "*" for x in node.names):
                sys.exit(f"{p.name}:{node.lineno} lib と my の import では as と * を使えません。")
            name = node.module.replace(".", "/")
            target = ROOT / f"{name}.py"
            if not target.exists():
                sys.exit(f"{p.name}:{node.lineno} {name}.py がありません。")
            lines[node.lineno - 1 : node.end_lineno] = [("\0", name, target)]
        out = []
        for line in lines:
            if isinstance(line, str):
                out.append(line)
                continue
            _, name, target = line
            if name not in done:
                done.add(name)
                out += [f"# --- {name}.py ---", *expand(target), f"# --- end {name} ---"]
        return out

    body = expand(path)
    uses_lib = any(name.startswith("lib/") for name in done)
    if uses_lib and CONFIG["library_url"]:
        body.insert(0, f"# library: {CONFIG['library_url']}")
    return "\n".join(body) + "\n", uses_lib


# ---------- 実行と判定 ----------


def same(got, want, eps):
    g, w = got.split(), want.split()
    if eps is None or len(g) != len(w):
        return g == w
    for x, y in zip(g, w):
        if x == y:
            continue
        try:
            if not math.isclose(float(x), float(y), rel_tol=eps, abs_tol=eps):
                return False
        except ValueError:
            return False
    return True


def run(path, text, limit):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    t = time.perf_counter()
    try:
        r = subprocess.run(
            [sys.executable, str(path)],
            input=text.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=limit, env=env,
        )
    except subprocess.TimeoutExpired:
        return None, "", limit, ""
    out = r.stdout.decode("utf-8", "replace")
    return r.returncode, out, time.perf_counter() - t, r.stderr.decode("utf-8", "replace")


def show(title, text, limit=1500):
    print(f"--- {title} ---")
    print(text[:limit].rstrip("\n") + ("\n...(省略)" if len(text) > limit else ""))


def load_meta(d):
    p = d / "meta.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def judge(d, eps):
    """提出するものと同じ埋め込み済みコードで全サンプルを試す。"""
    code, _ = bundle(d / "main.py")
    target = d / ".build" / "main.py"
    write(target, code)
    tl = (load_meta(d).get("timeLimit") or 2000) / 1000
    total = ok = 0
    for fin in sorted((d / "tests").glob("*.in"), key=lambda p: (len(p.stem), p.stem)):
        text = fin.read_text(encoding="utf-8")
        if not text.strip():
            continue
        total += 1
        rc, out, sec, err = run(target, text, tl * 2 + 1)
        fout = fin.with_suffix(".out")
        want = fout.read_text(encoding="utf-8") if fout.exists() else None
        if rc is None:
            verdict = "TLE"
        elif rc != 0:
            verdict = "RE"
        elif want is None:
            verdict = "??"
        else:
            verdict = "AC" if same(out, want, eps) else "WA"
        if verdict == "AC" and sec > tl:
            verdict = "TLE"
        print(f"[{verdict}] {fin.stem}  {sec * 1000:.0f} ms")
        if verdict == "AC":
            ok += 1
            continue
        if verdict != "TLE":
            show("入力", text)
            show("あなたの出力", out)
            if want is not None:
                show("正解", want)
        if err:
            show("エラー出力", err[-1500:])
    if total == 0:
        print("サンプルがありません。tests/1.in と tests/1.out に貼り付けてください。")
    else:
        print(f"{ok}/{total} 件 AC")
    return total > 0 and ok == total


def cmd_test(a):
    sys.exit(0 if judge(resolve(a.problem), a.eps) else 1)


def cmd_stress(a):
    """gen.py（引数はシード）、naive.py（愚直解）、main.py を突き合わせる。"""
    d = resolve(a.problem)
    for f in ("gen.py", "naive.py"):
        if not (d / f).exists():
            sys.exit(f"{f} を {d} に作ってください。")
    targets = []
    for f in ("main.py", "naive.py"):
        targets.append(d / ".build" / f)
        write(targets[-1], bundle(d / f)[0])
    for seed in range(a.count):
        g = subprocess.run(
            [sys.executable, str(d / "gen.py"), str(seed)], stdout=subprocess.PIPE
        )
        if g.returncode:
            sys.exit("gen.py が失敗しました。")
        text = g.stdout.decode("utf-8").replace("\r\n", "\n")
        x, y = (run(t, text, 10) for t in targets)
        if y[0] != 0:
            show("入力", text)
            sys.exit("naive.py が失敗しました。")
        if x[0] != 0 or not same(x[1], y[1], a.eps):
            write(d / "tests" / "stress.in", text)
            write(d / "tests" / "stress.out", y[1])
            print(f"食い違いを発見（シード{seed}）。tests/stress.in に保存しました。")
            show("入力", text)
            show("main.py", x[1] if x[0] == 0 else "実行時エラーまたは時間切れ")
            show("naive.py", y[1])
            sys.exit(1)
    print(f"{a.count}件すべて一致しました。")


# ---------- 提出準備 ----------


def copy(path):
    if sys.platform == "win32":
        # clip.exe は日本語コメントが化けることがあるため PowerShell を使う
        quoted = str(path).replace("'", "''")
        script = f"Get-Content -Raw -Encoding UTF8 -LiteralPath '{quoted}' | Set-Clipboard"
        cmd = ["powershell", "-NoProfile", "-Command", script]
    elif sys.platform == "darwin":
        cmd = ["pbcopy"]
    else:
        cmd = ["xclip", "-selection", "clipboard"]
    try:
        return subprocess.run(cmd, input=path.read_bytes()).returncode == 0
    except OSError:
        return False


def is_public(url):
    """ログインなしで見られるURLか。非公開のGitHubリポジトリは404になる。"""
    if not url:
        return False
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            return r.status == 200
    except (OSError, ValueError):
        return False


def cmd_submit(a):
    d = resolve(a.problem)
    if not judge(d, a.eps) and not a.force:
        sys.exit("サンプルが通っていないので止めました。それでも進めるなら --force を付けてください。")
    _, uses_lib = bundle(d / "main.py")
    out = d / ".build" / "main.py"
    if uses_lib and not is_public(CONFIG["library_url"]):
        print("注意: lib を使っていますが、library_url の公開を確認できませんでした。")
        print("      開催中のABC/ARC/AGCには提出しないでください（理由は README.md）。")
    print("コードをコピーしました。" if copy(out) else f"コピーできませんでした。{out} を使ってください。")
    m = re.search(r"/contests/([\w-]+)/tasks/(\w+)", load_meta(d).get("url") or "")
    if m:
        url = f"https://atcoder.jp/contests/{m[1]}/submit?taskScreenName={m[2]}"
        print(f"提出ページ: {url}\n言語は PyPy を選んで貼り付けてください。")
        if not a.no_open:
            webbrowser.open(url)


def console_encoding():
    """画面の文字コード。PyPyは日本語Windowsのコンソール（cp932）に自動で合わせてくれない。"""
    if sys.platform != "win32":
        return "utf-8"
    import ctypes

    cp = ctypes.windll.kernel32.GetConsoleOutputCP()
    return f"cp{cp}" if cp else "utf-8"


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding=console_encoding(), errors="replace")
    p = argparse.ArgumentParser(prog="ac")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("get", help="ブラウザ拡張から問題とサンプルを受け取る")
    c.set_defaults(f=cmd_get)
    c = sub.add_parser("new", help="空の問題フォルダを作る")
    c.add_argument("contest")
    c.add_argument("letters", nargs="?", default="abcdefg")
    c.set_defaults(f=cmd_new)
    for name, f, h in (
        ("test", cmd_test, "サンプルを試す"),
        ("submit", cmd_submit, "提出用コードをコピーして提出ページを開く"),
        ("stress", cmd_stress, "愚直解とランダムに突き合わせる"),
    ):
        c = sub.add_parser(name, help=h)
        c.add_argument("problem", nargs="+", help="abc400 a またはフォルダのパス")
        c.add_argument("--eps", type=float, help="小数の許容誤差（例 1e-6）")
        c.set_defaults(f=f)
        if name == "submit":
            c.add_argument("--force", action="store_true")
            c.add_argument("--no-open", action="store_true")
        if name == "stress":
            c.add_argument("--count", type=int, default=200)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
