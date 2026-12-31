import SixPairs

open Finset
namespace Square719

/- Each ordered list has a support B of four points. Its score can depend on the
   ordering, and the same B may occur many times in the outer sum. -/
def quadWeight (n x y : ℕ) : ℕ := if x = y then 1 else n - 5

def quadLocal (n : ℕ) (B : Points) (a : ℕ → ℤ) (S : Points) : ℤ :=
  if B ⊆ S then
    ∑ x ∈ S \ B, ∑ y ∈ S \ B, (quadWeight n x y : ℤ) * (a x * a y)
  else 0

/-- Literal two-remaining-points formula in §5. -/
lemma printed (n : ℕ) (B S : Points) (a : ℕ → ℤ) (h : B ⊆ S)
    {x y : ℕ} (hne : x ≠ y) (hxy : S \ B = {x, y}) :
    quadLocal n B a S = a x^2 + a y^2 + 2 * ((n - 5 : ℕ) : ℤ) * a x * a y := by
  simp only [quadLocal, h, ite_true, hxy, sum_pair hne]
  simp [quadWeight, hne, hne.symm]
  ring

lemma quad_factors (V B : Points) (hB : B ∈ V.powersetCard 4)
    (x : ℕ) (hx : x ∈ V \ B) (y : ℕ) (hy : y ∈ V \ B) :
    let D := insert x B ∪ insert y B
    D ⊆ V ∧ D.card ≤ 6 ∧
       (V.card - D.card).choose (6 - D.card) * quadWeight V.card x y = V.card - 5 := by
  obtain ⟨hbv, hb4⟩ := mem_powersetCard.mp hB
  obtain ⟨hxv, hxb⟩ := mem_sdiff.mp hx
  obtain ⟨hyv, hyb⟩ := mem_sdiff.mp hy
  dsimp only
  refine ⟨union_subset (insert_subset hxv hbv) (insert_subset hyv hbv), ?_⟩
  have he : insert x B ∪ insert y B = insert x (insert y B) := by
    ext z
    simp only [mem_insert, mem_union]
    grind
  rw [he]
  by_cases same : x = y
  · subst y
    simp [quadWeight, card_insert_of_notMem hxb, hb4]
  · have hnx : x ∉ insert y B := by simp [same, hxb]
    simp [quadWeight, same, card_insert_of_notMem hnx, card_insert_of_notMem hyb, hb4]

lemma quad_restrict {S V : Points} (h : S ⊆ V) (B : Points) (a : ℕ → ℤ) :
    quadLocal V.card B a S =
      scatter (V \ B) (fun x => insert x B) a (quadWeight V.card) S := by
  unfold quadLocal scatter
  by_cases hb : B ⊆ S
  · have eq : {x ∈ V \ B | insert x B ⊆ S} = S \ B := by
      ext x
      simp only [mem_filter, mem_sdiff, insert_subset_iff]
      exact ⟨fun ⟨⟨_, d⟩, s, _⟩ => ⟨s, d⟩, fun ⟨s, d⟩ => ⟨⟨h s, d⟩, s, hb⟩⟩
    simp only [hb, ite_true, eq]
  · simp [insert_subset_iff, hb]

/-- §5, second identity, allowing any index set of ordered roots. -/
theorem W4 {ι : Type} (V : Points) (R : Finset ι) (B : ι → Points)
    (hB : ∀ i ∈ R, B i ∈ V.powersetCard 4) (a : ι → ℕ → ℤ) :
    ∑ S ∈ V.powersetCard 6, ∑ i ∈ R, quadLocal V.card (B i) (a i) S =
    ((V.card - 5 : ℕ) : ℤ) * ∑ i ∈ R, (∑ x ∈ V \ B i, a i x)^2 := by
  rw [sum_comm, mul_sum]
  refine sum_congr rfl fun i hi => ?_
  rw [← sum_scatter (V \ B i) (fun x => insert x (B i)) (a i) (quadWeight V.card) V
    (V.card - 5) (quad_factors V (B i) (hB i hi))]
  exact sum_congr rfl fun S hS => quad_restrict (mem_powersetCard.mp hS).1 (B i) (a i)

end Square719
