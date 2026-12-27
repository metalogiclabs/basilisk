import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

open Real

-- The secant slope of sin on [x,y] dominates the mean of its endpoint derivatives.
theorem chord (x y : ℝ) (hx : 0 ≤ x) (hxy : x ≤ y) (hy : y ≤ π / 2) :
    (y - x) * (cos x + cos y) ≤ 2 * (sin y - sin x) := by
  have ht : (y-x)/2 < π/2 := by linarith [pi_pos]
  have hc := cos_pos_of_mem_Ioo (x := (y-x)/2) ⟨by linarith [pi_pos], ht⟩
  have hm := cos_nonneg_of_mem_Icc (x := (y+x)/2) ⟨by linarith [pi_pos], by linarith⟩
  have t := le_tan (x := (y-x)/2) (by linarith) ht
  rw [tan_eq_sin_div_cos, le_div_iff₀ hc] at t
  rw [add_comm (cos x), cos_add_cos, sin_sub_sin]
  linarith only [mul_le_mul_of_nonneg_right t hm]

-- Lowercase variables denote ideal angles. Uppercase variables denote computed angles.
-- Only the one-sided errors that could turn darkness into light are needed.
theorem dark_guard (a b c A B C score eps : ℝ)
    (positive : 0 < eps) (ha : 0 ≤ a) (hb : b ≤ π/2)
    (hA : 0 ≤ A) (hAB : A ≤ B) (hB : B ≤ π/2)
    (sun : sin A - sin a ≤ 5 * eps)
    (planet : sin b - sin B ≤ 5 * eps)
    (separation : C - c ≤ 10 * eps)
    (evaluation : score - (C - (B-A)) * cos B ≤ 7 * eps)
    (useCap : score > 32 * eps) : b-a < c := by
  have hcos := cos_nonneg_of_mem_Icc (x := B) ⟨by linarith [pi_pos], hB⟩
  have ea : (A-a)*cos B ≤ 5*eps := by
    rcases le_total A a with h | h
    · exact (mul_nonpos_of_nonpos_of_nonneg (by linarith) hcos).trans (by linarith)
    have h1 := cos_le_cos_of_nonneg_of_le_pi ha (by linarith [pi_pos]) (h.trans hAB)
    have h2 := cos_le_cos_of_nonneg_of_le_pi hA (by linarith [pi_pos]) hAB
    have h3 := mul_le_mul_of_nonneg_left (show 2*cos B ≤ cos a + cos A by linarith)
      (sub_nonneg.mpr h)
    linarith only [h3, chord a A ha h (hAB.trans hB), sun]
  have eb : (b-B)*cos B ≤ 10*eps := by
    rcases le_total b B with h | h
    · exact (mul_nonpos_of_nonpos_of_nonneg (by linarith) hcos).trans (by linarith)
    have nb := hA.trans (hAB.trans h)
    have h1 := cos_nonneg_of_mem_Icc (x := b) ⟨by linarith [pi_pos], hb⟩
    linarith only [mul_nonneg (sub_nonneg.mpr h) h1, chord B b (hA.trans hAB) h hb, planet]
  by_contra h
  have total := mul_le_mul_of_nonneg_right (le_of_not_gt h) hcos
  have ec := mul_le_mul_of_nonneg_right separation hcos
  linarith only [ea, eb, ec, total, evaluation, useCap,
    mul_le_mul_of_nonneg_left (cos_le_one B) (show 0 ≤ 10*eps by linarith)]

#print axioms chord
#print axioms dark_guard
