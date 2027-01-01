from evaluation.answer_validator import normalize_guess, evaluate_attempt
from player.persona_prompts import PERSONA_LIMITS


def test_guess_normalization():
    assert normalize_guess("  wicket ") == "WICKET"
    assert normalize_guess("") == ""


def test_evaluation_and_miss_limit():
    assert evaluate_attempt("sports_fan", "1D", " wicket ", "WICKET")["correct"]
    result = evaluate_attempt("sports_fan", "2D", "", "MEDAL")
    assert not result["correct"]
    assert result["miss_limit"] == PERSONA_LIMITS["sports_fan"]
