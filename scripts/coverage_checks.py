"""Conservative bilingual cues for omissions and measurement attribution."""
from collections import Counter
import re

from review import DIGITS, PROTECTED, QUANTITY, plain_text

# Each source cue needs a corresponding meaning somewhere in its aligned unit.
# These are review prompts: idiomatic paraphrases can evade lexical matching.
CUES = (
    (r"immediately", "بلافاصله|فوراً|بی‌درنگ|درست پیش|درست پس|بی‌فاصله"),
    (r"almost|nearly|approximately", "تقریب|نزدیک|کمابیش|حدود|≈"),
    (r"often|frequently", "اغلب|غالباً|بسیاری از|بسیار پیش|بارها|مکرر|معمولاً"),
    (r"high[- ]risk", "پرخطر|پر‌خطر|خطر بالا|خطر زیاد|ریسک بالا"),
    (r"low[- ]risk", "کم‌?خطر|خطر پایین|خطر کم|ریسک پایین"),
    (r"appears? to|seems? to|appear(?= (?:[a-z]+(?:ary|ive|ent|able)|similar|different)\b)", "نظر می|می‌نمای|ظاهراً|احتمال|گویا"),
    (r"at least", "دست‌?کم|حداقل|کمتر از .{1,20} نیست|≥"),
    (r"at most", "حداکثر|حد اکثر|بیش از .{1,20} نیست|≤"),
    (r"only if", "تنها در صورتی|فقط در صورتی|لازم|منوط|مشروط"),
    (r"unless", "مگر|جز در|در غیر این صورت|نباشد|نشود"),
    (r"without", "بدون|فاقد|بی‌|نبود|در غیاب|نداشتن"),
    (r"most (?:people|subjects|patients|participants)", "بیشتر|اکثر|عمده|غالب|اغلب"),
    (r"direct (?:link|association|relationship)", "مستقیم|بی‌واسطه"),
    (r"unlabe(?:l|ll)ed", "بدون برچسب|بی‌برچسب|فاقد برچسب|برچسب‌نخورده"),
    (r"unsupervised", "بدون نظارت|بی‌نظارت|غیرنظارتی|نظارت‌نشده"),
    (r"scalable", "مقیاس‌?پذیر|گسترش‌پذیر"),
    (r"(?:does|do|did) not (?:confirm|support|imply|establish|show|prove|demonstrate)",
     "نمی|نیست|نبود|نشد|نداشت|نکرد|عدم|حاکی از نبود"),
    (r"not proportional|not significantly different|not significant",
     "نیست|نبود|نشد|نداشت|عدم|نامتناسب|ناچیز|غیرمعنادار"),
    (r"only(?! if\b)", "فقط|تنها|صرفاً|منحصراً|محدود"),
    (r"except (?:for|when)|excluding", "جز|استثنا|مگر|کنار گذاشت|حذف"),
    (r"up to(?= \d)", "تا|حداکثر|سقف"),
    (r"before|prior to", "پیش|قبل|مقدم"),
    (r"after", "پس|بعد|متعاقب|به دنبال"),
    (r"(?-i:may)(?! not\b)", "شاید|ممکن|احتمال|می‌توان|امکان|اجازه|مجاز"),
)
CUES = [(re.compile(r"\b(?:" + en + r")\b", re.I), re.compile(fa)) for en, fa in CUES]


def omissions(source, target):
    en, fa = plain_text(source), plain_text(target)
    # Anchor findings in the source while allowing Persian sentence reordering.
    for pattern, equivalent in CUES:
        found = pattern.search(en)
        if found and not equivalent.search(fa) and not pattern.search(fa):
            sentence = 1 + len(re.findall(r"[.!?]\s+", en[:found.start()]))
            yield f"possible omission or change in source sentence {sentence}: {found[0]!r}"


def unquoted(text):
    # Preserve Latin identifiers for pairing, mask code, citations and math.
    return PROTECTED.sub(lambda m: m[0] if m.lastgroup == "identifier" else " ", text)


def occurrences(text, term):
    return len(re.findall(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text))


def term_checks(source, target, locks):
    en, fa = unquoted(source), unquoted(target)
    for term, forms in locks.items():
        required = occurrences(en, term)
        if not required:
            continue
        pattern = "|".join(re.escape(x) for x in sorted(forms, key=len, reverse=True))
        actual = len(re.findall(r"(?<!\w)(?:" + pattern + r")(?!\w)", fa))
        if actual < required:
            yield f"locked term {term!r}: expected {required}, found {actual}"


def labelled_values(text, labels):
    # One shared label and one quantity per clause, either order.
    result = {}
    for part in re.split(r"[,\.](?!\d)|[;؛،\n]|\b(?:and|versus|vs|و)\b", text):
        names = labels.findall(part)
        if len(names) != 1:
            continue
        values = QUANTITY.findall(labels.sub(" ", part))
        if len(values) == 1:
            result.setdefault(names[0], Counter())[re.sub(r"\s+", "", values[0])] += 1
    return result


def shared_assignments(source, target, locks):
    en, fa = (unquoted(s).translate(DIGITS) for s in (source, target))
    # Include retained acronyms, mixed-case names, and named variables.
    ids = re.findall(r"(?<!\w)[A-Za-z][A-Za-z0-9_]*(?!\w)", QUANTITY.sub(" ", en))
    shared = set(ids) & set(re.findall(r"(?<!\w)[A-Za-z][A-Za-z0-9_]*(?!\w)", QUANTITY.sub(" ", fa)))
    for term, forms in locks.items():
        if occurrences(en, term):
            for form in sorted(forms, key=len, reverse=True):
                if occurrences(fa, form):
                    fa = re.sub(r"(?<!\w)" + re.escape(form) + r"(?!\w)", lambda _: term, fa)
                    shared.add(term)
    if len(shared) < 2:
        return {}, {}
    labels = re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, sorted(shared, key=len, reverse=True))) + r")(?!\w)")
    return labelled_values(en, labels), labelled_values(fa, labels)
