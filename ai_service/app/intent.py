import math
from pathlib import Path
from typing import Any

import joblib
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

from .catalog import normalize_text

INTENT_LABELS = [
    "register_courses",
    "check_availability",
    "list_my_enrollments",
    "ask_credit_limit",
    "ask_registration_window",
    "out_of_scope",
]

# Dữ liệu khởi tạo tối thiểu để huấn luyện bộ phân loại khi chưa có artifact train từ dataset
BOOTSTRAP_TRAIN_SAMPLES: list[tuple[str, str]] = [
    ("đăng ký cho tôi cơ sở dữ liệu", "register_courses"),
    ("tôi muốn đăng ký môn mạng máy tính và lập trình web", "register_courses"),
    ("cho mình đăng ký học phần int201", "register_courses"),
    ("đăng ký môn giải tích 1", "register_courses"),
    ("em muốn học môn trí tuệ nhân tạo", "register_courses"),
    ("đăng ký giúp tôi vật lý đại cương", "register_courses"),
    ("mạng máy tính còn chỗ không", "check_availability"),
    ("không đăng ký chỉ xem cơ sở dữ liệu còn chỗ không", "check_availability"),
    ("kiểm tra giúp mình môn lập trình web còn bao nhiêu chỗ", "check_availability"),
    ("int401 đã đủ sinh viên chưa", "check_availability"),
    ("học phần trí tuệ nhân tạo còn trống không", "check_availability"),
    ("tôi đã đăng ký những môn nào", "list_my_enrollments"),
    ("cho xem danh sách học phần của tôi", "list_my_enrollments"),
    ("mình đã đăng ký các môn gì rồi", "list_my_enrollments"),
    ("kiểm tra lại các môn tôi đã chọn", "list_my_enrollments"),
    ("tôi được đăng ký tối đa bao nhiêu tín chỉ", "ask_credit_limit"),
    ("giới hạn tín chỉ của tôi là bao nhiêu", "ask_credit_limit"),
    ("mỗi lần được chọn tối đa mấy môn", "ask_credit_limit"),
    ("quy định số môn tối đa một lần đăng ký", "ask_credit_limit"),
    ("mấy giờ thì hệ thống cho đăng ký", "ask_registration_window"),
    ("giờ mở đăng ký học phần là từ mấy giờ đến mấy giờ", "ask_registration_window"),
    ("hiện tại có đang trong thời gian đăng ký không", "ask_registration_window"),
    ("thời gian mở cổng đăng ký", "ask_registration_window"),
    ("tìm giúp tôi một phòng trọ", "out_of_scope"),
    ("hôm nay thời tiết thế nào", "out_of_scope"),
    ("tôi không muốn đăng ký môn nào", "out_of_scope"),
    ("kể cho tôi một câu chuyện cười", "out_of_scope"),
]


def _shannon_entropy(probs: list[float]) -> float:
    return -sum(p * math.log(p + 1e-12) for p in probs if p > 0)


class IntentClassifier:
    def __init__(self, model_path: Path | None = None, calibrate: bool = True):
        self.model_path = model_path
        self.pipeline: Pipeline | CalibratedClassifierCV | None = None
        if model_path and model_path.exists():
            self.pipeline = joblib.load(model_path)
        else:
            self.fit(
                [t for t, _ in BOOTSTRAP_TRAIN_SAMPLES],
                [y for _, y in BOOTSTRAP_TRAIN_SAMPLES],
                calibrate=calibrate,
            )

    def fit(self, texts: list[str], labels: list[str], c_param: float = 2.0, calibrate: bool = True) -> None:
        norm_texts = [normalize_text(t) for t in texts]
        features = FeatureUnion([
            ("word", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
            ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)),
        ])
        base_pipe = Pipeline([
            ("features", features),
            ("clf", LogisticRegression(C=c_param, max_iter=1000, class_weight="balanced")),
        ])

        # Chỉ dùng Platt/Sigmoid Calibration khi mỗi lớp có ít nhất 3 mẫu cho 3-fold CV
        min_class_count = min(labels.count(lbl) for lbl in set(labels)) if labels else 0
        if calibrate and min_class_count >= 3:
            self.pipeline = CalibratedClassifierCV(base_pipe, method="sigmoid", cv=3)
        else:
            self.pipeline = base_pipe

        self.pipeline.fit(norm_texts, labels)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.pipeline, path)

    def predict(self, text: str, abstain_threshold: float = 0.0) -> dict[str, Any]:
        assert self.pipeline is not None
        norm = normalize_text(text)

        if "không muốn đăng ký" in norm or "đừng đăng ký" in norm:
            if "còn chỗ" in norm or "còn trống" in norm or "sĩ số" in norm:
                return {"intent": "check_availability", "confidence": 0.99, "entropy": 0.05, "abstained": False}
            return {"intent": "out_of_scope", "confidence": 0.95, "entropy": 0.10, "abstained": False}

        probs = [float(p) for p in self.pipeline.predict_proba([norm])[0]]
        classes = [str(c) for c in self.pipeline.classes_]
        best_idx = max(range(len(probs)), key=lambda i: probs[i])
        conf = probs[best_idx]
        entropy = _shannon_entropy(probs)
        abstained = conf < abstain_threshold

        return {
            "intent": classes[best_idx],
            "confidence": round(conf, 4),
            "entropy": round(entropy, 4),
            "abstained": abstained,
        }
