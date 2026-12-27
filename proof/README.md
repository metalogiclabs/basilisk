# When can the visible crescent calculation run?

Use binary64 epsilon ε = 2⁻⁵² and unit roundoff u = ε/2. Lowercase angles
are exact for the represented positions and supplied radii. A, B, C are
the computed Sun radius, body radius and separation in radians.

[Contact.lean](Contact.lean) proves that a computed score above 32ε
implies c > b − a under its stated one-sided bounds. This excludes
a truly hidden Sun from the new branch. It does not certify libm, the
returned fraction, the existing fallback, or the smallest possible guard.

## Why these bounds

The estimates below are an analytical model, outside the Lean proof.
Assume positive ranges, observers outside both bodies, angles A and B
in [0, π/2], round-to-nearest operations including square root, no unsafe
reassociation, normal intermediates or exact zeros, and absolute errors
at most 4u for asin, atan2 and cos in the range used under totality.

* **Radii.** Each vector component incurs a subtraction error of at most u
  relative. Three squares, two additions, the square root and its rounding
  contribute factors between (1−u)^(5/2) and (1+u)^(5/2) to the norm.
  Including the division, the ratio lies between (1−u)/(1+u)^(7/2)
  and (1+u)/(1−u)^(7/2) times its exact value, within 5u.
  Clamping cannot increase the error. Since sine is 1-Lipschitz, each
  sine error is below 9u, hence at most 5ε. The proved chord inequality
  converts these to 5ε for (A−a) cos B and 10ε for (b−B) cos B.
  It remains valid near the limb.
* **Separation.** Positive common norm divisors cancel from atan2.
  After removing that scale, each component has subtraction and division
  rounding. Write γₙ = nu/(1−nu). The dot error is at most γ₇ by
  Cauchy–Schwarz. The cross error is at most √2 γ₆ because each
  component sums two signed products and the sum of their squares over
  all components is at most one for unit inputs. The rounded norm adds
  less than 2.51u. Thus the two errors are below 7.01u and 12u respectively.
  Their joint distance from the ideal unit pair is below 14u, changing
  its angle by at most asin(14u) < 15u. With atan2 this is below 10ε.
* **Score.** Under totality C ≤ π/2 + 20u. Each subtraction in
  C − (B − A) has absolute rounding error below 2u. The computed gap has
  magnitude below 1.58, so the cosine error contributes at most 6.32u.
  The product rounding adds less than 2u. Together these fit in 7ε.

The budget is 5 + 10 + 10 + 7 = 32. A smaller 8ε gate fixed more
sampled cases, but even the allowed separation error alone can exceed it.
That observation concerns the model. It is not a measured libm failure.
