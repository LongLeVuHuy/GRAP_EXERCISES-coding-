"""Each row pairs a public exam specification with its eligible question IDs."""

ROWS = [
    (
        "Lý thuyết đồ thị",
        "Dễ",
        2.5,
        ["B01", "B02", "B03", "B04", "B05", "B06", "B07", "T01", "T02", "T03"],
    ),
    (
        "Đường đi ngắn nhất",
        "Dễ – Trung bình",
        2.5,
        [
            "G01",
            "G02",
            "G03",
            "G04",
            "G05",
            "G06",
            "D01",
            "D02",
            "D03",
            "D04",
            "D05",
            "D06",
            "D07",
        ],
    ),
    ("Cây khung nhỏ nhất", "Trung bình", 2.0, ["XM1", "XM2"]),
    ("Đường đi và chu trình", "Khá", 1.5, ["XP1", "XP2"]),
    ("Luồng cực đại", "Khó", 1.5, ["X5C", "X5B"]),
]
plan = [dict(topic=t, difficulty=d, points=w) for t, d, w, _ in ROWS]


def mock(rng):
    return [rng.choice(pool) for *_, pool in ROWS]


def grade(ids, points, scores):
    # Inputs are percentages. Keep thousandths until the final sum.
    earned = {
        p: round(scores[p] * w / 100, 3) for p, w in zip(ids, points, strict=True)
    }
    return dict(earned=earned, total=round(sum(earned.values()), 3))
