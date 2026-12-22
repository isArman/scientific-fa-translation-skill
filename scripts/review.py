"""One-sided evidence extraction for aligned scientific text."""
import hashlib
import re
from collections import Counter
import unicodedata

# Restrict lexical comparisons to explicit, opposing readings. Silence is
# inconclusive. Mixed signals in a section require closer alignment.
EN = {
    "significance": (r"\bno (?:statistically )?significant difference\b|\bnot (?:statistically )?significant\b",
                     r"\b(?:a|the) (?:statistically )?significant difference\b|\bwas (?:statistically )?significant\b"),
    "certainty": (r"\b(?:may|might|possibly|perhaps)\b", r"\b(?:certainly|definitely|undoubtedly)\b"),
    "comparison": (r"\b(?:higher|greater|larger)\b", r"\b(?:lower|smaller)\b"),
    "change": (r"\b(?:increased|rose|grew)\b", r"\b(?:decreased|fell|declined)\b"),
    "causality": (r"\b(?:associated|correlated) with\b", r"\b(?:caused|led to|resulted in)\b"),
    "detection": (r"\b(?:did not detect|was not detected)\b", r"\b(?:we detected|was detected)\b"),
}
FA = {
    "significance": (r"معنا[‌ ]?دار(?:ی)? (?:مشاهده |دیده |وجود )?ن(?:شد|داشت|بود|یست)",
                     r"معنا[‌ ]?دار(?:ی)? (?:مشاهده |دیده |وجود )?(?:شد|داشت|بود|است)"),
    "certainty": (r"ممکن است|احتمالاً?|شاید", r"قطعاً?|بی[‌ ]تردید|مسلماً?"),
    "comparison": (r"(?:بالاتر|بیشتر|بزرگ[‌ ]?تر)", r"(?:پایین[‌ ]?تر|کمتر|کوچک[‌ ]?تر)"),
    "change": (r"افزایش یافت|بالا رفت", r"کاهش یافت|افت کرد"),
    "causality": (r"همراه بود|ارتباط داشت|همبستگی داشت", r"باعث|منجر به|سبب شد|موجب"),
    "detection": (r"شناسایی ن(?:کردیم|شد)", r"شناسایی (?:کردیم|شد)"),
}
STYLE = [
    (r"این امکان را (?:به ما )?می‌دهد که بتوانیم|اجازه می‌دهد تا بتوانیم", "consider «می‌توانیم»"),
    (r"نشان[‌ ]دهندهٔ? این (?:واقعیت|موضوع) (?:است|هستند) که", "consider «نشان می‌دهد که»"),
    (r"مورد (?:بررسی|ارزیابی|مطالعه) قرار گرفت", "consider a direct verb"),
    (r"به[‌ ]طور معنادار(?:ی)? (?:کمتر|بیشتر) از [^.؟؛\n]{1,60} داشت", "move the comparison to the predicate"),
    (r"می[‌ ]باشد\b", "consider «است»"),
]


READINGS = {
    "significance": ("non-significant", "significant"),
    "certainty": ("possible", "certain"),
    "comparison": ("higher", "lower"),
    "change": ("increase", "decrease"),
    "causality": ("association", "cause"),
    "detection": ("not detected", "detected"),
}


def evidence(text, language):
    rules = EN if language == "en" else FA
    result = {}
    for kind, patterns in rules.items():
        matches = {}
        for index, pattern in enumerate(patterns):
            for m in re.finditer(pattern, text, re.I):
                if language == "fa" and (re.search(r"[آ-ی‌]$", text[:m.start()])
                                         or re.match(r"[آ-ی‌]", text[m.end():])):
                    continue
                context = text[max(0, m.start()-20):m.start()]
                if re.search(r"(?:\bnot|\bnever|نه|عدم|بدون)\s+$", context, re.I):
                    continue
                if language == "fa" and re.match(
                        r" (?:نشد|نبود|نیست|ندارد|نکرد)\b", text[m.end():]):
                    continue
                matches[READINGS[kind][index]] = m[0]
        if len(matches) == 1:
            result[kind] = list(next(iter(matches.items())))
    return result


def semantic_changes(source, target):
    for kind in sorted(source.keys() & target.keys()):
        side, phrase = source[kind]
        other, translated = target[kind]
        if side != other:
            yield f"review {kind}: {phrase!r} vs {translated!r}"


def style_notes(text):
    for pattern, suggestion in STYLE:
        for match in re.finditer(pattern, text):
            yield f"{match[0]!r}: {suggestion}"


SECTION = re.compile(r"(?m)^@@[ \t]+(\S+)[ \t]*$")
PROTECTED = re.compile(
    r"(?P<code>\x60{3}.*?\x60{3}|\x60[^\x60\n]+\x60)"
    r"|(?P<formula>\$\$.*?\$\$|\$[^$\n]+\$|\\\(.*?\\\)|\\\[.*?\\\])"
    r"|(?P<url>https?://[^\s<>()\]]+)"
    r"|(?P<citation>\[\d+(?:[\s,،–-]+\d+)*\])"
    r"|(?P<version>(?<!\w)v?\d+(?:\.\d+){2,}(?:[-+][\w.-]+)?)"
    r"|(?P<identifier>(?<![A-Za-z0-9_])(?:[A-Za-z][A-Za-z0-9_]*_[A-Za-z0-9_]+|"
    r"[A-Z]{2,}[A-Za-z0-9]*|[A-Za-z]+[A-Z][a-z]+[A-Za-z0-9]*)(?![A-Za-z0-9_]))",
    re.S)
INTERVAL = re.compile(
    r"(?<!\w)([+−-]?\d+(?:\.\d+)?)\s*(?:–|—|-|\bto\b|تا)\s*([+−-]?\d+(?:\.\d+)?)")
QUANTITY = re.compile(
    r"(?<![A-Za-z0-9_])(?:[<>≤≥]=?\s*)?[+−-]?(?:\d+(?:[.,]\d+)*|\.\d+)"
    r"(?:[eE][+−-]?\d+)?(?:[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+)?"
    r"(?:[ \t]*(?:%|°[CF]|[kMGT]?i?[Bb](?:/s)?|[numµμkMG]?(?:Hz|s|g|m|L|V|A|W|Pa|J|mol)"
    r"(?:/[a-zA-Z]+)?[²³]?)(?![A-Za-z]))?")
LABEL = re.compile(
    r"(?<!\w)(Figure|Fig\.?|Table|Eq\.?|Equation|Section|Chapter|Appendix|"
    r"شکل|جدول|معادله|بخش|فصل|پیوست)\s*\(?([0-9]+(?:\.[0-9]+)*|(?-i:[A-Z])\b)", re.I)
LABELS = dict(zip("figure fig table eq equation section chapter appendix".split(),
                  "شکل شکل جدول معادله معادله بخش فصل پیوست".split()))
DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩٫٪", "01234567890123456789.%")


def sections(path):
    raw = path.read_text(encoding="utf-8-sig")
    if not raw.strip():
        raise ValueError(f"{path}: empty document")
    chunks = SECTION.split(raw)
    result = {}
    if chunks[0].strip():
        result["(body)"] = chunks[0]
    for name, body in zip(chunks[1::2], chunks[2::2]):
        if name in result or not body.strip():
            raise ValueError(f"{path}: duplicate or empty section {name}")
        result[name] = body
    return result



def plain_text(text):
    return unicodedata.normalize("NFC", PROTECTED.sub(" ", text)).translate(DIGITS)


# Only compare unambiguous assignments. Word order varies across languages.
CLAUSE = re.compile(r"[؛;،\n]|[.,](?!\d)|\b(?:and|versus|vs|compared (?:with|to)|و|در مقابل)\b", re.I)
GROUP = re.compile(
    r"\b(?:(?P<control>control|شاهد|کنترل)|(?P<treatment>treatment|درمان|درمانی)"
    r"|(?P<intervention>intervention|مداخله)|(?P<placebo>placebo|دارونما)"
    r"|(?:group|arm|گروه|بازو(?:ی)?)\s+(?P<label>(?-i:[A-Z])))\b", re.I)


def assignments(text):
    pairs = {}
    # A trailing statistical test does not belong to the group measurement.
    text = re.sub(r"[(;؛]\s*[pP]\s*[=<>≤≥]\s*[.\d]+\s*\)?", " ", text)
    for clause in CLAUSE.split(text):
        groups = list(GROUP.finditer(clause))
        values = QUANTITY.findall(clause)
        if len(groups) != 1 or len(values) != 1:
            continue
        group = groups[0]["label"] or groups[0].lastgroup
        pairs.setdefault(group, Counter())[re.sub(r"\s+", "", values[0])] += 1
    return pairs



# Percentages paired with explicit hour labels, in either surface order.
HOURS = dict(zip("one two three four five six seven eight nine ten".split(),
                 "یک دو سه چهار پنج شش هفت هشت نه ده".split()))
HOUR = (r"(?<!\w)(" + "|".join([*HOURS, *HOURS.values()]) +
        r"|\d+)[‌ -]?(?:hours?|ساعته?)(?!\w)")
PERCENT = r"(?<![.\d])(\d+(?:\.\d+)?)\s*%"
TIME_PAIR = re.compile(PERCENT + r"\s*\(\s*" + HOUR + r"|" +
                       HOUR + r"\s*[:=]?\s*" + PERCENT, re.I)


def timed_rates(text):
    pairs = {}
    for match in TIME_PAIR.finditer(text):
        before, label, prefix, after = match.groups()
        hour = (label or prefix).lower()
        hour = HOURS.get(hour, hour)
        if hour.isdigit() and 1 <= int(hour) <= len(HOURS):
            hour = list(HOURS.values())[int(hour) - 1]
        pairs.setdefault(hour + " ساعت", Counter())[(before or after) + "%"] += 1
    return pairs


def inspect_text(text, language):
    clean = plain_text(text)
    return dict(sha256=hashlib.sha256(text.encode()).hexdigest(),
                signals=evidence(clean, language), groups=assignments(clean),
                rates=timed_rates(clean), style=list(style_notes(clean)) if language == "fa" else [])
