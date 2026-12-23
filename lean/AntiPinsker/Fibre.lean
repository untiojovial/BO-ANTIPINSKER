import Mathlib

/-!
# Fibras, dilución, warping y arrepentimiento

Versiones finito-dimensionales de los Lemas 1.1 y 1.3 y del Teorema 3.1(c) de `docs/THEORY.md`.
-/

open MeasureTheory ProbabilityTheory Set Finset

namespace AntiPinsker

/-! ## Lema de fibras -/

/-- **Lema 1.1, en una fibra.** Si dos leyes del coeficiente `z` tienen los mismos momentos hasta el
número de puntos, el momento conjunto de `w + z e` en esos puntos es el mismo. -/
theorem fibre_moment {ι : Type*} [DecidableEq ι] (s : Finset ι) (w e : ι → ℝ) (P Q : Measure ℝ)
    (hP : ∀ k ≤ s.card, Integrable (fun z : ℝ => z ^ k) P)
    (hQ : ∀ k ≤ s.card, Integrable (fun z : ℝ => z ^ k) Q)
    (h : ∀ k ≤ s.card, ∫ z, z ^ k ∂P = ∫ z, z ^ k ∂Q) :
    ∫ z, ∏ i ∈ s, (w i + z * e i) ∂P = ∫ z, ∏ i ∈ s, (w i + z * e i) ∂Q := by
  have ex : ∀ z : ℝ, ∏ i ∈ s, (w i + z * e i) =
      ∑ t ∈ s.powerset, ((∏ i ∈ t, w i) * ∏ i ∈ s \ t, e i) * z ^ (s \ t).card := by
    intro z
    rw [Finset.prod_add]
    refine Finset.sum_congr rfl fun t _ => ?_
    rw [Finset.prod_mul_distrib, Finset.prod_const]; ring
  have hc : ∀ t ∈ s.powerset, (s \ t).card ≤ s.card := fun t _ => card_le_card sdiff_subset
  simp only [ex]
  rw [integral_finset_sum _ fun t ht => (hP _ (hc t ht)).const_mul _,
    integral_finset_sum _ fun t ht => (hQ _ (hc t ht)).const_mul _]
  refine Finset.sum_congr rfl fun t ht => ?_
  rw [integral_const_mul, integral_const_mul, h _ (hc t ht)]

/-- **Lema 1.1.** La ley de `z` puede depender de `w`: si en cada fibra se conservan los momentos,
se conserva el momento conjunto. Los puntos pueden repetirse (`x : ι → X`). -/
theorem joint_moment {Ω X ι : Type*} [MeasurableSpace Ω] [DecidableEq ι] (ρ : Measure Ω)
    (s : Finset ι) (x : ι → X) (w : Ω → X → ℝ) (e : X → ℝ) (κ : Ω → Measure ℝ) (Q : Measure ℝ)
    (hκ : ∀ ω, ∀ k ≤ s.card, Integrable (fun z : ℝ => z ^ k) (κ ω))
    (hQ : ∀ k ≤ s.card, Integrable (fun z : ℝ => z ^ k) Q)
    (h : ∀ ω, ∀ k ≤ s.card, ∫ z, z ^ k ∂(κ ω) = ∫ z, z ^ k ∂Q) :
    ∫ ω, ∫ z, ∏ i ∈ s, (w ω (x i) + z * e (x i)) ∂(κ ω) ∂ρ =
      ∫ ω, ∫ z, ∏ i ∈ s, (w ω (x i) + z * e (x i)) ∂Q ∂ρ :=
  integral_congr_ae (Filter.Eventually.of_forall fun ω =>
    fibre_moment s (fun i => w ω (x i)) (fun i => e (x i)) (κ ω) Q (hκ ω) hQ (h ω))

/-! ## Invariancia por deformación del espacio -/

/-- Kernel deformado `K_φ(x,x') = K₀(φ x, φ x')`. -/
def warp {X Y : Type*} (φ : X → Y) (K : Y → Y → ℝ) : X → X → ℝ := fun x x' => K (φ x) (φ x')

/-- La forma cuadrática del kernel deformado es la del original en los puntos imagen. -/
theorem warp_quadratic {X Y ι : Type*} [Fintype ι] (φ : X → Y) (K : Y → Y → ℝ) (x : ι → X)
    (c : ι → ℝ) : ∑ i, ∑ j, c i * c j * warp φ K (x i) (x j) =
      ∑ i, ∑ j, c i * c j * K ((φ ∘ x) i) ((φ ∘ x) j) := rfl

/-- `f` y `g` tienen los mismos momentos conjuntos hasta orden `N`. -/
def SameMoments {Ω Ω' X : Type*} [MeasurableSpace Ω] [MeasurableSpace Ω'] (N : ℕ)
    (P : Measure Ω) (f : Ω → X → ℝ) (Q : Measure Ω') (g : Ω' → X → ℝ) : Prop :=
  ∀ r ≤ N, ∀ x : Fin r → X, ∫ ω, ∏ i, f ω (x i) ∂P = ∫ ω, ∏ i, g ω (x i) ∂Q

/-- **Invariancia por warping**: componer con `φ` conserva la clase de momentos. -/
theorem SameMoments.warp {Ω Ω' X Y : Type*} [MeasurableSpace Ω] [MeasurableSpace Ω'] {N : ℕ}
    {P : Measure Ω} {f : Ω → Y → ℝ} {Q : Measure Ω'} {g : Ω' → Y → ℝ}
    (h : SameMoments N P f Q g) (φ : X → Y) :
    SameMoments N P (fun ω x => f ω (φ x)) Q (fun ω x => g ω (φ x)) :=
  fun r hr x => h r hr (φ ∘ x)

/-- Si `φ` es sobreyectiva, la equivalencia es completa. -/
theorem sameMoments_warp_iff {Ω Ω' X Y : Type*} [MeasurableSpace Ω] [MeasurableSpace Ω'] {N : ℕ}
    {P : Measure Ω} {f : Ω → Y → ℝ} {Q : Measure Ω'} {g : Ω' → Y → ℝ} {φ : X → Y}
    (hφ : Function.Surjective φ) :
    SameMoments N P (fun ω x => f ω (φ x)) Q (fun ω x => g ω (φ x)) ↔ SameMoments N P f Q g := by
  refine ⟨fun h r hr y => ?_, fun h => h.warp φ⟩
  obtain ⟨x, hx⟩ : ∃ x : Fin r → X, φ ∘ x = y := ⟨fun i => (hφ (y i)).choose,
    funext fun i => (hφ (y i)).choose_spec⟩
  simpa [← hx] using h r hr x

/-- El arrepentimiento simple y el óptimo se transportan sin cambios. -/
theorem warp_regret {X Y : Type*} (φ : X → Y) (hφ : Function.Surjective φ) (f : Y → ℝ) (x : X) :
    (⨆ x', f (φ x')) - f (φ x) = (⨆ y, f y) - f (φ x) := by
  rw [hφ.iSup_comp (g := f)]

/-! ## Segunda diferencia (Lema 1.3) -/

variable {D : Type*}

/-- **Lema 1.3.** Con pagos `a d + z b d` y `M z = sup_d`, el arrepentimiento en `z+h` más el
arrepentimiento en `z-h` de **cualquier** decisión es al menos la segunda diferencia de `M`. -/
theorem second_difference (a b : D → ℝ) (hb : ∀ z : ℝ, BddAbove (range fun d => a d + z * b d))
    (z h : ℝ) (d : D) :
    (⨆ d', a d' + (z + h) * b d') + (⨆ d', a d' + (z - h) * b d') - 2 * (⨆ d', a d' + z * b d') ≤
      ((⨆ d', a d' + (z + h) * b d') - (a d + (z + h) * b d)) +
        ((⨆ d', a d' + (z - h) * b d') - (a d + (z - h) * b d)) := by
  have := le_ciSup (hb z) d
  simp only at this
  linarith

/-- Si en `z` empatan dos decisiones óptimas con pendientes `b₁ ≥ b₂`, el óptimo salta y la segunda
diferencia es al menos `h (b₁ - b₂)`. -/
theorem kink (a b : D → ℝ) (hb : ∀ z : ℝ, BddAbove (range fun d => a d + z * b d))
    (z h : ℝ) (d₁ d₂ : D) (h₁ : a d₁ + z * b d₁ = ⨆ d', a d' + z * b d')
    (h₂ : a d₂ + z * b d₂ = ⨆ d', a d' + z * b d') :
    h * (b d₁ - b d₂) ≤
      (⨆ d', a d' + (z + h) * b d') + (⨆ d', a d' + (z - h) * b d') - 2 * ⨆ d', a d' + z * b d' := by
  have e₁ := le_ciSup (hb (z + h)) d₁
  have e₂ := le_ciSup (hb (z - h)) d₂
  simp only at e₁ e₂
  nlinarith

/-! ## Dilución convexa -/

/-- La mezcla `η P + (1-η) C`. -/
noncomputable def mix {Ω : Type*} [MeasurableSpace Ω] (η : ℝ) (P C : Measure Ω) : Measure Ω :=
  ENNReal.ofReal η • P + ENNReal.ofReal (1 - η) • C

theorem integral_mix {Ω : Type*} [MeasurableSpace Ω] {η : ℝ} (h0 : 0 ≤ η) (h1 : η ≤ 1)
    (P C : Measure Ω) (g : Ω → ℝ) (hP : Integrable g P) (hC : Integrable g C) :
    ∫ x, g x ∂(mix η P C) = η * ∫ x, g x ∂P + (1 - η) * ∫ x, g x ∂C := by
  unfold mix
  rw [integral_add_measure (hP.smul_measure ENNReal.ofReal_ne_top)
    (hC.smul_measure ENNReal.ofReal_ne_top), integral_smul_measure, integral_smul_measure,
    ENNReal.toReal_ofReal h0, ENNReal.toReal_ofReal (by linarith)]
  rfl

/-- **Dilución de orden `2m`.** Mezclar con otra ley de la clase no sale de la clase, y la parte de
información entre dos leyes diluidas se reduce punto a punto en un factor `η`. -/
theorem chi2_dilution {a b c η : ℝ} (hb : 0 < b) (hc : 0 ≤ c) (h0 : 0 < η) (h1 : η ≤ 1) :
    ((η * a + (1 - η) * c) - (η * b + (1 - η) * c)) ^ 2 / (η * b + (1 - η) * c) ≤
      η * ((a - b) ^ 2 / b) := by
  have hd : η * b ≤ η * b + (1 - η) * c := by nlinarith [mul_nonneg (sub_nonneg.2 h1) hc]
  have hp : 0 < η * b := mul_pos h0 hb
  calc _ = (η * (a - b)) ^ 2 / (η * b + (1 - η) * c) := by ring_nf
    _ ≤ (η * (a - b)) ^ 2 / (η * b) := div_le_div_of_nonneg_left (sq_nonneg _) hp hd
    _ = _ := by field_simp; ring

/-- Versión integrada de `chi2_dilution`. -/
theorem chi2_dilution_integral {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω) (a b c : Ω → ℝ)
    {η : ℝ} (hb : ∀ x, 0 < b x) (hc : ∀ x, 0 ≤ c x) (h0 : 0 < η) (h1 : η ≤ 1)
    (hi : Integrable (fun x => (a x - b x) ^ 2 / b x) μ) :
    ∫ x, ((η * a x + (1 - η) * c x) - (η * b x + (1 - η) * c x)) ^ 2 /
      (η * b x + (1 - η) * c x) ∂μ ≤ η * ∫ x, (a x - b x) ^ 2 / b x ∂μ := by
  rw [← integral_const_mul]
  refine integral_mono_of_nonneg (Filter.Eventually.of_forall fun x => ?_) (hi.const_mul η)
    (Filter.Eventually.of_forall fun x => chi2_dilution (hb x) (hc x) h0 h1)
  have : 0 ≤ (1 - η) * c x := mul_nonneg (by linarith) (hc x)
  have := mul_pos h0 (hb x)
  positivity

end AntiPinsker
