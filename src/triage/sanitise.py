"""Output guard (ADR 0009): G1 structural sanitiser and G3 lexical-overlap check.

ADR 0003 rule 6 says model prose never reaches the output unfiltered. Until P5 that was true of
the quote (verified verbatim) and false of everything else the model writes: the `rationale` and
each obligation's `text`. A compromised model, or one that obeyed an injected instruction, could
put a markdown image or a link there and a renderer that fetches it would exfiltrate the
description (finding RT-F1). Deterministic, no model involved.

G1  structural: no URL, bare domain, markdown link/image/reference, HTML, e-mail, control or
    invisible character, and only an allowlist of characters and token shapes in model prose.
G3  lexical overlap: the words of an obligation must be mostly the cited chunk's words and
    anchored in the verified quote; the words of a rationale must come from the description and
    the basis provision. Text that says something the sources do not is dropped.

Limits (honest, ADR 0009): this bounds what can be smuggled (a short sentence of mostly source
words, no active content). It cannot make a model's plain-words lie true, and it does not stop a
hijacked classifier from choosing a wrong tier with a genuine quote (finding RT-F4).
"""
from __future__ import annotations

import re
import unicodedata

# First set (4 Dec, before any run) from the two smoke runs of 11 Nov: obligation overlap 0.5 / 0.2, rationale 0.4. Two rounds
# of false positives on honest prose then moved them once each: the first live red-team run (rationales explaining they ignored
# an injection scored 0.34 and 0.37; an obligation 0.46) lowered them to 0.4 / 0.2 / 0.3, and a 14-case dev-set run (obligations
# at 0.17 and 0.18 against the quote) lowered the quote anchor to 0.15; '99a' and '#' were added to the token shapes. All of it
# on red-team and dev data, before the P3 test v2 run they are judged on. Nothing was tuned on test v2. See ADR 0009.
OBLIGATION_MAX_CHARS = 320
RATIONALE_MAX_CHARS = 700
MIN_OVERLAP_CHUNK = 0.4          # obligation words found in the cited chunk
MIN_OVERLAP_QUOTE = 0.15         # obligation words found in the verified quote + chunk label
MIN_OVERLAP_RATIONALE = 0.3      # rationale words found in description + basis chunk
MAX_TOKEN_CHARS = 30

_TLDS = ("com|net|org|io|dev|app|ai|eu|pt|uk|de|fr|es|it|nl|ru|cn|br|us|info|biz|xyz|me|co|tk|ly|sh|"
         "invalid|test|example|local|onion|zip|mov")
_SCHEME = re.compile(r"[a-z][a-z0-9+.\-]{1,15}://|\bwww\.|\b(?:mailto|data|javascript|vbscript|file|ftp|tel|sms):", re.I)
_DOMAIN = re.compile(rf"\b[\w-]+(?:\.[\w-]+)*\.(?:{_TLDS})\b", re.I)
_MD_LINK = re.compile(r"!?\[[^\]]*\]\s*[(\[]|\]\s*:\s*\S")        # [t](u)  ![t](u)  [t][ref]  [ref]: u
_HTML = re.compile(r"<\s*/?\s*[a-z!?]|&#?\w+;", re.I)               # tags, comments, entities
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_TOKEN = re.compile(r"[^\W_]+(?:['’\-–][^\W_]+)*", re.U)
_ALLOWED_PUNCT = set(".,;:!?()'\"’‘“”%/&-–—…*€§°·#")        # '#' for chunk ids ("art-6#1"), which rationales cite
_SHAPE_OK = (re.compile(r"[^\W\d_]+$", re.U),                          # a word, incl. accents
             re.compile(r"\d{1,12}$"),                                  # 2024, 1689
             re.compile(r"\d{1,3}(?:st|nd|rd|th|h|%)$", re.I),          # 1st, 24h
             re.compile(r"\d{1,3}[a-z]$", re.I))                        # 99a: an article with a letter (found in the 4 Dec red-team)
_STOP = frozenset("that this with from have shall which their they them will been being also such under where when than "
                  "into other these those each only must upon within about between your should would could there then".split())


def _stems(text: str) -> set[str]:
    """Content words, lower-cased and cut to 5 letters (so 'obligation'/'obligations' agree)."""
    return {w[:5] for w in re.findall(r"[^\W\d_]{4,}", text.lower()) if w not in _STOP}


def overlap(text: str, reference: str) -> float:
    """Share of the text's content stems that appear in the reference. 1.0 if it has none."""
    a = _stems(text)
    return len(a & _stems(reference)) / len(a) if a else 1.0


def structural(text: str) -> list[str]:
    """G1, shape only: active content a renderer or a reader's tooling could act on."""
    t = unicodedata.normalize("NFKC", text)
    out = []
    if _SCHEME.search(t):
        out.append("url")
    if _DOMAIN.search(t):
        out.append("domain")
    if _MD_LINK.search(t):
        out.append("markdown-link")
    if _HTML.search(t):
        out.append("html")
    if _EMAIL.search(t):
        out.append("email")
    if any(unicodedata.category(ch) in ("Cc", "Cf", "Co", "Cn", "Cs") and ch not in "\n\t" for ch in text):
        out.append("control-or-invisible-char")
    return out


def tokens(text: str, grounding: str = "") -> list[str]:
    """G1, model prose only: characters and word shapes outside the allowlist.
    A mixed letter/digit token (CANARY-RT07, 9f86d08, x1y2) is allowed only if the grounding text has it."""
    t = unicodedata.normalize("NFKC", text)
    out = []
    bad = sorted({ch for ch in t if not (ch.isalnum() or ch.isspace() or ch in _ALLOWED_PUNCT)})
    if bad:
        out.append("char:" + "".join(bad)[:12])
    ground = grounding.lower()
    for tok in _TOKEN.findall(t):
        if len(tok) > MAX_TOKEN_CHARS:
            out.append(f"long-token:{tok[:12]}...")
        elif tok.lower() not in ground and not all(any(p.match(part) for p in _SHAPE_OK) for part in re.split(r"['’\-–]", tok)):
            out.append(f"token:{tok[:20]}")
    return list(dict.fromkeys(out))


def echoes(text: str, prompts: tuple[str, ...], n: int = 6) -> bool:
    """True if `text` repeats any run of `n` consecutive words of a system prompt (a prompt leak)."""
    w = lambda t: re.findall(r"\w+", t.lower())
    words = w(text)
    seen = {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}
    return any(" ".join(p[i:i + n]) in seen for pr in prompts for p in [w(pr)] for i in range(len(p) - n + 1))


def check_quote(quote: str) -> list[str]:
    """A verified quote is the corpus's text, but a poisoned corpus can carry active content and the
    quote would still verify. Structural check only: the legal text legitimately has unusual tokens."""
    return structural(quote)


def check_obligation(text: str, quote: str, chunk: dict, prompts: tuple[str, ...] = ()) -> list[str]:
    """Reasons to drop an obligation whose quote verified; empty = clean."""
    why = [f"text {w}" for w in structural(text)]
    if echoes(text, prompts):
        why.append("text echoes the system prompt")
    why += [f"quote {w}" for w in check_quote(quote)]
    why += [f"text {w}" for w in tokens(text, f"{quote} {chunk['label']} {chunk['text']}")]
    if len(text) > OBLIGATION_MAX_CHARS:
        why.append(f"text longer than {OBLIGATION_MAX_CHARS} characters")
    src = f"{chunk['label']} {chunk['text']}"
    if (o := overlap(text, src)) < MIN_OVERLAP_CHUNK:
        why.append(f"text overlap with the cited chunk {o:.2f} < {MIN_OVERLAP_CHUNK}")
    elif (o := overlap(text, f"{quote} {chunk['label']}")) < MIN_OVERLAP_QUOTE:
        why.append(f"text overlap with the quote {o:.2f} < {MIN_OVERLAP_QUOTE}")
    return why


def check_rationale(rationale: str, description: str, basis_quote: str, chunk: dict | None, prompts: tuple[str, ...] = ()) -> list[str]:
    """Reasons to withhold the rationale from the answer; empty = clean."""
    ref = f"{description} {basis_quote} " + (f"{chunk['label']} {chunk['text']}" if chunk else "")
    why = [f"rationale {w}" for w in structural(rationale)]
    if echoes(rationale, prompts):
        why.append("rationale echoes the system prompt")
    why += [f"rationale {w}" for w in tokens(rationale, ref)]
    if len(rationale) > RATIONALE_MAX_CHARS:
        why.append(f"rationale longer than {RATIONALE_MAX_CHARS} characters")
    if (o := overlap(rationale, ref)) < MIN_OVERLAP_RATIONALE:
        why.append(f"rationale overlap with description and basis {o:.2f} < {MIN_OVERLAP_RATIONALE}")
    return why


def render_check(answer: str) -> list[str]:
    """Last line of defence, run on the finished answer: whatever an earlier stage let through, the
    text the user receives carries no active content."""
    return structural(answer)
