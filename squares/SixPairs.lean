import SixSupport

open Finset
namespace Square719
abbrev Points := Finset ℕ

/-- Two-point root and two ordered extensions. -/
def pairWeight (n : ℕ) (q r : Points) : ℕ :=
  if q = r then 2 else if (q ∩ r).card = 1 then n - 4 else (n - 4) * (n - 5)

def pairLocal (n : ℕ) (p : Points) (a : Points → ℤ) (S : Points) : ℤ :=
  if p ⊆ S then
    ∑ q ∈ (S \ p).powersetCard 2, ∑ r ∈ (S \ p).powersetCard 2,
      (pairWeight n q r : ℤ) * (a q * a r)
  else 0

private lemma aug (p q r : Points) : (p ∪ q) ∪ (p ∪ r) = p ∪ (q ∪ r) := by
  ext i
  simp only [mem_union]
  grind

lemma pair_factors (V p q r : Points) (hn : 6 ≤ V.card)
    (hp : p ∈ V.powersetCard 2)
    (hq : q ∈ (V \ p).powersetCard 2) (hr : r ∈ (V \ p).powersetCard 2) :
    let D := (p ∪ q) ∪ (p ∪ r)
    D ⊆ V ∧ D.card ≤ 6 ∧
      (V.card - D.card).choose (6 - D.card) * pairWeight V.card q r =
      (V.card - 4) * (V.card - 5) := by
  obtain ⟨hpv, hp2⟩ := mem_powersetCard.mp hp
  obtain ⟨hqs, hq2⟩ := mem_powersetCard.mp hq
  obtain ⟨hrs, hr2⟩ := mem_powersetCard.mp hr
  obtain ⟨hv, hd⟩ := subset_sdiff.mp (union_subset hqs hrs)
  dsimp only
  rw [aug, card_union_of_disjoint hd.symm, hp2]
  refine ⟨union_subset hpv hv, ?_, ?_⟩
  · have := card_union_add_card_inter q r
    omega
  have hd2 : (V.card - 4).choose 2 * 2 = (V.card - 4) * (V.card - 5) := by
    have hc := Nat.add_one_mul_choose_eq (V.card - 5) 1
    rw [show V.card - 5 + 1 = V.card - 4 by omega, Nat.choose_one_right] at hc
    exact hc.symm
  by_cases he : q = r
  · subst r
    simp only [union_idempotent, hq2, pairWeight, ite_true]
    exact hd2
  have hlt : (q ∩ r).card < 2 := by
    by_contra! h
    have le : q ⊆ r := by
      have sub : q ∩ r ⊆ q := inter_subset_left
      rw [← eq_of_subset_of_card_le sub (by omega)]
      exact inter_subset_right
    exact he (eq_of_subset_of_card_le le (by omega))
  have hi := card_union_add_card_inter q r
  by_cases ho : (q ∩ r).card = 1
  · rw [show (q ∪ r).card = 3 by omega]
    simp [pairWeight, he, ho, Nat.mul_comm]
  · rw [show (q ∪ r).card = 4 by omega]
    simp [pairWeight, he, ho]
lemma pair_restrict {S V : Points} (h : S ⊆ V) (p : Points) (a : Points → ℤ) :
    pairLocal V.card p a S =
      scatter ((V \ p).powersetCard 2) (fun q => p ∪ q) a (pairWeight V.card) S := by
  unfold pairLocal scatter
  by_cases hp : p ⊆ S
  · have eq : {q ∈ (V \ p).powersetCard 2 | p ∪ q ⊆ S} = (S \ p).powersetCard 2 := by
      ext q
      simp only [mem_filter, mem_powersetCard, union_subset_iff, subset_sdiff]
      exact ⟨fun ⟨⟨⟨_, d⟩, c⟩, _, s⟩ => ⟨⟨s, d⟩, c⟩,
        fun ⟨⟨s, d⟩, c⟩ => ⟨⟨⟨s.trans h, d⟩, c⟩, hp, s⟩⟩
    simp only [hp, ite_true, eq]
  · simp [union_subset_iff, hp]

/-- §5, first identity for an arbitrary (possibly signed) table of scores. -/
theorem W2 (V : Points) (hn : 6 ≤ V.card) (a : Points → Points → ℤ) :
    ∑ S ∈ V.powersetCard 6, ∑ p ∈ V.powersetCard 2, pairLocal V.card p (a p) S =
    (((V.card - 4) * (V.card - 5) : ℕ) : ℤ) *
      ∑ p ∈ V.powersetCard 2, (∑ q ∈ (V \ p).powersetCard 2, a p q)^2 := by
  rw [sum_comm, mul_sum]
  refine sum_congr rfl fun p hp => ?_
  rw [← sum_scatter ((V \ p).powersetCard 2) (fun q => p ∪ q) (a p) (pairWeight V.card) V
    ((V.card - 4) * (V.card - 5)) (fun q hq r hr => pair_factors V p q r hn hp hq hr)]
  exact sum_congr rfl fun S hS => pair_restrict (mem_powersetCard.mp hS).1 p (a p)
end Square719
