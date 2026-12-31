import SixPrices

open Finset
namespace Square719

/- Indices start at zero. The first channel uses both indicators symmetrically.
   Reversing the orientation in the second channel changes all signs at once. -/
def nine (r : ℕ → ℤ) (i X Y : ℕ) : ℤ := r (3*i + X + Y)
def three (r : ℕ → ℤ) (i X Y : ℕ) : ℤ := r i * ((X : ℤ) - Y)

theorem index_bounds (i X Y : ℕ) (hi : i ≤ 2) (hx : X ≤ 1) (hy : Y ≤ 1) :
    i < 3 ∧ 3*i + X + Y < 9 := by omega

theorem flip (r : ℕ → ℤ) (i X Y j Z T : ℕ) :
    nine r i Y X = nine r i X Y ∧
    three r i Y X * three r j T Z = three r i X Y * three r j Z T := by
  constructor
  · unfold nine
    rw [add_right_comm]
  · unfold three
    ring

/-- An eligible root inside a six-set contributes the printed polynomial
    for exactly the complementary pair. No distinctness of the scores is needed. -/
theorem quad_formula {S B : Points} (hS : S.card = 6) (hB : B.card = 4) (h : B ⊆ S)
    (n : ℕ) (a : ℕ → ℤ) :
    ∃ x y, x ≠ y ∧ S \ B = {x, y} ∧
      quadLocal n B a S = a x^2 + a y^2 + 2 * ((n - 5 : ℕ) : ℤ) * a x * a y := by
  have hc : (S \ B).card = 2 := by rw [card_sdiff_of_subset h, hS, hB]
  obtain ⟨x, y, ne, he⟩ := card_eq_two.mp hc
  exact ⟨x, y, ne, he, printed n B S a h ne he⟩

/-- One may loop over pairs of S directly, as the evaluator does. -/
theorem pair_formula {S V : Points} (h : S ⊆ V) (n : ℕ) (a : Points → Points → ℤ) :
    ∑ p ∈ V.powersetCard 2, pairLocal n p (a p) S =
    ∑ p ∈ S.powersetCard 2, ∑ q ∈ (S \ p).powersetCard 2, ∑ r ∈ (S \ p).powersetCard 2,
      (pairWeight n q r : ℤ) * (a p q * a p r) := by
  have sub : {p ∈ V.powersetCard 2 | p ⊆ S} = S.powersetCard 2 := by
    ext p
    simp only [mem_filter, mem_powersetCard]
    exact ⟨fun ⟨⟨_, c⟩, s⟩ => ⟨s, c⟩, fun ⟨s, c⟩ => ⟨⟨s.trans h, c⟩, s⟩⟩
  unfold pairLocal
  rw [← sum_filter, sub]

end Square719
