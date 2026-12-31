import Mathlib.Data.Finset.Powerset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Ring

open Finset
namespace Square719

/- A local ordered quadratic form on extensions whose full support lies in S. -/
variable {ι : Type} (I : Finset ι) (U : ι → Finset ℕ) (a : ι → ℤ) (w : ι → ι → ℕ)

def scatter (S : Finset ℕ) : ℤ :=
  ∑ i ∈ I with U i ⊆ S, ∑ j ∈ I with U j ⊆ S, (w i j : ℤ) * (a i * a j)

lemma expand (S : Finset ℕ) :
    scatter I U a w S =
    ∑ i ∈ I, ∑ j ∈ I, if U i ∪ U j ⊆ S then (w i j : ℤ) * (a i * a j) else 0 := by
  unfold scatter
  rw [sum_filter]
  refine sum_congr rfl fun i _ => ?_
  by_cases h : U i ⊆ S
  · simp only [union_subset_iff, h, true_and, ite_true, sum_filter]
  · simp [union_subset_iff, h]

/-- Every ordered product has the same total coefficient after distribution. -/
theorem sum_scatter (V : Finset ℕ) (K : ℕ)
    (hc : ∀ i ∈ I, ∀ j ∈ I, let D := U i ∪ U j
      D ⊆ V ∧ D.card ≤ 6 ∧ (V.card - D.card).choose (6 - D.card) * w i j = K) :
    ∑ S ∈ V.powersetCard 6, scatter I U a w S =
    (K : ℤ) * (∑ i ∈ I, a i)^2 := by
  simp only [expand]
  rw [sum_comm, sq, sum_mul]
  simp only [mul_sum]
  refine sum_congr rfl fun i hi => ?_
  rw [sum_comm]
  refine sum_congr rfl fun j hj => ?_
  obtain ⟨hsub, hsize, hmult⟩ := hc i hi j hj
  rw [← sum_filter, sum_const, card_filter_powersetCard_subset _ _ _ hsub hsize,
    nsmul_eq_mul, ← mul_assoc, ← Int.natCast_mul, hmult]

end Square719
