import AntiPinsker

/-!
Auditoría de axiomas.  Uso: `lake env lean AntiPinsker/Axioms.lean`.
Solo deben aparecer `propext`, `Classical.choice` y `Quot.sound`.
-/

open AntiPinsker

#print axioms gaussian_moment_rat
#print axioms Law.momentMatch
#print axioms A_O2_match
#print axioms A_O4_match
#print axioms A_O6_match
#print axioms B_O6_match
#print axioms A_P2_match
#print axioms A_P4_match
#print axioms A_P6_match
#print axioms B_P6_match
#print axioms A_S2_match
#print axioms A_S4_match
#print axioms A_S6_match
#print axioms B_S6_match
#print axioms A_P6_local
#print axioms A_O6_one_sided
#print axioms fibre_moment
#print axioms joint_moment
#print axioms sameMoments_warp_iff
#print axioms warp_regret
#print axioms second_difference
#print axioms kink
#print axioms integral_mix
#print axioms mix_match
#print axioms chi2_dilution_integral
#print axioms gaussian_rotation
#print axioms blackwell
#print axioms two_point
#print axioms adaptive_two_point
#print axioms law6_match
#print axioms anti_pinsker
#print axioms anti_pinsker_rate
#print axioms dual_bound
#print axioms hidden_failure_two
#print axioms hidden_failure_four
#print axioms hidden_failure_six
#print axioms wit2_match
#print axioms wit2_attains
#print axioms safety_blind
