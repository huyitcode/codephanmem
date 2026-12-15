import re
from difflib import SequenceMatcher
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .catalog import normalize_text
from .phonetic_vi import normalize_cross_lingual, phonetic_similarity

try:
    from rapidfuzz import fuzz
except ImportError:
    fuzz = None


DIGIT_WORDS = {
    "không": "0",
    "linh": "0",
    "lẻ": "0",
    "một": "1",
    "mốt": "1",
    "hai": "2",
    "ba": "3",
    "bốn": "4",
    "tư": "4",
    "năm": "5",
    "lăm": "5",
    "sáu": "6",
    "bảy": "7",
    "bẩy": "7",
    "tám": "8",
    "chín": "9",
}

PREFIX_PHONETICS = {
    "i en tê": "INT",
    "i nờ tê": "INT",
    "in tê": "INT",
    "in tơ": "INT",
    "int": "INT",
    "mát": "MATH",
    "mát th": "MATH",
    "math": "MATH",
    "phi": "PHY",
    "pê hát y": "PHY",
    "phy": "PHY",
    "e en gi": "ENG",
    "eng": "ENG",
    "gi en": "GEN",
    "gen": "GEN",
}

CONJUNCTION_SPLIT_RE = re.compile(r"\b(?:và|với|cùng|kèm|cộng)\b|[,;]", flags=re.IGNORECASE)
AMBIGUOUS_SHORT_TOKENS = {"ai"}


class SemanticCourseIndex:
    """Chỉ mục ngữ nghĩa lai (SentenceTransformer nếu có, fallback TF-IDF char/word) cho danh mục môn học."""

    def __init__(self, courses: list[dict[str, Any]]):
        self.courses = courses
        self.docs = [
            normalize_text(f"{c['course_name']} {' '.join(c.get('aliases', []))}")
            for c in courses
        ]
        self._vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), sublinear_tf=True)
        self._matrix = self._vectorizer.fit_transform(self.docs) if self.docs else None

    def score_all(self, query: str) -> list[float]:
        if self._matrix is None or not query.strip():
            return [0.0] * len(self.courses)
        q_vec = self._vectorizer.transform([normalize_text(query)])
        sims = cosine_similarity(q_vec, self._matrix)[0]
        return [float(s) for s in sims]


def _similarity(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    if fuzz is not None:
        return fuzz.ratio(a, b) / 100.0
    return SequenceMatcher(None, a, b).ratio()


def _partial_similarity(query: str, target: str) -> float:
    if not query or not target:
        return 0.0
    if fuzz is not None:
        return fuzz.token_set_ratio(query, target) / 100.0
    return SequenceMatcher(None, query, target).ratio()


def normalize_code_in_context(text: str, catalog: dict[str, Any]) -> tuple[str, list[dict[str, str]]]:
    """
    Chỉ chuẩn hóa cách đọc chữ cái + chữ số trong ngữ cảnh có tiền tố mã môn hoặc mẫu mã học phần.
    Giữ nguyên các số nằm ngoài ngữ cảnh mã môn (ví dụ "2 môn", "15 tín chỉ").
    """
    normalized = normalize_text(text)
    trace: list[dict[str, str]] = []
    valid_prefixes = {c["course_code"].rstrip("0123456789").upper() for c in catalog.get("courses", [])}

    digit_pattern = "|".join(sorted(DIGIT_WORDS.keys(), key=len, reverse=True))
    for spoken_prefix, code_prefix in sorted(PREFIX_PHONETICS.items(), key=lambda x: len(x[0]), reverse=True):
        if code_prefix not in valid_prefixes:
            continue
        pattern = re.compile(
            rf"\b{re.escape(spoken_prefix)}\s+((?:(?:{digit_pattern}|\d)\s*){{2,4}})\b",
            flags=re.UNICODE,
        )

        def _replace(match: re.Match) -> str:
            raw_span = match.group(0)
            digits_raw = match.group(1).strip().split()
            digits = []
            for tok in digits_raw:
                if tok.isdigit():
                    digits.append(tok)
                elif tok in DIGIT_WORDS:
                    digits.append(DIGIT_WORDS[tok])
            if len(digits) >= 2:
                code = f"{code_prefix}{''.join(digits)}"
                trace.append({"from": raw_span, "to": code.lower()})
                return code.lower()
            return raw_span

        normalized = pattern.sub(_replace, normalized)

    spaced_code_re = re.compile(r"\b([a-z]{2,5})\s+(\d)\s+(\d)\s+(\d)\b")
    normalized = spaced_code_re.sub(lambda m: f"{m.group(1)}{m.group(2)}{m.group(3)}{m.group(4)}", normalized)

    return normalized, trace


def _split_clauses(text: str) -> list[str]:
    parts = [p.strip() for p in CONJUNCTION_SPLIT_RE.split(text) if p.strip()]
    return parts if parts else [text]


def resolve_courses(
    transcript_raw: str,
    catalog: dict[str, Any],
    mode: str = "P",
    fuzzy_threshold: float = 0.78,
    margin_threshold: float = 0.08,
    semantic_index: SemanticCourseIndex | None = None,
) -> dict[str, Any]:
    """
    Ánh xạ học phần hỗ trợ các cấu hình thí nghiệm:
    - B0: chỉ khớp chính xác tên/bí danh/mã
    - B1: chính xác + fuzzy matching có ngưỡng (không chuẩn hóa ngữ cảnh, không biên mơ hồ)
    - P: chuẩn hóa ngữ cảnh mã môn + ánh xạ đa bằng chứng + biên mơ hồ
    - P+Hybrid: P + điểm ngữ âm tiếng Việt + điểm tương đồng ngữ nghĩa
    - P-N: bỏ chuẩn hóa ngữ cảnh
    - P-M: bỏ biên mơ hồ
    """
    use_contextual_norm = mode in ("P", "P-M", "P+Hybrid")
    use_fuzzy = mode in ("B1", "P", "P-N", "P-M", "P+Hybrid")
    use_margin = mode in ("P", "P-N", "P+Hybrid")
    use_hybrid = mode in ("P+Hybrid",)

    norm_raw = normalize_text(transcript_raw)
    if use_contextual_norm:
        norm_text, trace = normalize_code_in_context(transcript_raw, catalog)
        if use_hybrid:
            norm_text = normalize_cross_lingual(norm_text)
    else:
        norm_text, trace = norm_raw, []

    courses = catalog.get("courses", [])
    if use_hybrid and semantic_index is None:
        semantic_index = SemanticCourseIndex(courses)

    # Protect full names containing conjunctions before splitting multi-course requests.
    protected = norm_text
    for course in sorted(courses, key=lambda c: -len(c["normalized_name"])):
        name = course["normalized_name"]
        if CONJUNCTION_SPLIT_RE.search(name):
            protected = re.sub(rf"(?<!\w){re.escape(name)}(?!\w)", course["course_code"].lower(), protected)
    clauses = _split_clauses(protected)
    rankings = []

    resolved_codes: list[str] = []
    candidates_out: list[dict[str, Any]] = []
    requires_clarification = False
    status = "resolved"

    unknown_code_matches = re.findall(r"\b([a-z]{2,5}\d{3})\b", norm_text)
    known_codes_lower = {c["course_code"].lower(): c for c in courses}

    for clause in clauses:
        tokens = clause.split()
        if all(t in AMBIGUOUS_SHORT_TOKENS or len(t) <= 2 for t in tokens):
            if "ai" in tokens and "trí tuệ nhân tạo" not in clause and "int501" not in clause:
                requires_clarification = True
                status = "ambiguous"
                continue

        clause_codes = re.findall(r"\b([a-z]{2,5}\d{3})\b", clause)
        matched_in_clause = False
        for cc in clause_codes:
            if cc in known_codes_lower:
                code = known_codes_lower[cc]["course_code"]
                if code not in resolved_codes:
                    resolved_codes.append(code)
                matched_in_clause = True
            else:
                status = "unknown_course"
                requires_clarification = True
        if matched_in_clause:
            continue

        exact_hits = []
        for c in courses:
            names = [c["normalized_name"]] + c.get("normalized_aliases", [])
            for n in names:
                if n and len(n) >= 3 and re.search(rf"(?<!\w){re.escape(n)}(?!\w)", clause):
                    exact_hits.append(c)
                    break

        if len(exact_hits) == 1:
            code = exact_hits[0]["course_code"]
            if code not in resolved_codes:
                resolved_codes.append(code)
            continue
        if len(exact_hits) > 1:
            requires_clarification = True
            status = "ambiguous"
            for c in exact_hits[:3]:
                candidates_out.append({
                    "course_code": c["course_code"],
                    "course_name": c["course_name"],
                    "credits": c["credits"],
                    "score": 1.0,
                })
            continue

        if not use_fuzzy:
            requires_clarification = True
            status = "missing"
            continue

        cleaned_clause = re.sub(
            r"\b(tôi|mình|em|muốn|đăng ký|học phần|môn|cho|xin|xem|kiểm tra|còn chỗ|không|với|làm ơn|giúp)\b",
            " ",
            clause,
        )
        cleaned_clause = re.sub(r"\s+", " ", cleaned_clause).strip()
        if len(cleaned_clause) < 3:
            if cleaned_clause:
                requires_clarification = True
                status = "missing"
            continue

        sem_scores = semantic_index.score_all(cleaned_clause) if (use_hybrid and semantic_index) else [0.0] * len(courses)

        scored: list[tuple[float, dict[str, Any]]] = []
        for idx, c in enumerate(courses):
            targets = [c["normalized_name"]] + [a for a in c.get("normalized_aliases", []) if len(a) >= 3]
            best_lex = max((_partial_similarity(cleaned_clause, t) for t in targets), default=0.0)
            name_sim = _similarity(cleaned_clause, c["normalized_name"])
            lex_score = max(best_lex, name_sim)

            if use_hybrid:
                phon_score = max(phonetic_similarity(cleaned_clause, t) for t in targets)
                sem_score = sem_scores[idx]
                score = 0.50 * lex_score + 0.30 * phon_score + 0.20 * sem_score
                # Nếu ngữ âm gần như trùng khớp (lỗi ASR nhẹ l/n, s/x), ưu tiên giữ điểm cao
                if phon_score >= 0.88:
                    score = max(score, phon_score * 0.95)
            else:
                score = lex_score

            scored.append((score, c))

        scored.sort(key=lambda x: x[0], reverse=True)
        if not scored:
            continue

        top1_score, top1_course = scored[0]
        top2_score = scored[1][0] if len(scored) > 1 else 0.0

        rankings.append([round(top1_score, 5), round(top2_score, 5)])
        if top1_score < fuzzy_threshold - 0.15:
            requires_clarification = True
            status = "missing"
        if top1_score >= fuzzy_threshold:
            if use_margin and (top1_score - top2_score) < margin_threshold and top2_score >= (fuzzy_threshold - 0.05):
                requires_clarification = True
                status = "ambiguous"
                for sc, c in scored[:3]:
                    if sc >= fuzzy_threshold - 0.10:
                        candidates_out.append({
                            "course_code": c["course_code"],
                            "course_name": c["course_name"],
                            "credits": c["credits"],
                            "score": round(sc, 3),
                        })
            else:
                code = top1_course["course_code"]
                if code not in resolved_codes:
                    resolved_codes.append(code)
        elif top1_score >= (fuzzy_threshold - 0.15):
            requires_clarification = True
            status = "ambiguous"
            for sc, c in scored[:3]:
                if sc >= (fuzzy_threshold - 0.18):
                    candidates_out.append({
                        "course_code": c["course_code"],
                        "course_name": c["course_name"],
                        "credits": c["credits"],
                        "score": round(sc, 3),
                    })

    for uc in unknown_code_matches:
        if uc not in known_codes_lower:
            status = "unknown_course"
            requires_clarification = True

    if not resolved_codes and not requires_clarification:
        status = "missing"
        requires_clarification = True

    seen_cand = set()
    unique_candidates = []
    for cand in candidates_out:
        if cand["course_code"] not in seen_cand:
            seen_cand.add(cand["course_code"])
            unique_candidates.append(cand)

    return {
        "transcript_normalized": norm_text,
        "normalization_trace": trace,
        "fuzzy_scores": rankings,
        "course_codes": resolved_codes,
        "resolution_status": status,
        "requires_clarification": requires_clarification,
        "candidates": unique_candidates[:3],
    }
