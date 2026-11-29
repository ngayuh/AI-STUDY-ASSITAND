
# AI STUDY ASSISTANT
# Sistem Evaluasi Model AI

WEIGHTS = {
    "accuracy": 30,
    "document_understanding": 25,
    "explanation_quality": 20,
    "hallucination_avoidance": 15,
    "response_speed": 10
}


def calculate_score(scores):
    """
    Menghitung nilai akhir berdasarkan bobot.
    Skor setiap kriteria: 1 sampai 5.
    """

    total = 0

    for criterion, weight in WEIGHTS.items():
        score = scores.get(criterion, 0)

        if not 1 <= score <= 5:
            raise ValueError(
                f"Skor {criterion} harus antara 1 dan 5"
            )

        total += (score / 5) * weight

    return round(total, 2)


def show_result(model_name, scores):
    result = calculate_score(scores)

    print("=" * 40)
    print("MODEL:", model_name)
    print("HASIL PENILAIAN")

    for criterion, score in scores.items():
        print(f"{criterion}: {score}/5")

    print("-" * 40)
    print("NILAI AKHIR:", result, "/ 100")


if __name__ == "__main__":

    # Contoh nilai sementara untuk simulasi
    example_scores = {
        "accuracy": 4,
        "document_understanding": 5,
        "explanation_quality": 4,
        "hallucination_avoidance": 4,
        "response_speed": 5
    }

    show_result("Contoh Model AI", example_scores)
