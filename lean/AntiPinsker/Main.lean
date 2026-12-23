import AntiPinsker.Moments
import AntiPinsker.Safety
import AntiPinsker.Fibre
import AntiPinsker.Adaptive

/-!
# Teorema Anti-Pinsker, formalizado de extremo a extremo con seis momentos

Para cada `h ∈ (0, 1/2]` hay una ley explícita con los momentos `0..6` de `N(0,1)` tal que
**toda** política adaptativa y aleatorizada con `n` lecturas tiene riesgo de Bayes al menos
`(7/36)·h·J·2·N(0,v)(-∞,-√n h]`, con `J` el salto de pendiente del óptimo en `z = 0`.
Con `h = t√v/√n` la cota es `const · J · √v / √n`.
-/

open MeasureTheory ProbabilityTheory Set
open scoped ENNReal NNReal

namespace AntiPinsker

/-! ## Dos puntos -/

lemma gaussian_restrict_le {a b m : ℝ} (hab : b ≤ a) (hm : m = (a + b) / 2) (v : ℝ≥0) (hv : v ≠ 0) :
    (gaussianReal a v).restrict (Iic m) ≤ (gaussianReal b v).restrict (Iic m) ∧
      (gaussianReal b v).restrict (Ioi m) ≤ (gaussianReal a v).restrict (Ioi m) := by
  have hv' : (0 : ℝ) < v := by exact_mod_cast pos_iff_ne_zero.2 hv
  have pdf : ∀ {c d x : ℝ}, (x - d) ^ 2 ≤ (x - c) ^ 2 → gaussianPDF c v x ≤ gaussianPDF d v x := by
    intro c d x h
    unfold gaussianPDF gaussianPDFReal
    refine ENNReal.ofReal_le_ofReal (mul_le_mul_of_nonneg_left ?_ (by positivity))
    refine Real.exp_le_exp.2 ?_
    rw [div_le_div_iff_of_pos_right (by positivity)]; linarith
  constructor
  · refine Measure.le_iff.2 fun s hs => ?_
    rw [Measure.restrict_apply hs, Measure.restrict_apply hs, gaussianReal_apply _ hv,
      gaussianReal_apply _ hv]
    refine setLIntegral_mono (measurable_gaussianPDF _ _) fun x hx => pdf ?_
    have : x ≤ m := hx.2
    nlinarith
  · refine Measure.le_iff.2 fun s hs => ?_
    rw [Measure.restrict_apply hs, Measure.restrict_apply hs, gaussianReal_apply _ hv,
      gaussianReal_apply _ hv]
    refine setLIntegral_mono (measurable_gaussianPDF _ _) fun x hx => pdf ?_
    have : m < x := hx.2
    nlinarith

/-- Neyman–Pearson para dos normales, en forma de pérdidas. -/
theorem two_point {a b : ℝ} (hab : b ≤ a) (v : ℝ≥0) (hv : v ≠ 0) (rp rm : ℝ → ℝ≥0∞)
    (hp : Measurable rp) (c : ℝ≥0∞) (h : ∀ g, c ≤ rp g + rm g) :
    c * (2 * gaussianReal 0 v (Iic (-((a - b) / 2)))) ≤
      ∫⁻ g, rp g ∂(gaussianReal a v) + ∫⁻ g, rm g ∂(gaussianReal b v) := by
  obtain ⟨h1, h2⟩ := gaussian_restrict_le hab rfl v hv
  set m := (a + b) / 2
  have ea : gaussianReal a v (Iic m) = gaussianReal 0 v (Iic (-((a - b) / 2))) := by
    have : gaussianReal a v = (gaussianReal 0 v).map (a + ·) := by
      rw [gaussianReal_map_const_add, zero_add]
    rw [this, Measure.map_apply (by fun_prop) measurableSet_Iic]
    congr 1; ext x; simp only [mem_preimage, mem_Iic, m]; constructor <;> intro h <;> linarith
  have eb : gaussianReal b v (Ioi m) = gaussianReal 0 v (Iic (-((a - b) / 2))) := by
    have : gaussianReal b v = (gaussianReal 0 v).map (b - ·) := by
      rw [gaussianReal_map_const_sub, sub_zero]
    rw [this, Measure.map_apply (by fun_prop) measurableSet_Ioi]
    haveI := noAtoms_gaussianReal (μ := 0) hv
    rw [measure_congr (Iio_ae_eq_Iic (a := -((a - b) / 2))).symm]
    congr 1; ext x; simp only [mem_preimage, mem_Ioi, mem_Iio, m]
    constructor <;> intro h <;> linarith
  have split : ∀ (μ : Measure ℝ) (f : ℝ → ℝ≥0∞),
      ∫⁻ g, f g ∂μ = ∫⁻ g in Iic m, f g ∂μ + ∫⁻ g in Ioi m, f g ∂μ := by
    intro μ f
    rw [← lintegral_add_compl f measurableSet_Iic, compl_Iic]
  calc c * (2 * gaussianReal 0 v (Iic (-((a - b) / 2))))
      = ∫⁻ _ in Iic m, c ∂(gaussianReal a v) + ∫⁻ _ in Ioi m, c ∂(gaussianReal b v) := by
        rw [setLIntegral_const, setLIntegral_const, ea, eb]; ring
    _ ≤ ∫⁻ g in Iic m, (rp g + rm g) ∂(gaussianReal a v) +
          ∫⁻ g in Ioi m, (rp g + rm g) ∂(gaussianReal b v) :=
        add_le_add (lintegral_mono fun g => h g) (lintegral_mono fun g => h g)
    _ = (∫⁻ g in Iic m, rp g ∂(gaussianReal a v) + ∫⁻ g in Iic m, rm g ∂(gaussianReal a v)) +
          (∫⁻ g in Ioi m, rp g ∂(gaussianReal b v) + ∫⁻ g in Ioi m, rm g ∂(gaussianReal b v)) := by
        rw [lintegral_add_left hp, lintegral_add_left hp]
    _ ≤ (∫⁻ g in Iic m, rp g ∂(gaussianReal a v) + ∫⁻ g in Iic m, rm g ∂(gaussianReal b v)) +
          (∫⁻ g in Ioi m, rp g ∂(gaussianReal a v) + ∫⁻ g in Ioi m, rm g ∂(gaussianReal b v)) := by
        exact add_le_add (add_le_add le_rfl (lintegral_mono' h1 le_rfl))
          (add_le_add (lintegral_mono' h2 le_rfl) le_rfl)
    _ = _ := by rw [split (gaussianReal a v), split (gaussianReal b v)]; ring

variable {S : Type} [MeasurableSpace S]

/-- **Cota de dos puntos para políticas adaptativas** (Teorema F generalizado). -/
theorem adaptive_two_point (D : Design S) (ν : Measure S) [IsProbabilityMeasure ν] (v : ℝ≥0)
    (hv : v ≠ 0) (n : ℕ) {zp zm : ℝ} (hz : zm ≤ zp) (rp rm : Hist S n → ℝ≥0∞)
    (hp : Measurable rp) (hm : Measurable rm) (c : ℝ≥0∞) (h : ∀ η, c ≤ rp η + rm η) :
    c * (2 * gaussianReal 0 v (Iic (-(√n * (zp - zm) / 2)))) ≤
      ∫⁻ η, rp η ∂(D.law ν v zp n) + ∫⁻ η, rm η ∂(D.law ν v zm n) := by
  obtain ⟨M, hM, hL⟩ := blackwell D ν v n
  rw [hL, hL, Measure.lintegral_bind M.aemeasurable hp.aemeasurable,
    Measure.lintegral_bind M.aemeasurable hm.aemeasurable]
  have := two_point (mul_le_mul_of_nonneg_left hz (Real.sqrt_nonneg n)) v hv
    (fun g => ∫⁻ η, rp η ∂(M g)) (fun g => ∫⁻ η, rm η ∂(M g)) hp.lintegral_kernel c (fun g => by
      rw [← lintegral_add_left hp]
      calc c = ∫⁻ _, c ∂(M g) := by simp
        _ ≤ _ := lintegral_mono h)
  rwa [← mul_sub] at this

/-- **La clase es convexa**: diluir con otra ley de la clase no cambia los momentos `0..N`. -/
theorem mix_match {N : ℕ} {η : ℝ} (h0 : 0 ≤ η) (h1 : η ≤ 1) {P C : Measure ℝ}
    (hP : MomentMatch N P) (hC : MomentMatch N C) : MomentMatch N (mix η P C) := by
  haveI := hP.prob; haveI := hC.prob
  refine ⟨⟨?_⟩, fun j hj => ?_, fun j hj => ?_⟩
  · simp only [mix, Measure.coe_add, Measure.coe_smul, Pi.add_apply, Pi.smul_apply, measure_univ,
      smul_eq_mul, mul_one]
    rw [← ENNReal.ofReal_add h0 (by linarith)]; simp
  · exact ((hP.integrable j hj).smul_measure ENNReal.ofReal_ne_top).add_measure
      ((hC.integrable j hj).smul_measure ENNReal.ofReal_ne_top)
  · rw [integral_mix h0 h1 _ _ _ (hP.integrable j hj) (hC.integrable j hj), hP.moment j hj,
      hC.moment j hj]; ring

/-! ## Ley explícita con seis momentos y átomos en `±h` -/

noncomputable def p6 (u : ℝ) : ℝ := 14 / ((1 - u) * (4 - u) * (9 - u))
noncomputable def q6 (u : ℝ) : ℝ := (12 - 26 * u) / (24 * (1 - u))
noncomputable def r6 (u : ℝ) : ℝ := (6 + 2 * u) / (15 * (4 - u))
noncomputable def s6 (u : ℝ) : ℝ := (4 - 2 * u) / (40 * (9 - u))

/-- Átomos simétricos en `±h, ±1, ±2, ±3`. -/
noncomputable def law6 (h : ℝ) : Measure ℝ :=
  (at' (p6 (h ^ 2) / 2) h + at' (p6 (h ^ 2) / 2) (-h)) +
    ((at' (q6 (h ^ 2) / 2) 1 + at' (q6 (h ^ 2) / 2) (-1)) +
      ((at' (r6 (h ^ 2) / 2) 2 + at' (r6 (h ^ 2) / 2) (-2)) +
        (at' (s6 (h ^ 2) / 2) 3 + at' (s6 (h ^ 2) / 2) (-3))))

lemma weights6 {h : ℝ} (h0 : 0 < h) (h1 : h ≤ 1 / 2) :
    7 / 18 ≤ p6 (h ^ 2) ∧ 0 ≤ q6 (h ^ 2) ∧ 0 ≤ r6 (h ^ 2) ∧ 0 ≤ s6 (h ^ 2) := by
  have u0 : 0 ≤ h ^ 2 := sq_nonneg h
  have u1 : h ^ 2 ≤ 1 / 4 := by nlinarith
  generalize h ^ 2 = u at *
  have a1 : 0 < 1 - u := by linarith
  have a4 : 0 < 4 - u := by linarith
  have a9 : 0 < 9 - u := by linarith
  refine ⟨?_, ?_, ?_, ?_⟩
  · unfold p6
    rw [le_div_iff₀ (by positivity)]
    have : (1 - u) * (4 - u) ≤ 4 := by nlinarith
    nlinarith [mul_le_mul_of_nonneg_right this a9.le]
  · unfold q6; exact div_nonneg (by linarith) (by positivity)
  · unfold r6; exact div_nonneg (by linarith) (by positivity)
  · unfold s6; exact div_nonneg (by linarith) (by positivity)

theorem law6_match {h : ℝ} (h0 : 0 < h) (h1 : h ≤ 1 / 2) : MomentMatch 6 (law6 h) := by
  obtain ⟨hp, hq, hr, hs⟩ := weights6 h0 h1
  have hp' : 0 ≤ p6 (h ^ 2) := by linarith
  have P := fun x f => at'_moment (p6 (h ^ 2) / 2) x (by positivity) f
  have Q := fun x f => at'_moment (q6 (h ^ 2) / 2) x (by positivity) f
  have R := fun x f => at'_moment (r6 (h ^ 2) / 2) x (by positivity) f
  have T := fun x f => at'_moment (s6 (h ^ 2) / 2) x (by positivity) f
  have I : ∀ f : ℝ → ℝ, Integrable f (law6 h) ∧ ∫ x, f x ∂(law6 h) =
      p6 (h ^ 2) / 2 * (f h + f (-h)) + (q6 (h ^ 2) / 2 * (f 1 + f (-1)) +
        (r6 (h ^ 2) / 2 * (f 2 + f (-2)) + s6 (h ^ 2) / 2 * (f 3 + f (-3)))) := by
    intro f
    have i1 := (P h f).1.add_measure (P (-h) f).1
    have i2 := (Q 1 f).1.add_measure (Q (-1) f).1
    have i3 := (R 2 f).1.add_measure (R (-2) f).1
    have i4 := (T 3 f).1.add_measure (T (-3) f).1
    refine ⟨i1.add_measure (i2.add_measure (i3.add_measure i4)), ?_⟩
    unfold law6
    rw [integral_add_measure i1 (i2.add_measure (i3.add_measure i4)),
      integral_add_measure i2 (i3.add_measure i4), integral_add_measure i3 i4,
      integral_add_measure (P h f).1 (P (-h) f).1, integral_add_measure (Q 1 f).1 (Q (-1) f).1,
      integral_add_measure (R 2 f).1 (R (-2) f).1, integral_add_measure (T 3 f).1 (T (-3) f).1,
      (P h f).2, (P (-h) f).2, (Q 1 f).2, (Q (-1) f).2, (R 2 f).2, (R (-2) f).2, (T 3 f).2,
      (T (-3) f).2]
    ring
  have u1 : h ^ 2 ≤ 1 / 4 := by nlinarith
  have a1 : 1 - h ^ 2 ≠ 0 := by linarith
  have a4 : 4 - h ^ 2 ≠ 0 := by linarith
  have a9 : 9 - h ^ 2 ≠ 0 := by linarith
  have total : p6 (h ^ 2) + q6 (h ^ 2) + r6 (h ^ 2) + s6 (h ^ 2) = 1 := by
    unfold p6 q6 r6 s6; field_simp; ring
  refine ⟨⟨?_⟩, fun j _ => (I _).1, fun j hj => ?_⟩
  · simp only [law6, at', Measure.coe_add, Measure.coe_smul, Pi.add_apply, Pi.smul_apply,
      measure_univ, smul_eq_mul, mul_one]
    rw [← ENNReal.ofReal_add, ← ENNReal.ofReal_add, ← ENNReal.ofReal_add, ← ENNReal.ofReal_add,
      ← ENNReal.ofReal_add, ← ENNReal.ofReal_add, ← ENNReal.ofReal_add, ← ENNReal.ofReal_one]
    · congr 1; linarith
    all_goals positivity
  · rw [(I _).2]
    unfold p6 q6 r6 s6
    interval_cases j <;> norm_num [gmom] <;> first | exact Or.inr (by ring) | (field_simp; ring)

/-! ## Teorema principal -/

/-- **Teorema 1 (Anti-Pinsker), seis momentos.** Pagos `a d + z·b d` con dos decisiones empatadas en
`z = 0` y salto de pendiente `J = b d₁ - b d₂`. La ley `law6 h` tiene los momentos `0..6` de `N(0,1)`
y castiga a toda política: `δ` es cualquier regla de decisión sobre la historia, que incluye una
semilla propia, y el diseño es adaptativo. -/
theorem anti_pinsker {A : Type*} (a b : A → ℝ)
    (hb : ∀ z : ℝ, BddAbove (range fun d => a d + z * b d)) (d₁ d₂ : A)
    (t₁ : a d₁ = ⨆ d', a d') (t₂ : a d₂ = ⨆ d', a d') (v : ℝ≥0) (hv : v ≠ 0) {h : ℝ} (h0 : 0 < h)
    (h1 : h ≤ 1 / 2) (D : Design S) (ν : Measure S) [IsProbabilityMeasure ν] (n : ℕ)
    (δ : Hist S n → A) (ha : Measurable (a ∘ δ)) (hbm : Measurable (b ∘ δ)) :
    MomentMatch 6 (law6 h) ∧
    ENNReal.ofReal (7 / 36) * (ENNReal.ofReal (h * (b d₁ - b d₂)) *
        (2 * gaussianReal 0 v (Iic (-(√n * h))))) ≤
      ∫⁻ z, ∫⁻ η, ENNReal.ofReal ((⨆ d', a d' + z * b d') - (a (δ η) + z * b (δ η)))
        ∂(D.law ν v z n) ∂(law6 h) := by
  refine ⟨law6_match h0 h1, ?_⟩
  set F : ℝ → ℝ≥0∞ := fun z => ∫⁻ η, ENNReal.ofReal
    ((⨆ d', a d' + z * b d') - (a (δ η) + z * b (δ η))) ∂(D.law ν v z n) with hF
  have meas : ∀ z : ℝ, Measurable fun η => ENNReal.ofReal
      ((⨆ d', a d' + z * b d') - (a (δ η) + z * b (δ η))) := by
    intro z
    have h1 : Measurable fun η => a (δ η) := ha
    have h2 : Measurable fun η => b (δ η) := hbm
    exact (measurable_const.sub (h1.add (h2.const_mul z))).ennreal_ofReal
  have reg : ∀ (z : ℝ) (d : A), 0 ≤ (⨆ d', a d' + z * b d') - (a d + z * b d) := fun z d =>
    sub_nonneg.2 (le_ciSup (hb z) d)
  have two := adaptive_two_point D ν v hv n (zp := h) (zm := -h) (by linarith) _ _ (meas h)
    (meas (-h)) (ENNReal.ofReal (h * (b d₁ - b d₂))) (fun η => by
      rw [← ENNReal.ofReal_add (reg _ _) (reg _ _)]
      refine ENNReal.ofReal_le_ofReal ?_
      have k := kink a b hb 0 h d₁ d₂ (by simpa using t₁) (by simpa using t₂)
      have s := second_difference a b hb 0 h (δ η)
      simp only [zero_add, zero_sub] at k s
      linarith)
  have e : √(n : ℝ) * (h - -h) / 2 = √n * h := by ring
  rw [e] at two
  obtain ⟨hp, -⟩ := weights6 h0 h1
  have w : ENNReal.ofReal (7 / 36) ≤ ENNReal.ofReal (p6 (h ^ 2) / 2) :=
    ENNReal.ofReal_le_ofReal (by linarith)
  calc _ ≤ ENNReal.ofReal (7 / 36) * (F h + F (-h)) := by gcongr
    _ ≤ ENNReal.ofReal (p6 (h ^ 2) / 2) * F h + ENNReal.ofReal (p6 (h ^ 2) / 2) * F (-h) := by
        rw [mul_add]; gcongr
    _ = ∫⁻ z, F z ∂(at' (p6 (h ^ 2) / 2) h + at' (p6 (h ^ 2) / 2) (-h)) := by
        rw [lintegral_add_measure]; simp [at', lintegral_smul_measure, lintegral_dirac]
    _ ≤ ∫⁻ z, F z ∂(law6 h) := by
        refine lintegral_mono' ?_ le_rfl
        unfold law6; exact Measure.le_add_right le_rfl

/-- **Tasa `n^{-1/2}`.** Con `h = t√v/√n` la probabilidad de error no depende de `n`. -/
theorem anti_pinsker_rate {A : Type*} (a b : A → ℝ)
    (hb : ∀ z : ℝ, BddAbove (range fun d => a d + z * b d)) (d₁ d₂ : A)
    (t₁ : a d₁ = ⨆ d', a d') (t₂ : a d₂ = ⨆ d', a d') (v : ℝ≥0) (hv : v ≠ 0) {t : ℝ} (ht : 0 < t)
    (n : ℕ) (hn : 0 < n) (hs : t * √v / √n ≤ 1 / 2) :
    ∃ P : Measure ℝ, MomentMatch 6 P ∧ ∀ (S : Type) [MeasurableSpace S] (D : Design S)
      (ν : Measure S) [IsProbabilityMeasure ν] (δ : Hist S n → A),
      Measurable (a ∘ δ) → Measurable (b ∘ δ) →
      ENNReal.ofReal (7 / 36) * (ENNReal.ofReal (t * √v / √n * (b d₁ - b d₂)) *
          (2 * gaussianReal 0 v (Iic (-(t * √v))))) ≤
        ∫⁻ z, ∫⁻ η, ENNReal.ofReal ((⨆ d', a d' + z * b d') - (a (δ η) + z * b (δ η)))
          ∂(D.law ν v z n) ∂P := by
  have hn' : (0 : ℝ) < √n := Real.sqrt_pos.2 (by exact_mod_cast hn)
  have hv' : (0 : ℝ) < √v := Real.sqrt_pos.2 (by exact_mod_cast pos_iff_ne_zero.2 hv)
  have h0 : 0 < t * √v / √n := by positivity
  refine ⟨law6 (t * √v / √n), law6_match h0 hs, fun S _ D ν _ δ ha hbm => ?_⟩
  have := (anti_pinsker a b hb d₁ d₂ t₁ t₂ v hv h0 hs D ν n δ ha hbm).2
  rwa [mul_div_cancel₀ _ hn'.ne'] at this

end AntiPinsker
