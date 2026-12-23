import Mathlib

/-!
# Clases de momentos y leyes racionales explícitas

`MomentMatch N P`: `P` es una probabilidad en `ℝ` con los momentos `0..N` de `N(0,1)`.
`Law`: ley formada por átomos racionales y piezas de densidad `m·a·t^(a-1)/δ^a` junto al empate,
realizadas como imagen de la medida uniforme por `u ↦ s·δ·u^(1/a)`.
-/

open MeasureTheory ProbabilityTheory Set
open scoped ENNReal

namespace AntiPinsker

/-! ## Momentos gaussianos -/

/-- Polinomios `p` con `d^n/dt^n exp(t²/2) = p_n(t) exp(t²/2)`. -/
noncomputable def gpoly : ℕ → Polynomial ℝ
  | 0 => 1
  | n + 1 => Polynomial.derivative (gpoly n) + Polynomial.X * gpoly n

lemma iteratedDeriv_gauss (n : ℕ) :
    iteratedDeriv n (fun t : ℝ => Real.exp (t ^ 2 / 2)) =
      fun t => (gpoly n).eval t * Real.exp (t ^ 2 / 2) := by
  induction n with
  | zero => ext t; simp [gpoly]
  | succ n ih =>
    rw [iteratedDeriv_succ, ih]
    ext t
    have h1 : HasDerivAt (fun t : ℝ => Real.exp (t ^ 2 / 2)) (Real.exp (t ^ 2 / 2) * t) t := by
      have h0 : HasDerivAt (fun t : ℝ => t ^ 2 / 2) t t := by
        have := (hasDerivAt_pow 2 t).div_const 2
        convert this using 1; norm_num
      exact h0.exp
    have h2 := ((gpoly n).hasDerivAt t).mul h1
    rw [h2.deriv]
    simp [gpoly]; ring

/-- Los momentos de `N(0,1)` son los valores en `0` de `gpoly`. -/
theorem gaussian_moment (n : ℕ) : ∫ x, x ^ n ∂(gaussianReal 0 1) = (gpoly n).eval 0 := by
  have h := iteratedDeriv_mgf_zero (X := id) (μ := gaussianReal 0 1)
    (by rw [integrableExpSet_id_gaussianReal]; simp) n
  rw [mgf_id_gaussianReal] at h
  have e : (fun t : ℝ => Real.exp ((0 : ℝ) * t + ((1 : NNReal) : ℝ) * t ^ 2 / 2)) =
      fun t => Real.exp (t ^ 2 / 2) := by ext t; simp
  rw [e, iteratedDeriv_gauss] at h
  simpa using h.symm

lemma integrable_pow_gaussian (n : ℕ) : Integrable (fun x : ℝ => x ^ n) (gaussianReal 0 1) := by
  have h := integrable_pow_of_mem_interior_integrableExpSet (X := id) (μ := gaussianReal 0 1)
    (by rw [integrableExpSet_id_gaussianReal]; simp) n
  simpa using h

/-- Momentos de `N(0,1)` en racionales: `1,0,1,0,3,0,15`. -/
def gmom : ℕ → ℚ
  | 0 => 1
  | 1 => 0
  | n + 2 => (n + 1) * gmom n

lemma gpoly_eval_zero_succ_succ (n : ℕ) :
    (gpoly (n + 2)).eval 0 = (n + 1) * (gpoly n).eval 0 := by
  have der : ∀ n, Polynomial.derivative (gpoly (n + 1)) = ((n : ℝ) + 1) • gpoly n +
      (0 : Polynomial ℝ) := by
    intro n
    induction n with
    | zero => simp [gpoly]
    | succ n ih =>
      rw [add_zero] at ih ⊢
      have e : gpoly (n + 1 + 1) = Polynomial.derivative (gpoly (n + 1)) +
        Polynomial.X * gpoly (n + 1) := rfl
      rw [e, ih]
      simp only [Polynomial.derivative_add, Polynomial.derivative_mul, Polynomial.derivative_smul,
        Polynomial.derivative_X, one_mul, ih]
      have e2 : gpoly (n + 1) = Polynomial.derivative (gpoly n) + Polynomial.X * gpoly n := rfl
      push_cast
      rw [add_smul ((n : ℝ) + 1) 1, one_smul, mul_smul_comm]
      have e3 : ((n : ℝ) + 1) • gpoly (n + 1) = ((n : ℝ) + 1) • Polynomial.derivative (gpoly n) +
        ((n : ℝ) + 1) • (Polynomial.X * gpoly n) := by rw [e2, smul_add]
      rw [e3]; abel
  have e : gpoly (n + 2) = Polynomial.derivative (gpoly (n + 1)) +
    Polynomial.X * gpoly (n + 1) := rfl
  rw [e, der]; simp

theorem gaussian_moment_rat (n : ℕ) : ∫ x, x ^ n ∂(gaussianReal 0 1) = (gmom n : ℝ) := by
  rw [gaussian_moment]
  induction n using Nat.twoStepInduction with
  | zero => simp [gpoly, gmom]
  | one => simp [gpoly, gmom]
  | more n ih _ => rw [gpoly_eval_zero_succ_succ, ih, gmom]; push_cast; ring

/-- Probabilidades con los momentos `0..N` de `N(0,1)`. -/
structure MomentMatch (N : ℕ) (P : Measure ℝ) : Prop where
  prob : IsProbabilityMeasure P
  integrable : ∀ j ≤ N, Integrable (fun x : ℝ => x ^ j) P
  moment : ∀ j ≤ N, ∫ x, x ^ j ∂P = (gmom j : ℝ)

theorem gaussian_match (N : ℕ) : MomentMatch N (gaussianReal 0 1) :=
  ⟨inferInstance, fun j _ => integrable_pow_gaussian j, fun j _ => gaussian_moment_rat j⟩

/-! ## Leyes racionales -/

/-- Pieza de densidad junto al empate: signo, masa, exponente y longitud. -/
structure Piece where
  s : ℚ
  m : ℚ
  a : ℚ
  d : ℚ

/-- Imagen de la uniforme en `(0,1]` por `u ↦ s·d·u^(1/a)`, con masa `m`. -/
noncomputable def Piece.meas (p : Piece) : Measure ℝ :=
  ENNReal.ofReal p.m • (volume.restrict (Ioc (0 : ℝ) 1)).map
    (fun u => (p.s * p.d : ℝ) * u ^ (1 / (p.a : ℝ)))

def Piece.mom (p : Piece) (j : ℕ) : ℚ := p.m * ((p.s * p.d) ^ j * (p.a / (p.a + j)))

noncomputable def atomMeas (x : ℚ × ℚ) : Measure ℝ := ENNReal.ofReal x.2 • Measure.dirac (x.1 : ℝ)

structure Law where
  pieces : List Piece
  atoms : List (ℚ × ℚ)

noncomputable def Law.meas (L : Law) : Measure ℝ :=
  (L.pieces.map Piece.meas).sum + (L.atoms.map atomMeas).sum

def Law.mom (L : Law) (j : ℕ) : ℚ :=
  (L.pieces.map (·.mom j)).sum + (L.atoms.map fun x => x.2 * x.1 ^ j).sum

/-- Condiciones decidibles: masas no negativas y exponentes positivos. -/
def Law.Valid (L : Law) : Prop :=
  (∀ p ∈ L.pieces, 0 ≤ p.m ∧ 0 < p.a) ∧ ∀ x ∈ L.atoms, 0 ≤ x.2

instance (L : Law) : Decidable L.Valid := by unfold Law.Valid; infer_instance

lemma piece_measurable (p : Piece) :
    Measurable (fun u : ℝ => (p.s * p.d : ℝ) * u ^ (1 / (p.a : ℝ))) := by fun_prop

lemma piece_moment (p : Piece) (hm : 0 ≤ p.m) (ha : 0 < p.a) (j : ℕ) :
    Integrable (fun x : ℝ => x ^ j) p.meas ∧ ∫ x, x ^ j ∂p.meas = (p.mom j : ℝ) := by
  have ha' : (0 : ℝ) < p.a := by exact_mod_cast ha
  have hr : (-1 : ℝ) < j / p.a := lt_of_lt_of_le neg_one_lt_zero (by positivity)
  have e : EqOn (fun u : ℝ => ((p.s * p.d : ℝ) * u ^ (1 / (p.a : ℝ))) ^ j)
      (fun u => (p.s * p.d : ℝ) ^ j * u ^ ((j : ℝ) / p.a)) (Ioc 0 1) := by
    intro u hu
    simp only [mul_pow]
    rw [← Real.rpow_natCast (u ^ (1 / (p.a : ℝ))) j, ← Real.rpow_mul hu.1.le]
    congr 2; ring
  have hi : IntegrableOn (fun u : ℝ => ((p.s * p.d : ℝ) * u ^ (1 / (p.a : ℝ))) ^ j) (Ioc 0 1) := by
    rw [integrableOn_congr_fun e measurableSet_Ioc]
    have := (intervalIntegral.intervalIntegrable_rpow' (a := 0) (b := 1) hr).1
    exact this.const_mul _
  have hpm : AEStronglyMeasurable (fun x : ℝ => x ^ j) ((volume.restrict (Ioc (0 : ℝ) 1)).map
      (fun u => (p.s * p.d : ℝ) * u ^ (1 / (p.a : ℝ)))) := by fun_prop
  constructor
  · unfold Piece.meas
    refine Integrable.smul_measure ?_ ENNReal.ofReal_ne_top
    rw [integrable_map_measure hpm (piece_measurable p).aemeasurable]
    exact hi
  · unfold Piece.meas
    rw [integral_smul_measure, integral_map (piece_measurable p).aemeasurable hpm,
      setIntegral_congr_fun measurableSet_Ioc e, integral_const_mul,
      ← intervalIntegral.integral_of_le zero_le_one, integral_rpow (Or.inl hr),
      ENNReal.toReal_ofReal (by exact_mod_cast hm)]
    have h1 : (j : ℝ) / p.a + 1 ≠ 0 := by positivity
    rw [Real.one_rpow, Real.zero_rpow h1]
    simp only [Piece.mom, smul_eq_mul]
    push_cast
    have h2 : (p.a : ℝ) + j ≠ 0 := by positivity
    have h3 : (p.a : ℝ) ≠ 0 := ha'.ne'
    congr 2
    rw [div_add_one h3, sub_zero, one_div_div, add_comm]

lemma atom_moment (x : ℚ × ℚ) (h : 0 ≤ x.2) (j : ℕ) :
    Integrable (fun y : ℝ => y ^ j) (atomMeas x) ∧
      ∫ y, y ^ j ∂(atomMeas x) = ((x.2 * x.1 ^ j : ℚ) : ℝ) := by
  constructor
  · exact (integrable_dirac (by simp [enorm_eq_nnnorm])).smul_measure ENNReal.ofReal_ne_top
  · unfold atomMeas
    rw [integral_smul_measure, integral_dirac, ENNReal.toReal_ofReal (by exact_mod_cast h)]
    push_cast; rfl

lemma list_moment {α : Type*} (l : List α) (μ : α → Measure ℝ) (c : α → ℚ) (j : ℕ)
    (h : ∀ x ∈ l, Integrable (fun y : ℝ => y ^ j) (μ x) ∧ ∫ y, y ^ j ∂(μ x) = (c x : ℝ)) :
    Integrable (fun y : ℝ => y ^ j) (l.map μ).sum ∧
      ∫ y, y ^ j ∂(l.map μ).sum = ((l.map c).sum : ℚ) := by
  induction l with
  | nil => simp
  | cons a l ih =>
    have ha := h a (by simp)
    have hl := ih fun x hx => h x (by simp [hx])
    simp only [List.map_cons, List.sum_cons]
    exact ⟨ha.1.add_measure hl.1, by rw [integral_add_measure ha.1 hl.1, ha.2, hl.2]; push_cast; ring⟩

/-- El momento de la medida es el racional `Law.mom`. -/
theorem Law.moment (L : Law) (h : L.Valid) (j : ℕ) :
    Integrable (fun x : ℝ => x ^ j) L.meas ∧ ∫ x, x ^ j ∂L.meas = (L.mom j : ℝ) := by
  have h1 := list_moment L.pieces Piece.meas (·.mom j) j
    fun p hp => piece_moment p (h.1 p hp).1 (h.1 p hp).2 j
  have h2 := list_moment L.atoms atomMeas (fun x => x.2 * x.1 ^ j) j
    fun x hx => atom_moment x (h.2 x hx) j
  refine ⟨h1.1.add_measure h2.1, ?_⟩
  unfold Law.meas Law.mom
  rw [integral_add_measure h1.1 h2.1, h1.2, h2.2]; push_cast; ring

/-- **Igualdad exacta de momentos**: basta una comprobación finita en `ℚ`. -/
theorem Law.momentMatch (L : Law) (N : ℕ) (h : L.Valid) (hm : ∀ j < N + 1, L.mom j = gmom j) :
    MomentMatch N L.meas := by
  have h0 := L.moment h 0
  have hf : IsFiniteMeasure L.meas := by
    have := h0.1
    simp only [pow_zero, integrable_const_iff, one_ne_zero, false_or] at this
    exact this
  refine ⟨⟨?_⟩, fun j _ => (L.moment h j).1, fun j hj => ?_⟩
  · have e := h0.2
    rw [hm 0 (by omega)] at e
    simp only [pow_zero, integral_const, smul_eq_mul, mul_one, gmom, Rat.cast_one] at e
    rw [← ENNReal.toReal_eq_one_iff]
    simpa [Measure.real] using e
  · rw [(L.moment h j).2, hm j (by omega)]

end AntiPinsker
