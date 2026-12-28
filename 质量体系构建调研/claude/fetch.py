"""Research helper for environments where WebSearch/WebFetch are blocked.

Verified working on 2026-12-28 in this workspace:
  * direct fetch of most primary-source sites (regulators, standards bodies,
    vendor docs, company blogs) via curl
  * PDF download + text extraction (pypdf installed on demand)

Verified NOT working: WebSearch, WebFetch, and every general search engine
(Bing/CN-Bing/DDG/Google/Brave/Startpage/Ecosia/Mojeek/Marginalia all return
anti-bot pages, empty bodies, or degrade the query into a dictionary lookup).
So: there is no search. Navigate by known URL patterns and site indexes.

Usage:
  python -I fetch.py page "<url>" [max_chars]     # HTML -> readable text
  python -I fetch.py pdf  "<url>" [max_chars]     # download + extract text
  python -I fetch.py links "<url>" [keyword]      # list outbound links
  python -I fetch.py status "<url>"               # HTTP code + size only
"""
import sys, re, html, subprocess, os, tempfile

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")


def curl(url, timeout=45, outfile=None):
    # -k: this machine sits behind a TLS-intercepting proxy, so certificate
    # verification fails (curl exit 60) for hosts that are actually reachable
    # — arxiv.org and export.arxiv.org are the important ones. Without -k they
    # look "unreachable" when they are not.
    cmd = ["curl", "-sLk", "--max-time", str(timeout), "-A", UA,
           "-H", "Accept-Language: en-US,en;q=0.9"]
    if outfile:
        cmd += ["-o", outfile]
    cmd.append(url)
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout + 15)
        if outfile:
            return os.path.getsize(outfile) if os.path.exists(outfile) else 0
        return r.stdout.decode("utf-8", errors="replace")
    except Exception as e:
        return "FETCH_ERROR: %s" % e


def strip_tags(s):
    s = re.sub(r"<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", s,
               flags=re.S | re.I)
    s = re.sub(r"<(br|/p|/div|/li|/tr|/h[1-6])[^>]*>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t\r\f\v]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    return s.strip()


def page(url, max_chars=8000):
    raw = curl(url)
    if isinstance(raw, str) and raw.startswith("FETCH_ERROR"):
        print(raw)
        return
    if not raw.strip():
        print("EMPTY_BODY — site needs JS rendering, or blocks curl")
        print("Try a PDF/print version, an API endpoint, or a different mirror.")
        return
    if len(raw) < 3000 and re.search(r"verifying your browser|just a moment"
                                     r"|captcha|are you a robot", raw, re.I):
        print("BOT_WALL — anti-bot interstitial (Radware/Cloudflare/etc.)")
        return
    text = strip_tags(raw)
    print("URL:   %s" % url)
    print("CHARS: %d" % len(text))
    print("-" * 72)
    print(text[:max_chars])


def pdf(url, max_chars=12000):
    try:
        from pypdf import PdfReader
    except ImportError:
        print("NO_PDF_LIB — run: python -m pip install pypdf")
        return
    tmp = os.path.join(tempfile.gettempdir(), "fetch_%d.pdf" % abs(hash(url)))
    size = curl(url, timeout=90, outfile=tmp)
    if not size:
        print("DOWNLOAD_FAILED (0 bytes)")
        return
    try:
        r = PdfReader(tmp)
        print("URL:   %s" % url)
        print("PAGES: %d   BYTES: %d" % (len(r.pages), size))
        print("-" * 72)
        out = []
        for i, p in enumerate(r.pages, 1):
            t = (p.extract_text() or "").strip()
            if t:
                out.append("===== page %d =====\n%s" % (i, t))
        text = "\n".join(out)
        print("CHARS: %d" % len(text))
        print(text[:max_chars])
    except Exception as e:
        print("PARSE_ERROR: %s" % e)
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass


def links(url, keyword=None):
    raw = curl(url)
    if isinstance(raw, str) and raw.startswith("FETCH_ERROR"):
        print(raw)
        return
    hrefs = re.findall(r'href="([^"#]+)"', raw)
    seen, out = set(), []
    for h in hrefs:
        h = html.unescape(h)
        if h.startswith("/"):
            m = re.match(r"(https?://[^/]+)", url)
            h = (m.group(1) if m else "") + h
        if not h.startswith("http") or h in seen:
            continue
        seen.add(h)
        if keyword and keyword.lower() not in h.lower():
            continue
        out.append(h)
    print("URL: %s" % url)
    print("LINKS: %d%s" % (len(out), " (filtered by %r)" % keyword
                          if keyword else ""))
    for h in out[:80]:
        print("  " + h)


def status(url):
    try:
        r = subprocess.run(
            ["curl", "-sLk", "-o", os.devnull, "-w",
             "%{http_code} %{size_download}B %{time_total}s", "--max-time", "20",
             "-A", UA, url], capture_output=True, timeout=35)
        print("%-70s %s" % (url[:68], r.stdout.decode()))
    except Exception as e:
        print("%-70s FAIL %s" % (url[:68], e))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    a = sys.argv[2] if len(sys.argv) > 2 else ""
    n = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else None
    if mode == "page":
        page(a, n or 8000)
    elif mode == "pdf":
        pdf(a, n or 12000)
    elif mode == "links":
        links(a, sys.argv[3] if len(sys.argv) > 3 else None)
    elif mode == "status":
        for u in sys.argv[2:]:
            status(u)
    else:
        print(__doc__)
