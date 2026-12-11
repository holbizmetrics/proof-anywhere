theorem Tiny.ok (a b : Nat) : a + b = b + a := Nat.add_comm a b

theorem Tiny.cheat (a b : Nat) : a + b = b + a := by sorry
