import pytest

from app.pricing import QuoteError, apply_promo, compute_quote


@pytest.mark.parametrize("code", [None, "", "   "])
def test_sans_code_devis_inchange(code):
    q = compute_quote("team", 12, billing="yearly")
    assert apply_promo(q, code) == q


def test_lancement10_sur_team():
    q = apply_promo(compute_quote("team", 12, billing="yearly"), "LANCEMENT10")
    assert q.yearly_total == 810.0
    assert q.monthly_total == 90.0


def test_code_insensible_casse_et_espaces():
    q = apply_promo(compute_quote("team", 12, billing="yearly"), "  lancement10 ")
    assert q.yearly_total == 810.0


def test_remise_cumulee_plafonnee():
    q = apply_promo(compute_quote("enterprise", 25, billing="yearly"), "PARTENAIRE20")
    assert q.yearly_total == 1260.0


@pytest.mark.parametrize(
    "plan, seats, billing, code, message",
    [
        ("team", 12, "yearly", "NOEL50", "inconnu"),
        ("team", 12, "monthly", "LANCEMENT10", "annuelle"),
        ("starter", 10, "yearly", "PARTENAIRE20", "plan"),
        ("team", 3, "yearly", "LANCEMENT10", "sièges"),
    ],
)
def test_code_refuse(plan, seats, billing, code, message):
    q = compute_quote(plan, seats, billing)
    with pytest.raises(QuoteError, match=message):
        apply_promo(q, code)
