import AntiPinsker.Pairs

/-!
# Forma local de las parejas junto al empate

Demuestra que las medidas de `Pairs` tienen de verdad los exponentes locales que usa el Teorema 2.
-/

open MeasureTheory Set
open scoped ENNReal

namespace AntiPinsker

lemma scale_preimage {a d t : ℝ} (ha : 0 < a) (hd : 0 < d) (ht : 0 < t) (htd : t ≤ d) :
    {u : ℝ | 0 < d * u ^ (1 / a) ∧ d * u ^ (1 / a) ≤ t} ∩ Ioc 0 1 = Ioc 0 ((t / d) ^ a) := by
  have h1 : (t / d) ^ a ≤ 1 :=
    Real.rpow_le_one (by positivity) ((div_le_one hd).2 htd) ha.le
  ext u
  simp only [mem_inter_iff, mem_setOf_eq, mem_Ioc]
  constructor
  · rintro ⟨⟨-, h⟩, hu, -⟩
    refine ⟨hu, ?_⟩
    have : u ^ (1 / a) ≤ t / d := by rw [le_div_iff₀ hd]; linarith
    calc u = (u ^ (1 / a)) ^ a := by rw [← Real.rpow_mul hu.le]; field_simp
      _ ≤ _ := Real.rpow_le_rpow (by positivity) this ha.le
  · rintro ⟨hu, h⟩
    refine ⟨⟨by positivity, ?_⟩, hu, h.trans h1⟩
    have : u ^ (1 / a) ≤ t / d := by
      calc u ^ (1 / a) ≤ ((t / d) ^ a) ^ (1 / a) := Real.rpow_le_rpow hu.le h (by positivity)
        _ = t / d := by rw [← Real.rpow_mul (by positivity)]; field_simp
    calc d * u ^ (1 / a) ≤ d * (t / d) := by gcongr
      _ = t := by field_simp

/-- Una pieza positiva pone masa exacta `m (t/d)^a` en `(0,t]` y nada en `[-t,0)`. -/
theorem piece_pos (m a d : ℚ) (ha : 0 < a) (hd : 0 < d) {t : ℝ} (ht : 0 < t) (htd : t ≤ d) :
    (Piece.mk 1 m a d).meas (Ioc 0 t) = ENNReal.ofReal m * ENNReal.ofReal ((t / d) ^ (a : ℝ)) ∧
      (Piece.mk 1 m a d).meas (Ico (-t) 0) = 0 := by
  have ha' : (0 : ℝ) < a := by exact_mod_cast ha
  have hd' : (0 : ℝ) < d := by exact_mod_cast hd
  have hm := piece_measurable ⟨1, m, a, d⟩
  constructor
  · rw [Piece.meas, Measure.smul_apply, Measure.map_apply hm measurableSet_Ioc,
      Measure.restrict_apply (hm measurableSet_Ioc), smul_eq_mul]
    congr 1
    have := scale_preimage ha' hd' ht htd
    simp only [Rat.cast_one, one_mul]
    change volume ({u : ℝ | 0 < (d : ℝ) * u ^ (1 / (a : ℝ)) ∧ (d : ℝ) * u ^ (1 / (a : ℝ)) ≤ t} ∩
      Ioc 0 1) = _
    rw [this, Real.volume_Ioc, sub_zero]
  · rw [Piece.meas, Measure.smul_apply, Measure.map_apply hm measurableSet_Ico,
      Measure.restrict_apply (hm measurableSet_Ico), smul_eq_mul]
    convert mul_zero _
    convert measure_empty (μ := volume)
    ext u
    simp only [Rat.cast_one, one_mul, mem_inter_iff, mem_preimage, mem_Ico, mem_Ioc,
      mem_empty_iff_false, iff_false, not_and]
    rintro ⟨-, h⟩ hu
    have : 0 < (d : ℝ) * u ^ (1 / (a : ℝ)) := by positivity
    linarith

/-- Una pieza negativa, al revés. -/
theorem piece_neg (m a d : ℚ) (ha : 0 < a) (hd : 0 < d) {t : ℝ} (ht : 0 < t) (htd : t ≤ d) :
    (Piece.mk (-1) m a d).meas (Ico (-t) 0) = ENNReal.ofReal m * ENNReal.ofReal ((t / d) ^ (a : ℝ)) ∧
      (Piece.mk (-1) m a d).meas (Ioc 0 t) = 0 := by
  have ha' : (0 : ℝ) < a := by exact_mod_cast ha
  have hd' : (0 : ℝ) < d := by exact_mod_cast hd
  have hm := piece_measurable ⟨-1, m, a, d⟩
  constructor
  · rw [Piece.meas, Measure.smul_apply, Measure.map_apply hm measurableSet_Ico,
      Measure.restrict_apply (hm measurableSet_Ico), smul_eq_mul]
    congr 1
    have := scale_preimage ha' hd' ht htd
    rw [show ENNReal.ofReal ((t / (d : ℝ)) ^ (a : ℝ)) = volume (Ioc (0 : ℝ) ((t / d) ^ (a : ℝ))) by
      rw [Real.volume_Ioc, sub_zero], ← this]
    congr 1; ext u
    simp only [Rat.cast_neg, Rat.cast_one, neg_mul, one_mul, mem_inter_iff, mem_preimage, mem_Ico,
      mem_setOf_eq]
    constructor <;> rintro ⟨⟨h1, h2⟩, h3⟩ <;> exact ⟨⟨by linarith, by linarith⟩, h3⟩
  · rw [Piece.meas, Measure.smul_apply, Measure.map_apply hm measurableSet_Ioc,
      Measure.restrict_apply (hm measurableSet_Ioc), smul_eq_mul]
    convert mul_zero _
    convert measure_empty (μ := volume)
    ext u
    simp only [Rat.cast_neg, Rat.cast_one, neg_mul, one_mul, mem_inter_iff, mem_preimage, mem_Ioc,
      mem_empty_iff_false, iff_false, not_and]
    rintro ⟨h, -⟩ hu
    have : 0 < (d : ℝ) * u ^ (1 / (a : ℝ)) := by positivity
    linarith

lemma atoms_far (l : List (ℚ × ℚ)) (s : Set ℝ) (hs : MeasurableSet s)
    (h : ∀ x ∈ l, ((x.1 : ℚ) : ℝ) ∉ s) : (l.map atomMeas).sum s = 0 := by
  induction l with
  | nil => simp
  | cons a l ih =>
    simp only [List.map_cons, List.sum_cons, Measure.add_apply]
    rw [ih fun x hx => h x (by simp [hx]), add_zero, atomMeas, Measure.smul_apply,
      Measure.dirac_apply' _ hs]
    simp [h a (by simp)]

/-- Comprobación decidible: todos los átomos cumplen `|x| ≥ 3/4`. -/
def Far (L : Law) : Prop := ∀ x ∈ L.atoms, x.1 ≤ -3 / 4 ∨ 3 / 4 ≤ x.1

instance (L : Law) : Decidable (Far L) := by unfold Far; infer_instance

lemma far_not_mem (L : Law) (h : Far L) {t : ℝ} (ht : t ≤ 1 / 2) :
    (∀ x ∈ L.atoms, ((x.1 : ℚ) : ℝ) ∉ Ioc 0 t) ∧ ∀ x ∈ L.atoms, ((x.1 : ℚ) : ℝ) ∉ Ico (-t) 0 := by
  constructor <;> intro x hx ⟨h1, h2⟩ <;> rcases h x hx with h' | h'
  all_goals
    have : ((x.1 : ℚ) : ℝ) ≤ ((-3 / 4 : ℚ) : ℝ) ∨ ((3 / 4 : ℚ) : ℝ) ≤ ((x.1 : ℚ) : ℝ) := by
      first | exact Or.inl (by exact_mod_cast h') | exact Or.inr (by exact_mod_cast h')
    push_cast at this
    rcases this with h | h <;> linarith

/-- **Ley local de una ley con una pieza a cada lado.** -/
theorem two_sided (L : Law) (m₁ a₁ m₂ a₂ : ℚ) (hL : L.pieces = [⟨1, m₁, a₁, 1 / 2⟩, ⟨-1, m₂, a₂, 1 / 2⟩])
    (h₁ : 0 < a₁) (h₂ : 0 < a₂) (hf : Far L) {t : ℝ} (ht : 0 < t) (h : t ≤ 1 / 2) :
    L.meas (Ioc 0 t) = ENNReal.ofReal m₁ * ENNReal.ofReal ((2 * t) ^ (a₁ : ℝ)) ∧
      L.meas (Ico (-t) 0) = ENNReal.ofReal m₂ * ENNReal.ofReal ((2 * t) ^ (a₂ : ℝ)) := by
  have hd : t ≤ ((1 / 2 : ℚ) : ℝ) := by push_cast; linarith
  have e : t / ((1 / 2 : ℚ) : ℝ) = 2 * t := by push_cast; ring
  obtain ⟨p1, p2⟩ := piece_pos m₁ a₁ (1 / 2) h₁ (by norm_num) ht hd
  obtain ⟨n1, n2⟩ := piece_neg m₂ a₂ (1 / 2) h₂ (by norm_num) ht hd
  rw [e] at p1 n1
  obtain ⟨f1, f2⟩ := far_not_mem L hf h
  constructor
  · rw [Law.meas, Measure.add_apply, atoms_far _ _ measurableSet_Ioc f1, hL]
    simp only [List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, Measure.add_apply,
      Measure.coe_zero, Pi.zero_apply, add_zero, p1, n2]
  · rw [Law.meas, Measure.add_apply, atoms_far _ _ measurableSet_Ico f2, hL]
    simp only [List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, Measure.add_apply,
      Measure.coe_zero, Pi.zero_apply, add_zero, zero_add, p2, n1]

/-- **Pareja P con seis momentos.** `A` pone masa `(2t)^{1/2}/4` en `(0,t]` y `(2t)^{3/2}/16` en
`[-t,0)`: exponentes `1/2` y `3/2`, asimetría `d = 1/2`. -/
theorem A_P6_local {t : ℝ} (ht : 0 < t) (h : t ≤ 1 / 2) :
    A_P6.meas (Ioc 0 t) = ENNReal.ofReal (1 / 4 : ℚ) * ENNReal.ofReal ((2 * t) ^ ((1 / 2 : ℚ) : ℝ)) ∧
      A_P6.meas (Ico (-t) 0) =
        ENNReal.ofReal (1 / 16 : ℚ) * ENNReal.ofReal ((2 * t) ^ ((3 / 2 : ℚ) : ℝ)) :=
  two_sided A_P6 _ _ _ _ rfl (by norm_num) (by norm_num) (by decide +kernel) ht h

/-- **Pareja O con seis momentos.** `A` no pone masa alguna en `[-t,0)`: junto al empate solo hay
márgenes positivos. -/
theorem A_O6_one_sided {t : ℝ} (ht : 0 < t) (h : t ≤ 1 / 2) :
    A_O6.meas (Ico (-t) 0) = 0 ∧
      A_O6.meas (Ioc 0 t) = ENNReal.ofReal (1 / 4 : ℚ) * ENNReal.ofReal ((2 * t) ^ ((1 / 2 : ℚ) : ℝ)) := by
  have hd : t ≤ ((1 / 2 : ℚ) : ℝ) := by push_cast; linarith
  have e : t / ((1 / 2 : ℚ) : ℝ) = 2 * t := by push_cast; ring
  obtain ⟨p1, p2⟩ := piece_pos (1 / 4) (1 / 2) (1 / 2) (by norm_num) (by norm_num) ht hd
  rw [e] at p1
  obtain ⟨f1, f2⟩ := far_not_mem A_O6 (by decide +kernel) h
  have hL : A_O6.pieces = [⟨1, 1 / 4, 1 / 2, 1 / 2⟩] := rfl
  constructor
  · rw [Law.meas, Measure.add_apply, atoms_far _ _ measurableSet_Ico f2, hL]
    simp only [List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, Measure.add_apply,
      Measure.coe_zero, Pi.zero_apply, add_zero, p2]
  · rw [Law.meas, Measure.add_apply, atoms_far _ _ measurableSet_Ioc f1, hL]
    simp only [List.map_cons, List.map_nil, List.sum_cons, List.sum_nil, Measure.add_apply,
      Measure.coe_zero, Pi.zero_apply, add_zero, p1]

end AntiPinsker
