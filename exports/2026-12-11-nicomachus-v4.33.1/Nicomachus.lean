/-! Nicomachus's theorem: 0³ + 1³ + … + n³ = (0 + 1 + … + n)². Core Lean only (no Mathlib). -/

namespace Nicomachus

/-- `sumCubes n = 0³ + 1³ + … + n³` -/
def sumCubes : Nat → Nat
  | 0 => 0
  | n + 1 => sumCubes n + (n + 1) ^ 3

/-- `tri n = 0 + 1 + … + n` -/
def tri : Nat → Nat
  | 0 => 0
  | n + 1 => tri n + (n + 1)

theorem two_mul_tri (n : Nat) : 2 * tri n = n * (n + 1) := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [tri]; grind

theorem four_mul_sumCubes (n : Nat) : 4 * sumCubes n = (n * (n + 1)) ^ 2 := by
  induction n with
  | zero => rfl
  | succ k ih => simp only [sumCubes]; grind

theorem main (n : Nat) : sumCubes n = (tri n) ^ 2 := by
  have h1 := two_mul_tri n
  have h2 := four_mul_sumCubes n
  grind

end Nicomachus

#print axioms Nicomachus.main
