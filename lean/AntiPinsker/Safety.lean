import AntiPinsker.Moments

/-!
# Dualidad de momentos y ceguera de seguridad

Cota dual de Chebyshev–Markov–Stieltjes para `2m = 2, 4, 6` y testigos exactos (Teorema 4.1).
-/

open MeasureTheory ProbabilityTheory Set

namespace AntiPinsker

/-- **Dual polinómico.** Si `p ≥ 0`, `p ≥ 1` en `(-∞, t]` y `p` tiene grado `≤ N`, el fallo está
acotado por `E p`, que solo depende de los momentos. -/
theorem dual_bound {N : ℕ} {P : Measure ℝ} (hP : MomentMatch N P) (c : ℕ → ℝ) (t : ℝ)
    (h0 : ∀ x, 0 ≤ ∑ j ∈ Finset.range (N + 1), c j * x ^ j)
    (h1 : ∀ x ≤ t, 1 ≤ ∑ j ∈ Finset.range (N + 1), c j * x ^ j) :
    P.real (Iic t) ≤ ∑ j ∈ Finset.range (N + 1), c j * (gmom j : ℝ) := by
  haveI := hP.prob
  have hi : ∀ j ∈ Finset.range (N + 1), Integrable (fun x : ℝ => c j * x ^ j) P := fun j hj =>
    (hP.integrable j (by simpa [Nat.lt_succ_iff] using hj)).const_mul _
  have e : ∫ x, ∑ j ∈ Finset.range (N + 1), c j * x ^ j ∂P =
      ∑ j ∈ Finset.range (N + 1), c j * (gmom j : ℝ) := by
    rw [integral_finset_sum _ hi]
    refine Finset.sum_congr rfl fun j hj => ?_
    rw [integral_const_mul, hP.moment j (by simpa [Nat.lt_succ_iff] using hj)]
  rw [← e, ← integral_indicator_one measurableSet_Iic]
  refine integral_mono ((integrable_const 1).indicator measurableSet_Iic)
    (integrable_finset_sum _ hi) fun x => ?_
  by_cases hx : x ∈ Iic t
  · simpa [hx] using h1 x hx
  · simpa [hx] using h0 x

/-- Inversos de los números de Christoffel `Σ_{j≤m} h_j(z)²` para `m = 1, 2, 3`. -/
noncomputable def D1 (z : ℝ) : ℝ := 1 + z ^ 2
noncomputable def D2 (z : ℝ) : ℝ := D1 z + (z ^ 2 - 1) ^ 2 / 2
noncomputable def D3 (z : ℝ) : ℝ := D2 z + (z ^ 3 - 3 * z) ^ 2 / 6

/-- **Dos momentos (Cantelli).** -/
theorem hidden_failure_two {P : Measure ℝ} (hP : MomentMatch 2 P) {z : ℝ} (hz : z ≤ 0) :
    P.real (Iic z) ≤ 1 / D1 z := by
  have hD : 0 < D1 z := by unfold D1; positivity
  let c : ℕ → ℝ := fun j => match j with
    | 0 => 1 / D1 z ^ 2 | 1 => 2 * z / D1 z ^ 2 | 2 => z ^ 2 / D1 z ^ 2 | _ => 0
  have ex : ∀ x : ℝ, ∑ j ∈ Finset.range 3, c j * x ^ j = ((1 + z * x) / D1 z) ^ 2 := by
    intro x; simp only [Finset.sum_range_succ, Finset.sum_range_zero, c]; field_simp; ring
  have := dual_bound hP c z (fun x => by rw [ex]; positivity) (fun x hx => by
    rw [ex]
    have : 1 ≤ (1 + z * x) / D1 z := by
      rw [le_div_iff₀ hD]; unfold D1; nlinarith
    nlinarith)
  refine this.trans (le_of_eq ?_)
  simp only [Finset.sum_range_succ, Finset.sum_range_zero, c, gmom]
  field_simp; unfold D1; ring

/-- **Cuatro momentos.** Válida a la izquierda de la raíz menor de `He₂`. -/
theorem hidden_failure_four {P : Measure ℝ} (hP : MomentMatch 4 P) {z : ℝ} (hz : z ≤ -1) :
    P.real (Iic z) ≤ 1 / D2 z := by
  have hD : 0 < D2 z := by unfold D2 D1; positivity
  -- K(x) = A + z x + B x²
  let B : ℝ := (z ^ 2 - 1) / 2
  let A : ℝ := 1 - B
  let c : ℕ → ℝ := fun j => match j with
    | 0 => A ^ 2 / D2 z ^ 2 | 1 => 2 * A * z / D2 z ^ 2 | 2 => (z ^ 2 + 2 * A * B) / D2 z ^ 2
    | 3 => 2 * z * B / D2 z ^ 2 | 4 => B ^ 2 / D2 z ^ 2 | _ => 0
  have ex : ∀ x : ℝ, ∑ j ∈ Finset.range 5, c j * x ^ j = ((A + z * x + B * x ^ 2) / D2 z) ^ 2 := by
    intro x; simp only [Finset.sum_range_succ, Finset.sum_range_zero, c]; field_simp; ring
  have hB : 0 ≤ B := by simp only [B]; nlinarith
  have := dual_bound hP c z (fun x => by rw [ex]; positivity) (fun x hx => by
    rw [ex]
    have : 1 ≤ (A + z * x + B * x ^ 2) / D2 z := by
      rw [le_div_iff₀ hD]
      have e : D2 z = A + z * z + B * z ^ 2 := by simp only [A, B]; unfold D2 D1; ring
      have h1 : z * z ≤ z * x := by nlinarith
      have h2 : z ^ 2 ≤ x ^ 2 := by nlinarith
      rw [e]; nlinarith [mul_le_mul_of_nonneg_left h2 hB]
    nlinarith)
  refine this.trans (le_of_eq ?_)
  simp only [Finset.sum_range_succ, Finset.sum_range_zero, c, gmom]
  have e : A ^ 2 + (z ^ 2 + 2 * A * B) + 3 * B ^ 2 = D2 z := by
    simp only [A, B]; unfold D2 D1; ring
  field_simp; linear_combination (D2 z) * e

/-- **Seis momentos.** Válida si `z ≤ -√3`, la raíz menor de `He₃`. -/
theorem hidden_failure_six {P : Measure ℝ} (hP : MomentMatch 6 P) {z : ℝ} (hz : z ≤ 0)
    (hz3 : 3 ≤ z ^ 2) : P.real (Iic z) ≤ 1 / D3 z := by
  have hD : 0 < D3 z := by unfold D3 D2 D1; positivity
  -- K(x) = A + E x + B x² + C x³
  let B : ℝ := (z ^ 2 - 1) / 2
  let C : ℝ := (z ^ 3 - 3 * z) / 6
  let A : ℝ := 1 - B
  let E : ℝ := z - 3 * C
  let c : ℕ → ℝ := fun j => match j with
    | 0 => A ^ 2 / D3 z ^ 2 | 1 => 2 * A * E / D3 z ^ 2 | 2 => (E ^ 2 + 2 * A * B) / D3 z ^ 2
    | 3 => (2 * A * C + 2 * E * B) / D3 z ^ 2 | 4 => (B ^ 2 + 2 * E * C) / D3 z ^ 2
    | 5 => 2 * B * C / D3 z ^ 2 | 6 => C ^ 2 / D3 z ^ 2 | _ => 0
  have ex : ∀ x : ℝ, ∑ j ∈ Finset.range 7, c j * x ^ j =
      ((A + E * x + B * x ^ 2 + C * x ^ 3) / D3 z) ^ 2 := by
    intro x; simp only [Finset.sum_range_succ, Finset.sum_range_zero, c]; field_simp; ring
  have hB : 0 ≤ B := by simp only [B]; linarith
  have hC : C ≤ 0 := by simp only [C]; nlinarith [mul_nonneg_of_nonpos_of_nonpos hz hz]
  have := dual_bound hP c z (fun x => by rw [ex]; positivity) (fun x hx => by
    rw [ex]
    have : 1 ≤ (A + E * x + B * x ^ 2 + C * x ^ 3) / D3 z := by
      rw [le_div_iff₀ hD]
      have e : D3 z = 1 + z * z + B * (z ^ 2 - 1) + C * (z ^ 3 - 3 * z) := by
        simp only [B, C]; unfold D3 D2 D1; ring
      have e' : A + E * x + B * x ^ 2 + C * x ^ 3 =
          1 + z * x + B * (x ^ 2 - 1) + C * (x ^ 3 - 3 * x) := by simp only [A, E]; ring
      have h1 : z * z ≤ z * x := by nlinarith
      have h2 : z ^ 2 ≤ x ^ 2 := by nlinarith
      have h3 : x ^ 3 - 3 * x ≤ z ^ 3 - 3 * z := by
        have : 0 ≤ (z - x) * (x ^ 2 + x * z + z ^ 2 - 3) := by
          refine mul_nonneg (by linarith) ?_
          nlinarith [mul_nonneg_of_nonpos_of_nonpos (hx.trans hz) hz]
        nlinarith
      rw [e, e']
      nlinarith [mul_le_mul_of_nonneg_left h2 hB, mul_le_mul_of_nonpos_left h3 hC]
    nlinarith)
  refine this.trans (le_of_eq ?_)
  simp only [Finset.sum_range_succ, Finset.sum_range_zero, c, gmom]
  have e : A ^ 2 + (E ^ 2 + 2 * A * B) + 3 * (B ^ 2 + 2 * E * C) + 15 * C ^ 2 = D3 z := by
    simp only [A, B, C, E]; unfold D3 D2 D1; ring
  field_simp; linear_combination (D3 z) * e

/-! ## Testigos exactos -/

/-- Átomo real con peso real. -/
noncomputable def at' (w x : ℝ) : Measure ℝ := ENNReal.ofReal w • Measure.dirac x

lemma at'_moment (w x : ℝ) (hw : 0 ≤ w) (f : ℝ → ℝ) :
    Integrable f (at' w x) ∧ ∫ y, f y ∂(at' w x) = w * f x := by
  constructor
  · exact (integrable_dirac (by simp [enorm_eq_nnnorm])).smul_measure ENNReal.ofReal_ne_top
  · unfold at'; rw [integral_smul_measure, integral_dirac, ENNReal.toReal_ofReal hw]; rfl

/-- Testigo de dos átomos: `z` con peso `1/(1+z²)` y `-1/z` con el resto. -/
noncomputable def wit2 (z : ℝ) : Measure ℝ := at' (1 / D1 z) z + at' (z ^ 2 / D1 z) (-1 / z)

theorem wit2_match {z : ℝ} (hz : z < 0) : MomentMatch 2 (wit2 z) := by
  have hD : 0 < D1 z := by unfold D1; positivity
  have a := at'_moment (1 / D1 z) z (by positivity)
  have b := at'_moment (z ^ 2 / D1 z) (-1 / z) (by positivity)
  have hz' : z ≠ 0 := hz.ne
  have e : 1 / D1 z + z ^ 2 / D1 z = 1 := by unfold D1 at *; field_simp
  refine ⟨⟨?_⟩, fun j _ => (a _).1.add_measure (b _).1, fun j hj => ?_⟩
  · simp only [wit2, at', Measure.coe_add, Measure.coe_smul, Pi.add_apply, Pi.smul_apply,
      measure_univ, smul_eq_mul, mul_one]
    rw [← ENNReal.ofReal_add (by positivity) (by positivity), e, ENNReal.ofReal_one]
  · unfold wit2
    rw [integral_add_measure (a _).1 (b _).1, (a _).2, (b _).2]
    unfold D1 at *
    interval_cases j <;> simp [gmom] <;> field_simp <;> ring

/-- **La cota de Cantelli se alcanza**: dos momentos no permiten certificar nada mejor. -/
theorem wit2_attains {z : ℝ} (hz : z < 0) : (wit2 z).real (Iic z) = 1 / D1 z := by
  have hD : 0 < D1 z := by unfold D1; positivity
  refine le_antisymm (hidden_failure_two (wit2_match hz) hz.le) ?_
  haveI := (wit2_match hz).prob
  have h : ENNReal.ofReal (1 / D1 z) ≤ wit2 z (Iic z) := by
    simp [wit2, at', Measure.coe_add]
  calc 1 / D1 z = (ENNReal.ofReal (1 / D1 z)).toReal := (ENNReal.toReal_ofReal (by positivity)).symm
    _ ≤ _ := ENNReal.toReal_mono (measure_ne_top _ _) h

/-- **Ceguera de seguridad, caso explícito.** Con media 0 y varianza 1, el fallo a dos desviaciones
puede valer `1/5`, mientras que el modelo gaussiano declara a lo sumo `6/61 < 1/10`. -/
theorem safety_blind : (wit2 (-2)).real (Iic (-2)) = 1 / 5 ∧
    (gaussianReal 0 1).real (Iic (-2)) ≤ 6 / 61 := by
  refine ⟨?_, ?_⟩
  · rw [wit2_attains (by norm_num)]; norm_num [D1]
  · refine (hidden_failure_six (gaussian_match 6) (by norm_num) (by norm_num)).trans (le_of_eq ?_)
    norm_num [D3, D2, D1]

end AntiPinsker
