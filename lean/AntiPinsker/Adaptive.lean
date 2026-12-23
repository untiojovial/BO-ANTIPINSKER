import Mathlib

/-!
# Motor de cotas inferiores para políticas adaptativas

Lema 1.2 de `docs/THEORY.md`, sin discretizar y para cualquier número de rondas.

La historia tras `n` lecturas vive en `Hist S n`, con `S` el espacio de la semilla propia de la
política. En la ronda `k` el diseño elige un punto con la historia `h`; de él solo importan
`w k h` (parte común) y `e k h` (sensibilidad al parámetro, `|e| ≤ 1`). La lectura es
`w k h + z * e k h + N(0,v)`.
-/

open MeasureTheory ProbabilityTheory Set
open scoped ENNReal NNReal

namespace AntiPinsker

/-! ## Rotación de dos normales independientes -/

theorem gaussian_rotation (c s : ℝ) (h : c ^ 2 + s ^ 2 = 1) (a b : ℝ) (v : ℝ≥0) :
    ((gaussianReal a v).prod (gaussianReal b v)).map
      (fun p : ℝ × ℝ => (c * p.1 + s * p.2, s * p.1 - c * p.2)) =
    (gaussianReal (c * a + s * b) v).prod (gaussianReal (s * a - c * b) v) := by
  let R : ℝ × ℝ →L[ℝ] ℝ × ℝ :=
    (c • ContinuousLinearMap.fst ℝ ℝ ℝ + s • ContinuousLinearMap.snd ℝ ℝ ℝ).prod
      (s • ContinuousLinearMap.fst ℝ ℝ ℝ - c • ContinuousLinearMap.snd ℝ ℝ ℝ)
  have hR : (fun p : ℝ × ℝ => (c * p.1 + s * p.2, s * p.1 - c * p.2)) = R := by
    ext p <;> simp [R]
  have key : ∀ (m : ℝ) (L : NormedSpace.Dual ℝ ℝ), charFunDual (gaussianReal m v) L =
      Complex.exp ((L 1 : ℂ) * m * Complex.I - v * (L 1 : ℂ) ^ 2 / 2) := by
    intro m L
    have : charFunDual (gaussianReal m v) L = charFun (gaussianReal m v) (L 1) := by
      rw [charFunDual_apply, charFun_apply_real]
      congr 1; ext x
      have : L x = x * L 1 := by
        have := L.map_smul x 1
        simpa using this
      rw [this]; push_cast; ring_nf
    rw [this, charFun_gaussianReal]
  rw [hR]
  haveI : IsFiniteMeasure (((gaussianReal a v).prod (gaussianReal b v)).map R) :=
    Measure.isFiniteMeasure_map _ _
  refine Measure.ext_of_charFunDual ?_
  ext L
  rw [charFunDual_map, charFunDual_prod, charFunDual_prod, key, key, key, key,
    ← Complex.exp_add, ← Complex.exp_add]
  have hL : ∀ x y : ℝ, L (x, y) = x * L (1, 0) + y * L (0, 1) := by
    intro x y
    have e : ((x, y) : ℝ × ℝ) = x • (1, 0) + y • (0, 1) := by ext <;> simp
    rw [e, map_add, map_smul, map_smul]; rfl
  have h1 : (L.comp R).comp (ContinuousLinearMap.inl ℝ ℝ ℝ) 1 = c * L (1, 0) + s * L (0, 1) := by
    have : R (1, 0) = (c, s) := by ext <;> simp [R]
    simp only [ContinuousLinearMap.comp_apply, ContinuousLinearMap.inl_apply]
    rw [this, hL]
  have h2 : (L.comp R).comp (ContinuousLinearMap.inr ℝ ℝ ℝ) 1 = s * L (1, 0) - c * L (0, 1) := by
    have : R (0, 1) = (s, -c) := by ext <;> simp [R]
    simp only [ContinuousLinearMap.comp_apply, ContinuousLinearMap.inr_apply]
    rw [this, hL]; ring
  rw [h1, h2]
  simp only [ContinuousLinearMap.comp_apply, ContinuousLinearMap.inl_apply,
    ContinuousLinearMap.inr_apply]
  have hc : (c : ℂ) ^ 2 = 1 - (s : ℂ) ^ 2 := by
    have : c ^ 2 = 1 - s ^ 2 := by linarith
    exact_mod_cast this
  congr 1
  push_cast
  linear_combination (-(v : ℂ) / 2 * ((L (1, 0) : ℂ) ^ 2 + (L (0, 1) : ℂ) ^ 2)) * hc

/-! ## Kernels de ruido -/

/-- Kernel `a ↦ ley de f(a, ε)` con `ε ~ γ`. -/
noncomputable def noiseK {α β : Type*} [MeasurableSpace α] [MeasurableSpace β] (γ : Measure ℝ)
    [SFinite γ] (f : α × ℝ → β) (hf : Measurable f) : Kernel α β where
  toFun a := γ.map fun ε => f (a, ε)
  measurable' := by
    refine Measure.measurable_of_measurable_coe _ fun s hs => ?_
    have : (fun a => (γ.map fun ε => f (a, ε)) s) = fun a => γ (Prod.mk a ⁻¹' (f ⁻¹' s)) := by
      ext a; rw [Measure.map_apply (by fun_prop) hs]; rfl
    rw [this]
    exact measurable_measure_prodMk_left (hf hs)

lemma noiseK_apply {α β : Type*} [MeasurableSpace α] [MeasurableSpace β] (γ : Measure ℝ)
    [SFinite γ] (f : α × ℝ → β) (hf : Measurable f) (a : α) :
    noiseK γ f hf a = γ.map fun ε => f (a, ε) := rfl

instance {α β : Type*} [MeasurableSpace α] [MeasurableSpace β] (γ : Measure ℝ)
    [IsProbabilityMeasure γ] (f : α × ℝ → β) (hf : Measurable f) : IsMarkovKernel (noiseK γ f hf) :=
  ⟨fun a => by rw [noiseK_apply]; exact isProbabilityMeasure_map (by fun_prop)⟩

/-- Composición con una normal: `∫ γ.map f(a,·) dμ(a) = (μ × γ).map f`. -/
lemma noiseK_comp {α β : Type*} [MeasurableSpace α] [MeasurableSpace β] (μ : Measure α) [SFinite μ]
    (γ : Measure ℝ) [SFinite γ] (f : α × ℝ → β) (hf : Measurable f) :
    (noiseK γ f hf) ∘ₘ μ = (μ.prod γ).map f := by
  ext s hs
  rw [Measure.bind_apply hs (Kernel.aemeasurable _), Measure.map_apply hf hs,
    Measure.prod_apply (hf hs)]
  refine lintegral_congr fun a => ?_
  rw [noiseK_apply, Measure.map_apply (by fun_prop) hs]; rfl

/-! ## Historias y diseño adaptativo -/

/-- Historia: semilla seguida de `n` lecturas. -/
def Hist (S : Type) : ℕ → Type
  | 0 => S
  | n + 1 => Hist S n × ℝ

instance instHist (S : Type) [MeasurableSpace S] : ∀ n, MeasurableSpace (Hist S n)
  | 0 => (inferInstance : MeasurableSpace S)
  | n + 1 => @Prod.instMeasurableSpace _ _ (instHist S n) _

/-- Diseño adaptativo visto en una fibra: en cada ronda, parte común y sensibilidad del punto elegido. -/
structure Design (S : Type) [MeasurableSpace S] where
  w : ∀ n, Hist S n → ℝ
  e : ∀ n, Hist S n → ℝ
  hw : ∀ n, Measurable (w n)
  he : ∀ n, Measurable (e n)
  le_one : ∀ n h, (e n h) ^ 2 ≤ 1

variable {S : Type} [MeasurableSpace S]

/-- Lectura en la ronda `n` si el parámetro vale `z`. -/
noncomputable def Design.obs (D : Design S) (v : ℝ≥0) (z : ℝ) (n : ℕ) : Kernel (Hist S n) ℝ :=
  noiseK (gaussianReal 0 v) (fun p => D.w n p.1 + z * D.e n p.1 + p.2)
    (by have := D.hw n; have := D.he n; fun_prop)

instance (D : Design S) (v : ℝ≥0) (z : ℝ) (n : ℕ) : IsMarkovKernel (D.obs v z n) := by
  unfold Design.obs; infer_instance

/-- La lectura es normal con la media y la varianza que tocan. -/
theorem Design.obs_eq (D : Design S) (v : ℝ≥0) (z : ℝ) (n : ℕ) (h : Hist S n) :
    D.obs v z n h = gaussianReal (D.w n h + z * D.e n h) v := by
  rw [Design.obs, noiseK_apply]
  exact (gaussianReal_map_const_add (D.w n h + z * D.e n h)).trans (by rw [zero_add])

/-- Ley de la historia tras `n` rondas. -/
noncomputable def Design.law (D : Design S) (ν : Measure S) (v : ℝ≥0) (z : ℝ) :
    ∀ n, Measure (Hist S n)
  | 0 => ν
  | n + 1 => (D.law ν v z n) ⊗ₘ (D.obs v z n)

/-! ## Reducción de Blackwell -/

lemma obs_mix (D : Design S) (v : ℝ≥0) (z : ℝ) (n : ℕ) (h : Hist S n) :
    ((gaussianReal z v).prod (gaussianReal 0 v)).map
      (fun p : ℝ × ℝ => D.w n h + (D.e n h * p.1 + √(1 - (D.e n h) ^ 2) * p.2)) =
      D.obs v z n h := by
  have hs : (D.e n h) ^ 2 + (√(1 - (D.e n h) ^ 2)) ^ 2 = 1 := by
    rw [Real.sq_sqrt (by linarith [D.le_one n h])]; ring
  have hr := gaussian_rotation _ _ hs z 0 v
  have hf := congrArg (fun μ : Measure (ℝ × ℝ) => (μ.map Prod.fst).map (fun y => D.w n h + y)) hr
  simp only at hf
  rw [Measure.map_map (by fun_prop) (by fun_prop), Measure.map_map (by fun_prop) (by fun_prop),
    Measure.map_fst_prod, measure_univ, one_smul, gaussianReal_map_const_add] at hf
  rw [D.obs_eq]
  convert hf using 2
  ring

/-- **Lema 1.2 (Blackwell).** Toda la historia de una política adaptativa es la salida de un
mecanismo aleatorio `M`, que no depende de `z`, aplicado a **una** normal `N(√n z, v)`. -/
theorem blackwell (D : Design S) (ν : Measure S) [IsProbabilityMeasure ν] (v : ℝ≥0) (n : ℕ) :
    ∃ M : Kernel ℝ (Hist S n), IsMarkovKernel M ∧
      ∀ z : ℝ, D.law ν v z n = M ∘ₘ (gaussianReal (√n * z) v) := by
  induction n with
  | zero =>
    refine ⟨Kernel.const ℝ ν, inferInstance, fun z => ?_⟩
    rw [Measure.const_comp, measure_univ, one_smul]; rfl
  | succ n ih =>
    obtain ⟨M, hM, hL⟩ := ih
    -- reparte una normal en dos
    let α : ℝ := √(n / (n + 1)); let β : ℝ := √(1 / (n + 1))
    have hn : (0 : ℝ) < n + 1 := by positivity
    have hαβ : α ^ 2 + β ^ 2 = 1 := by
      simp only [α, β]
      rw [Real.sq_sqrt (by positivity), Real.sq_sqrt (by positivity)]; field_simp
    have hα : α * √(n + 1) = √n := by
      simp only [α]
      rw [← Real.sqrt_mul (by positivity)]; congr 1; field_simp
    have hβ : β * √(n + 1) = 1 := by
      simp only [β]
      rw [← Real.sqrt_mul (by positivity)]
      rw [show (1 : ℝ) / (n + 1) * (n + 1) = 1 by field_simp, Real.sqrt_one]
    let R : Kernel ℝ (ℝ × ℝ) := noiseK (gaussianReal 0 v)
      (fun p : ℝ × ℝ => (α * p.1 + β * p.2, β * p.1 - α * p.2)) (by fun_prop)
    have hR : ∀ z : ℝ, R ∘ₘ gaussianReal (√(n + 1) * z) v =
        (gaussianReal (√n * z) v).prod (gaussianReal z v) := by
      intro z
      rw [noiseK_comp, gaussian_rotation α β hαβ]
      congr 2
      · rw [mul_zero, add_zero, ← mul_assoc, hα]
      · rw [mul_zero, sub_zero, ← mul_assoc, hβ, one_mul]
    -- lectura a partir de la segunda normal
    let G : Kernel ((ℝ × ℝ) × Hist S n) ℝ := noiseK (gaussianReal 0 v)
      (fun p => D.w n p.1.2 + (D.e n p.1.2 * p.1.1.2 + √(1 - (D.e n p.1.2) ^ 2) * p.2))
      (by have := D.hw n; have := D.he n; fun_prop)
    let M' : Kernel (ℝ × ℝ) (Hist S n) := M.comap Prod.fst measurable_fst
    let P : Kernel (ℝ × ℝ) (Hist S n × ℝ) := M' ⊗ₖ G
    refine ⟨P ∘ₖ R, inferInstance, fun z => ?_⟩
    rw [← Measure.comp_assoc]
    push_cast
    rw [hR z]
    change (D.law ν v z n) ⊗ₘ (D.obs v z n) = _
    rw [hL z]
    ext s hs
    have m1 : Measurable fun q : (ℝ × ℝ) × Hist S n => G q (Prod.mk q.2 ⁻¹' s) := by
      have : (fun q : (ℝ × ℝ) × Hist S n => G q (Prod.mk q.2 ⁻¹' s)) =
          fun q => G q (Prod.mk q ⁻¹' {r : ((ℝ × ℝ) × Hist S n) × ℝ | (r.1.2, r.2) ∈ s}) := rfl
      rw [this]
      exact Kernel.measurable_kernel_prodMk_left
        ((by fun_prop : Measurable fun r : ((ℝ × ℝ) × Hist S n) × ℝ => (r.1.2, r.2)) hs)
    have m2 : Measurable fun h : Hist S n => D.obs v z n h (Prod.mk h ⁻¹' s) :=
      Kernel.measurable_kernel_prodMk_left hs
    have hG : ∀ (a : ℝ) (h : Hist S n), ∫⁻ y, G ((a, y), h) (Prod.mk h ⁻¹' s) ∂(gaussianReal z v) =
        D.obs v z n h (Prod.mk h ⁻¹' s) := by
      intro a h
      have hs' : MeasurableSet (Prod.mk h ⁻¹' s) := measurable_prodMk_left hs
      rw [← obs_mix, Measure.map_apply (by fun_prop) hs', Measure.prod_apply
        ((by fun_prop : Measurable fun p : ℝ × ℝ =>
          D.w n h + (D.e n h * p.1 + √(1 - (D.e n h) ^ 2) * p.2)) hs')]
      refine lintegral_congr fun y => ?_
      simp only [G]
      rw [noiseK_apply, Measure.map_apply (by have := D.hw n; have := D.he n; fun_prop) hs']; rfl
    refine Eq.trans ?_ (Measure.bind_apply (f := P) hs P.aemeasurable).symm
    rw [Measure.compProd_apply hs, Measure.lintegral_bind M.aemeasurable m2.aemeasurable]
    have hP : ∀ q : ℝ × ℝ, P q s = ∫⁻ h, G (q, h) (Prod.mk h ⁻¹' s) ∂(M q.1) := by
      intro q
      simp only [P]
      rw [Kernel.compProd_apply hs]; rfl
    simp only [hP]
    rw [lintegral_prod _ (by
      have : Measurable fun q : ℝ × ℝ => ∫⁻ h, G (q, h) (Prod.mk h ⁻¹' s) ∂(M' q) :=
        Measurable.lintegral_kernel_prod_right' m1
      exact this.aemeasurable)]
    refine lintegral_congr fun a => ?_
    simp only
    rw [lintegral_lintegral_swap (by
      exact (m1.comp (by fun_prop : Measurable fun q : ℝ × Hist S n => ((a, q.1), q.2))).aemeasurable)]
    exact lintegral_congr fun h => (hG a h).symm

instance Design.law_prob (D : Design S) (ν : Measure S) [IsProbabilityMeasure ν] (v : ℝ≥0) (z : ℝ)
    (n : ℕ) : IsProbabilityMeasure (D.law ν v z n) := by
  obtain ⟨M, hM, h⟩ := blackwell D ν v n
  rw [h z]; infer_instance

end AntiPinsker
