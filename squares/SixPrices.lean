import SixQuads
import Mathlib.Algebra.Order.Ring.Int

open Finset
namespace Square719

/- Each vector in the certificate gives one function of S. Use an arbitrary finite
   set of vector IDs, so multiplicities and different root types are allowed. -/
def isSquare (V : Points) (W : Points → ℤ) : Prop :=
  (∃ a : Points → Points → ℤ,
    ∀ S ∈ V.powersetCard 6, W S = ∑ p ∈ V.powersetCard 2, pairLocal V.card p (a p) S) ∨
  (∃ (R : Finset ℕ) (B : ℕ → Points) (a : ℕ → ℕ → ℤ),
    (∀ i ∈ R, B i ∈ V.powersetCard 4) ∧
    ∀ S ∈ V.powersetCard 6, W S = ∑ i ∈ R, quadLocal V.card (B i) (a i) S)

theorem square_nonneg {V : Points} (hn : 6 ≤ V.card) {W : Points → ℤ}
    (h : isSquare V W) : 0 ≤ ∑ S ∈ V.powersetCard 6, W S := by
  rcases h with ⟨a, ha⟩ | ⟨R, B, a, hb, ha⟩
  · rw [sum_congr rfl ha, W2 V hn a]
    exact mul_nonneg (Int.natCast_nonneg _) (sum_nonneg fun _ _ => sq_nonneg _)
  · rw [sum_congr rfl ha, W4 V R B hb a]
    exact mul_nonneg (Int.natCast_nonneg _) (sum_nonneg fun _ _ => sq_nonneg _)

variable {κ : Type} {V : Points} {K : Finset κ} {c : κ → ℤ} {W : κ → Points → ℤ}

theorem penalty_nonneg (hn : 6 ≤ V.card)
    (hc : ∀ i ∈ K, 0 ≤ c i) (hw : ∀ i ∈ K, isSquare V (W i)) :
    0 ≤ ∑ S ∈ V.powersetCard 6, ∑ i ∈ K, c i * W i S := by
  rw [sum_comm]
  refine sum_nonneg fun i hi => ?_
  rw [← mul_sum]
  exact mul_nonneg (hc i hi) (square_nonneg hn (hw i hi))

/-- The subtraction in the six-point record preserves the stated aggregate bound.
    The input is a bound for the adjusted score, not for individual squares. -/
theorem six_lower (hn : 6 ≤ V.card)
    (hc : ∀ i ∈ K, 0 ≤ c i) (hw : ∀ i ∈ K, isSquare V (W i))
    (base : Points → ℤ) (m : ℤ)
    (h : ∀ S ∈ V.powersetCard 6, m ≤ base S - ∑ i ∈ K, c i * W i S) :
    (V.card.choose 6 : ℤ) * m ≤ ∑ S ∈ V.powersetCard 6, base S := by
  have lower := sum_le_sum h
  rw [sum_const, nsmul_eq_mul, card_powersetCard, sum_sub_distrib] at lower
  exact lower.trans (sub_le_self _ (penalty_nonneg hn hc hw))

end Square719
