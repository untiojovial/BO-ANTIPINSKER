import AntiPinsker.Moments

/-!
# Parejas racionales O, P y S con 2, 4 y 6 momentos

Archivo generado por `gen_pairs.py` a partir de `results/e1a_*.json`.  La comprobación de momentos es
aritmética exacta en `ℚ`, evaluada por el núcleo (`decide +kernel`).
-/

open MeasureTheory Set
open scoped ENNReal

namespace AntiPinsker

def A_O2 : Law where
  pieces := [⟨1, (1/4), (1/2), (1/2)⟩]
  atoms := [(-5/4, 29/300), (-1, 59/180), (5/4, 293/900)]

theorem A_O2_match : MomentMatch 2 A_O2.meas :=
  A_O2.momentMatch 2 (by decide +kernel) (by decide +kernel)

def B_O2 : Law where
  pieces := [⟨(-1), (1/4), (1/2), (1/2)⟩]
  atoms := [(5/4, 29/300), (1, 59/180), (-5/4, 293/900)]

theorem B_O2_match : MomentMatch 2 B_O2.meas :=
  B_O2.momentMatch 2 (by decide +kernel) (by decide +kernel)

def A_O4 : Law where
  pieces := [⟨1, (1/4), (1/2), (1/2)⟩]
  atoms := [(-6, 2129/80438400), (-5/4, 75332/223155), (-1, 13619/705600), (1, 2487841/6350400), (6, 163769/122774400)]

theorem A_O4_match : MomentMatch 4 A_O4.meas :=
  A_O4.momentMatch 4 (by decide +kernel) (by decide +kernel)

def B_O4 : Law where
  pieces := [⟨(-1), (1/4), (1/2), (1/2)⟩]
  atoms := [(6, 2129/80438400), (5/4, 75332/223155), (1, 13619/705600), (-1, 2487841/6350400), (-6, 163769/122774400)]

theorem B_O4_match : MomentMatch 4 B_O4.meas :=
  B_O4.momentMatch 4 (by decide +kernel) (by decide +kernel)

def A_O6 : Law where
  pieces := [⟨1, (1/4), (1/2), (1/2)⟩]
  atoms := [(-5/2, 992219551/32710778100), (-1, 93003223/344323980), (-3/4, 23264266/258242985), (3/4, 51245092/258242985), (1, 14979353/132432300), (9/4, 258166/6502275), (5/2, 3540244/430404975)]

theorem A_O6_match : MomentMatch 6 A_O6.meas :=
  A_O6.momentMatch 6 (by decide +kernel) (by decide +kernel)

def B_O6 : Law where
  pieces := [⟨(-1), (1/4), (1/2), (1/2)⟩]
  atoms := [(5/2, 992219551/32710778100), (1, 93003223/344323980), (3/4, 23264266/258242985), (-3/4, 51245092/258242985), (-1, 14979353/132432300), (-9/4, 258166/6502275), (-5/2, 3540244/430404975)]

theorem B_O6_match : MomentMatch 6 B_O6.meas :=
  B_O6.momentMatch 6 (by decide +kernel) (by decide +kernel)

def A_P2 : Law where
  pieces := [⟨1, (1/4), (1/2), (1/2)⟩, ⟨(-1), (1/16), (3/2), (1/2)⟩]
  atoms := [(-5/4, 1709/8400), (-1, 93/560), (5/4, 2671/8400)]

theorem A_P2_match : MomentMatch 2 A_P2.meas :=
  A_P2.momentMatch 2 (by decide +kernel) (by decide +kernel)

def B_P2 : Law where
  pieces := [⟨(-1), (1/4), (1/2), (1/2)⟩, ⟨1, (1/16), (3/2), (1/2)⟩]
  atoms := [(5/4, 1709/8400), (1, 93/560), (-5/4, 2671/8400)]

theorem B_P2_match : MomentMatch 2 B_P2.meas :=
  B_P2.momentMatch 2 (by decide +kernel) (by decide +kernel)

def A_P4 : Law where
  pieces := [⟨1, (1/4), (1/2), (1/2)⟩, ⟨(-1), (1/16), (3/2), (1/2)⟩]
  atoms := [(-6, 2365103/10263939840), (-5/4, 4532795/13746348), (1, 17129237/69854400), (5/4, 849589/7636860), (6, 1112561/1047340800)]

theorem A_P4_match : MomentMatch 4 A_P4.meas :=
  A_P4.momentMatch 4 (by decide +kernel) (by decide +kernel)

def B_P4 : Law where
  pieces := [⟨(-1), (1/4), (1/2), (1/2)⟩, ⟨1, (1/16), (3/2), (1/2)⟩]
  atoms := [(6, 2365103/10263939840), (5/4, 4532795/13746348), (-1, 17129237/69854400), (-5/4, 849589/7636860), (-6, 1112561/1047340800)]

theorem B_P4_match : MomentMatch 4 B_P4.meas :=
  B_P4.momentMatch 4 (by decide +kernel) (by decide +kernel)

def A_P6 : Law where
  pieces := [⟨1, (1/4), (1/2), (1/2)⟩, ⟨(-1), (1/16), (3/2), (1/2)⟩]
  atoms := [(-5/2, 7966901/264864600), (-1, 84894569/275459184), (-3/4, 415453/46953270), (3/4, 2534767/19864845), (1, 89149679/529729200), (9/4, 1707247/52702650), (5/2, 83272639/6886479600)]

theorem A_P6_match : MomentMatch 6 A_P6.meas :=
  A_P6.momentMatch 6 (by decide +kernel) (by decide +kernel)

def B_P6 : Law where
  pieces := [⟨(-1), (1/4), (1/2), (1/2)⟩, ⟨1, (1/16), (3/2), (1/2)⟩]
  atoms := [(5/2, 7966901/264864600), (1, 84894569/275459184), (3/4, 415453/46953270), (-3/4, 2534767/19864845), (-1, 89149679/529729200), (-9/4, 1707247/52702650), (-5/2, 83272639/6886479600)]

theorem B_P6_match : MomentMatch 6 B_P6.meas :=
  B_P6.momentMatch 6 (by decide +kernel) (by decide +kernel)

def A_S2 : Law where
  pieces := [⟨1, (1/8), (1/2), (1/2)⟩, ⟨(-1), (1/8), (1/2), (1/2)⟩]
  atoms := [(-5/4, 2/25), (-1, 59/180), (5/4, 77/225)]

theorem A_S2_match : MomentMatch 2 A_S2.meas :=
  A_S2.momentMatch 2 (by decide +kernel) (by decide +kernel)

def B_S2 : Law where
  pieces := [⟨(-1), (1/8), (1/2), (1/2)⟩, ⟨1, (1/32), (3/2), (1/2)⟩]
  atoms := [(-1, 6031/13440), (1, 361/2688), (5/4, 73/280)]

theorem B_S2_match : MomentMatch 2 B_S2.meas :=
  B_S2.momentMatch 2 (by decide +kernel) (by decide +kernel)

def A_S4 : Law where
  pieces := [⟨1, (1/8), (1/2), (1/2)⟩, ⟨(-1), (1/8), (1/2), (1/2)⟩]
  atoms := [(-6, 4021/33324480), (-5/4, 374788/1115775), (1, 93229/226800), (5/4, 208/123975), (6, 29509/23803200)]

theorem A_S4_match : MomentMatch 4 A_S4.meas :=
  A_S4.momentMatch 4 (by decide +kernel) (by decide +kernel)

def B_S4 : Law where
  pieces := [⟨(-1), (1/8), (1/2), (1/2)⟩, ⟨1, (1/32), (3/2), (1/2)⟩]
  atoms := [(-6, 3400267/7078579200), (-5/4, 5803489/34365870), (-1, 14093257/62092800), (1, 49896103/111767040), (6, 2151431/2160829440)]

theorem B_S4_match : MomentMatch 4 B_S4.meas :=
  B_S4.momentMatch 4 (by decide +kernel) (by decide +kernel)

def A_S6 : Law where
  pieces := [⟨1, (1/8), (1/2), (1/2)⟩, ⟨(-1), (1/8), (1/2), (1/2)⟩]
  atoms := [(-5/2, 25674211/849630600), (-1, 660757/2235870), (-3/4, 96578/3353805), (3/4, 871076/3353805), (1, 75407/859950), (9/4, 258166/6502275), (5/2, 372961/44717400)]

theorem A_S6_match : MomentMatch 6 A_S6.meas :=
  A_S6.momentMatch 6 (by decide +kernel) (by decide +kernel)

def B_S6 : Law where
  pieces := [⟨(-1), (1/8), (1/2), (1/2)⟩, ⟨1, (1/32), (3/2), (1/2)⟩]
  atoms := [(-5/2, 985928873/37383746400), (-9/4, 42244231/5545940400), (-1, 743030293/3443239800), (-3/4, 251945017/1770809040), (3/4, 4963147181/12395663280), (9/4, 132678305/2883889008), (5/2, 115324327/21807185400)]

theorem B_S6_match : MomentMatch 6 B_S6.meas :=
  B_S6.momentMatch 6 (by decide +kernel) (by decide +kernel)

end AntiPinsker
