#!/usr/bin/env python3
r"""
prepare_own_emails.py  —  MailTrace AI, Option B: add your own recent emails, privately.

Runs ON YOUR PC. Raw emails never leave your machine: only the cleaned, masked text is written out.
It applies exactly the same cleaning and masking as Notebook 1 (URLs, email addresses, phone numbers,
Aadhaar/PAN/IFSC/UPI/account numbers, amounts -> tags), and additionally REMOVES the names you list (also inside
usernames such as "firstname19"), names after greetings ("Dear Ravi" -> "Dear"), glued links and "+91 <number>".

INPUT  : a folder with .mbox files (Gmail: takeout.google.com -> Mail) and/or .eml files
         (Outlook/Thunderbird: drag messages to a folder, or "Save as" .eml). Sub-folders are fine.
LABELS : Gmail export -> each email's own Gmail label is used: Spam -> "spam", Trash -> skipped, rest -> "legitimate".
         Other exports -> FOLDER names decide: a folder named Spam/Junk -> "spam", Phishing -> "phishing",
         everything else -> "legitimate". Only include emails you are sure about.
OUTPUT : own_emails.parquet  (upload THIS to Kaggle as a PRIVATE dataset)
         own_emails_review.csv (30 random cleaned emails — open it and check nothing personal is left)

USAGE (Windows Command Prompt):
  pip install pandas pyarrow beautifulsoup4 lxml ftfy
  python prepare_own_emails.py --input "D:\my_mail_export" --output "D:\mailtrace\own" --mask-names "Firstname,Lastname,Nickname"

Get consent from everyone whose mailbox you export, and only use work mail if your organisation allows it.
"""
import os, re, sys, json, hashlib, mailbox, email, argparse, unicodedata, random
from email.header import decode_header, make_header
from pathlib import Path
from urllib.parse import urlparse
import pandas as pd
from bs4 import BeautifulSoup

KEEP_URL_DOMAIN = False

# ---- cleaning code copied verbatim from Notebook 1 (cell 4) ----
# 4. Text-cleaning helpers
URL_RE      = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>\"'\)\]]+")
UPI_RE      = re.compile(r"(?i)\b[\w.\-]{2,}@(?:ok\w+|ybl|ibl|axl|upi|paytm|apl|sbi|icici|hdfcbank|axisbank|kotak|yesbank)\b")
EMAIL_RE    = re.compile(r"(?i)\b[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+\b")
IFSC_RE     = re.compile(r"\b[A-Z]{4}0[A-Z0-9]{6}\b")
PAN_RE      = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
AADHAAR_RE  = re.compile(r"\b\d{4}\s\d{4}\s\d{4}\b")
MONEY_RE    = re.compile(r"(?i)(?:[$€£₹]|\brs\.?|\binr|\busd|\beur)\s?\d[\d,]*(?:\.\d+)?|\b\d[\d,]*(?:\.\d+)?\s?(?:dollars|rupees|usd|inr|eur)\b")
ACCOUNT_RE  = re.compile(r"\b\d{9,18}\b")
PHONE_RE    = re.compile(r"(?<![\w<])\+?\d[\d\s().\-]{8,}\d(?![\w>])")
YEAR_RE     = re.compile(r"\b(?:19[89]\d|20[0-3]\d)\b")
ZERO_WIDTH  = re.compile("[​‌‍⁠﻿­]")
HIDDEN_CSS  = re.compile(r"(?i)display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0(?:px|pt)?\s*(?:;|$)|opacity\s*:\s*0(?:\.0+)?\s*(?:;|$)")
HTML_HINT   = re.compile(r"(?i)<\s*(?:html|body|div|p|br|table|td|span|a\s|font|img)\b")

# Dataset fingerprints: text that reveals WHICH corpus an email came from (leakage), not whether it is phishing.
# PRE: phrases containing collector addresses — removed BEFORE email masking.
FINGERPRINTS_PRE = [
    re.compile(r"(?i)(?:this\s+)?e-?mail\s+(?:was|is)\s+sent\s+to\s*:?\s*<?\s*(?:jose@monkey\.org|phishing@pot)\s*>?"),
    re.compile(r"(?i)jose@monkey\.org|phishing@pot|[\w.\-]+@spamassassin\.taint\.org"),
]
# POST: words / lines — removed AFTER email masking (so addresses are not broken).
FINGERPRINTS = [
    re.compile(r"(?i)\bmonkey\.org\b|\bspamassassin\.taint\.org\b|\btaint\.org\b"),
    re.compile(r"(?i)\benron(?:\.com)?\b"),
    re.compile(r"(?im)^.*(?:listinfo|mailman/|mailing list archive).*$"),   # list footers
    # found by the source-leakage check on the real data (Nov 2026 run):
    re.compile(r"(?i)\bjose\b"),                                                     # Nazario collector name
    re.compile(r"(?i)\b(?:ect|hou|hpl|ena|enronxgate|enrononline|eol|sitara|westdesk|vkamins)\b"),   # Enron routing
    re.compile(r"(?i)\b(?:vince|kaminski|daren|stinson|crenshaw|gibner|lavorato|calger|zimin|louise|kitchen|shackleton)\b"),  # top Enron mailboxes
    re.compile(r"\[[^\]\n]{2,30}\]"),                                                # list tags: [ILUG] [opensuse] [Python-Dev]
    re.compile(r"(?i)\b[\w.\-]*(?:rpm-list|razor-users|spamassassin-(?:talk|devel)|satalk|sadev|saou|exmh-(?:workers|users)|zzzzteana|ilug|python-(?:dev|3000|win32|list)|osdn|uai|ie-rant|pownceapi|sm-users)\b"),
    re.compile(r"(?i)[\w.\-]* mailing list\b|_{6,}|-{10,}|={10,}"),                   # list footers / rules
    re.compile(r"=\?[\w\-]+\?[BbQq]\?[^?]*\?="),                                    # undecoded MIME words
]
RANDOM_TOK = re.compile(r"\b(?=[A-Za-z0-9]*\d)(?=[A-Za-z0-9]*[A-Za-z])[A-Za-z0-9]{25,}\b")   # hash-buster strings

def norm_domain(u):
    u = u.strip().lower()
    if u.startswith("www."): u = "http://" + u
    try: d = urlparse(u).netloc.split("@")[-1].split(":")[0]
    except Exception: d = ""
    return d[4:] if d.startswith("www.") else d

TAG_RE = re.compile(r"(?s)<[^>]{0,2000}>")
def make_soup(h):
    # lxml is faster and tolerant; html.parser as backup (it crashes on some malformed entities, e.g. '&#116er!').
    for parser in ("lxml", "html.parser"):
        try: return BeautifulSoup(h, parser)
        except Exception: continue
    return None

def html_to_text(h):
    soup = make_soup(h)
    if soup is None:                      # last resort: strip tags with a regex
        txt = TAG_RE.sub(" ", h)
        return txt, False, 0, [m.group() for m in URL_RE.finditer(h)]
    for t in soup(["script", "style", "head", "title", "meta", "noscript"]): t.decompose()
    hidden = False
    for t in soup.find_all(style=HIDDEN_CSS):
        hidden = True; t.decompose()
    hrefs, mismatch = [], 0
    for a in soup.find_all("a", href=True):
        href = a["href"].strip(); hrefs.append(href)
        m = URL_RE.search(a.get_text(" ", strip=True))
        if m and href.lower().startswith(("http", "www")) and norm_domain(m.group()) != norm_domain(href):
            mismatch += 1
    return soup.get_text(" "), hidden, mismatch, hrefs

def dh(v):
    if v is None: return ""
    try: out = str(make_header(decode_header(str(v))))
    except Exception: out = str(v)
    return re.sub("[\ud800-\udfff]", "", out)

try:
    import ftfy; fix = ftfy.fix_text
except ImportError:
    fix = lambda s: s

import quopri
QP_HINT = re.compile(r"=3D|=20|=09|=\r?\n")
def maybe_decode_qp(s):
    # Some CSV bodies are still quoted-printable encoded ('=3D', soft line breaks). Decode if clearly QP.
    if len(QP_HINT.findall(s[:5000])) >= 3:
        try: return quopri.decodestring(s.encode("latin-1", errors="ignore")).decode("utf-8", errors="replace")
        except Exception: return s
    return s

SURROGATES = re.compile("[\ud800-\udfff]")   # lone surrogates (odd charsets like UTF-7) -> cannot be UTF-8 encoded
MAX_HEAD, MAX_TAIL = 20000, 5000             # very long bodies: keep head + tail (model only sees ~512 tokens anyway)

def prep(s):
    s = SURROGATES.sub("", str(s or ""))
    if len(s) > MAX_HEAD + MAX_TAIL: s = s[:MAX_HEAD] + "\n" + s[-MAX_TAIL:]
    return s if s.isascii() else fix(s)      # ftfy only when non-ASCII (it is slow)

def clean_email(subject, body):
    # Returns model text + light content features. Never follows links.
    subject, body = prep(subject), prep(maybe_decode_qp(SURROGATES.sub("", str(body or ""))))
    hidden, mismatch, hrefs = False, 0, []
    if HTML_HINT.search(body):
        body, hidden, mismatch, hrefs = html_to_text(body)
        body = TAG_RE.sub(" ", body)                                   # leftover tags from broken HTML
    body = re.sub(r"(?m)^--[\w\-_.=()]{6,}(?:--)?\s*$|--Boundary_\([^)]*\)(?:--)?", " ", body)  # MIME boundary lines
    urls = list(dict.fromkeys(URL_RE.findall(body) + [h for h in hrefs if h.lower().startswith(("http", "www"))]))
    domains = [norm_domain(u) for u in urls]
    has_homoglyph = any(("xn--" in d) or any(ord(c) > 127 for c in d) for d in domains)

    def mask(s):
        s = ZERO_WIDTH.sub("", s)
        s = URL_RE.sub(lambda m: f" <URL:{norm_domain(m.group())}> " if KEEP_URL_DOMAIN else " <URL> ", s)
        for rx in FINGERPRINTS_PRE: s = rx.sub(" ", s)
        s = UPI_RE.sub(" <UPI> ", s)
        s = EMAIL_RE.sub(" <EMAIL> ", s)
        for rx in FINGERPRINTS: s = rx.sub(" ", s)
        s = IFSC_RE.sub(" <IFSC> ", s)
        s = PAN_RE.sub(" <PAN> ", s)
        s = AADHAAR_RE.sub(" <AADHAAR> ", s)
        s = MONEY_RE.sub(" <MONEY> ", s)
        s = ACCOUNT_RE.sub(" <ACCOUNT> ", s)
        s = PHONE_RE.sub(" <PHONE> ", s)
        s = YEAR_RE.sub(" <YEAR> ", s)
        s = RANDOM_TOK.sub(" <RANDOM> ", s)
        s = SURROGATES.sub("", unicodedata.normalize("NFKC", s))
        return re.sub(r"\s+", " ", s).strip()

    subj_c, body_c = mask(subject), mask(body)
    return {
        "subject": subj_c, "body": body_c,
        "text": f"[SUBJECT] {subj_c} [BODY] {body_c}",
        "n_words": len(body_c.split()),
        "n_urls": len(urls), "has_hidden_text": int(hidden),
        "link_text_mismatch": int(mismatch > 0), "has_homoglyph_url": int(has_homoglyph),
        "has_money": int("<MONEY>" in body_c), "has_account": int(("<ACCOUNT>" in body_c) or ("<IFSC>" in body_c) or ("<UPI>" in body_c)),
    }


# ---- email parsing copied verbatim from Notebook 1 (cell 6) ----
def get_body(msg):
    plain, html_parts, atts = [], [], []
    for part in (msg.walk() if msg.is_multipart() else [msg]):
        if part.is_multipart(): continue
        ctype = (part.get_content_type() or "").lower()
        disp = str(part.get("Content-Disposition", "")).lower()
        fname = part.get_filename()
        try: payload = part.get_payload(decode=True) or b""
        except Exception: payload = b""
        if fname or "attachment" in disp:
            atts.append({"name": dh(fname), "type": ctype, "size": len(payload),
                         "sha256": hashlib.sha256(payload).hexdigest()})
            continue
        cs = part.get_content_charset() or "utf-8"
        try: txt = payload.decode(cs, errors="replace")
        except LookupError: txt = payload.decode("utf-8", errors="replace")
        txt = re.sub("[\ud800-\udfff]", "", txt)          # lone surrogates from odd charsets (e.g. UTF-7)
        if ctype == "text/plain": plain.append(txt)
        elif ctype == "text/html": html_parts.append(txt)
    return ("\n".join(plain) if plain else "\n".join(html_parts)), atts

def iter_raw_messages(path):
    # Yields (msg) from a .eml file, a single-file mbox, or a maildir-style file.
    path = Path(path)
    try:
        with open(path, "rb") as f: head = f.read(5)
    except Exception: return
    if head.startswith(b"From "):
        try:
            for m in mailbox.mbox(str(path)): yield m
        except Exception as e: print("  !! mbox error", path.name, e)
    else:
        try:
            with open(path, "rb") as f: yield email.message_from_binary_file(f)
        except Exception: return

# ---------------------------------------------------------------------------------------------- main
def sender_group(msg):
    # Group id = hash of the sender address -> the notebook splits by sender, so test senders are unseen.
    frm = dh(msg.get("From", "")).lower()
    m = re.search(r"[\w.+\-]+@[\w\-.]+", frm)
    return hashlib.sha1((m.group() if m else frm).encode("utf-8", "ignore")).hexdigest()[:12]

GREETING_OK = {"customer", "customers", "sir", "madam", "mam", "team", "all", "everyone", "user", "users", "member",
               "members", "student", "students", "faculty", "author", "authors", "valued", "friend", "friends",
               "colleague", "colleagues", "reader", "readers", "aspirant", "aspirants", "applicant", "candidate",
               "participant", "subscriber", "there", "world", "folks", "mr", "ms", "mrs", "dr", "prof"}
GLUED_URL = re.compile(r"(?i)(?:https?://|www\.)[^\s<>\"')\]]+")          # links glued to a word: "onhttp://..."
CC_PHONE  = re.compile(r"\+\d{1,3}[\s\-]*(?:<ACCOUNT>|<PHONE>)")              # "+91 <ACCOUNT>" -> "<PHONE>"
GREETING  = re.compile(r"\b((?:Dear|Hi|Hello|Hey|Greetings)\s*,?\s+)((?:Mr|Ms|Mrs|Dr|Prof)\.?\s+)?([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)?)")

def make_extra_mask(names):
    # Names are REMOVED (not tagged): a <NAME> tag would appear only in your mail and become a source fingerprint.
    parts = sorted({n.lower() for n in names} | {n.lower()[:6] for n in names if len(n) >= 6}, key=len, reverse=True)
    name_rx = re.compile(r"(?i)[\w.\-]*(?:" + "|".join(map(re.escape, parts)) + r")[\w.\-]*") if parts else None
    def drop_greeting_name(m):
        return m.group(0) if m.group(3).split()[0].lower() in GREETING_OK else m.group(1) + (m.group(2) or "")
    def f(s):
        s = GLUED_URL.sub(" <URL> ", s)
        s = CC_PHONE.sub("<PHONE>", s)
        if name_rx: s = name_rx.sub(" ", s)
        s = GREETING.sub(drop_greeting_name, s)
        return re.sub(r"\s+", " ", s).strip()
    return f

def label_for(path, msg):
    # 1) Gmail export: every message carries its Gmail labels -> use them (Spam -> spam, Trash -> skip)
    gl = str(msg.get("X-Gmail-Labels", "")).lower()
    if gl:
        labels = {x.strip() for x in gl.split(",")}
        if "trash" in labels: return None
        if "spam" in labels: return "spam"
        return "legitimate"
    # 2) otherwise use FOLDER names only (not the file name): .../Spam/..., .../Junk/..., .../Phishing/...
    folders = [f.lower() for f in Path(path).parent.parts]
    if any("phish" in f for f in folders): return "phishing"
    if any(("spam" in f) or ("junk" in f) for f in folders): return "spam"
    return "legitimate"

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True, help="folder with .mbox / .eml files")
    ap.add_argument("--output", required=True, help="folder for own_emails.parquet")
    ap.add_argument("--mask-names", default="", help='comma-separated names/nicknames to remove, e.g. "Ravi,Kumar,Magi"')
    ap.add_argument("--min-words", type=int, default=5)
    ap.add_argument("--max-emails", type=int, default=0, help="optional cap (0 = all)")
    a = ap.parse_args()

    names = [n.strip() for n in a.mask_names.split(",") if n.strip()]
    extra = make_extra_mask(names)
    src_root, out = Path(a.input), Path(a.output); out.mkdir(parents=True, exist_ok=True)
    files = [p for p in src_root.rglob("*") if p.is_file() and (p.suffix.lower() in (".mbox", ".eml", "") )]
    rows, seen, n_msgs, n_short, n_dup, n_trash = [], set(), 0, 0, 0, 0
    for f in files:
        for msg in iter_raw_messages(f):
            n_msgs += 1
            lab = label_for(f, msg)
            if lab is None: n_trash += 1; continue
            body, _ = get_body(msg)
            r = clean_email(dh(msg.get("Subject")), body)
            r["subject"], r["body"] = extra(r["subject"]), extra(r["body"])
            r["text"] = f"[SUBJECT] {r['subject']} [BODY] {r['body']}"
            r["n_words"] = len(r["body"].split())
            if r["n_words"] < a.min_words: n_short += 1; continue
            key = hashlib.sha1(re.sub(r"[^a-z0-9]+", "", r["text"].lower()).encode("utf-8", "ignore")).hexdigest()
            if key in seen: n_dup += 1; continue
            seen.add(key)
            rows.append({"id": "own_" + key[:16], "source": "own_mail", "label": lab,
                         "group": sender_group(msg), **{k: r[k] for k in ("text", "subject", "body", "n_words", "n_urls",
                         "has_hidden_text", "link_text_mismatch", "has_homoglyph_url", "has_money", "has_account")}})
            if a.max_emails and len(rows) >= a.max_emails: break
    if not rows:
        sys.exit(f"No usable emails found under {src_root} (read {n_msgs} messages). Check the folder and file types.")
    df = pd.DataFrame(rows)
    df.to_parquet(out / "own_emails.parquet", index=False)
    df.sample(min(30, len(df)), random_state=0)[["label", "text"]].to_csv(out / "own_emails_review.csv", index=False, encoding="utf-8-sig")
    rep = {"files": len(files), "messages_read": n_msgs, "kept": len(df), "too_short": n_short, "duplicates": n_dup, "skipped_trash": n_trash,
           "labels": df["label"].value_counts().to_dict(), "distinct_senders": int(df["group"].nunique()),
           "names_masked": len(names)}
    json.dump(rep, open(out / "own_emails_report.json", "w"), indent=2)
    print(json.dumps(rep, indent=2))
    print(f"\nWrote {out/'own_emails.parquet'}\nNOW: open {out/'own_emails_review.csv'} and check that no personal details remain.")

if __name__ == "__main__":
    main()
