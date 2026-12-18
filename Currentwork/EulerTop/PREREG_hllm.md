# Hamiltonian LLM layer and the sedenion layer: pre-registration (2026-12-17, before the run)

Request (Cody): a deeper look at the Hamiltonian language model according to his work and the history of Tuning the Engine; an outline of how the example works; then Hamiltonian fields.

## H. The HLLM example (ZIP-0418 as written: dq/dt = p, dp/dt = −V'(q) + Attn(q); each layer a leapfrog step)
Toy: d = 8, V(q) = ½ qᵀKq + (λ/4)Σqᵢ⁴ (K symmetric positive), step dt = 0.05, 2,000 layers. Three forces: (g) gradient force −∇U (Jacobian symmetric); (a) an attention-like force
F(q) = Σⱼ softmax(β q·xⱼ)·Wxⱼ with a generic W (Jacobian not symmetric: not a gradient); (0) none. Comparators: leapfrog, explicit Euler (the residual-layer analogue h' = h + f(h)), RK4.
* H1: with the gradient force the leapfrog energy error stays bounded (no trend) and its step map is symplectic: ‖MᵀΩM − Ω‖ ≈ 1e-15; Euler drifts; RK4 drifts slowly.
* H2 (what the ZIP does not say): with the attention-like force the leapfrog step still has det = 1 EXACTLY (the kick (q, p) → (q, p + dt·F(q)) has Jacobian [[I,0],[dt·J_F, I]]) but it is NOT symplectic (defect ∝ dt·‖J_F − J_Fᵀ‖) and the energy has no conservation law. Volume preservation is not the same as being Hamiltonian. I EXPECT det = 1 and a non-zero symplectic defect.
* H3: the leapfrog layer is exactly invertible (round trip error 1e-15); the Euler layer is not invertible without solving.
* H4 (the blog's quantization claim, as a toy): round the state to b bits after every layer; the energy error of leapfrog grows more slowly than Euler's and RK4's. I DO NOT KNOW; a null (no advantage) would be a result.

## S. The sedenion layer: L_a for a unit sedenion a = cosθ·e0 + sinθ·û (Phase 17: "det(L_a) = 1, volume preserved, eigenvalues e^{±iθ}×8"; "H = L_a")
Random non-zero-divisor unit a (Gaussian, normalised), 500 samples; the engine's sedenion product.
* S1: det(L_a) = 1 (the history's claim). Falsified if the mean |det − 1| > 1e-9.
* S2: L_a is orthogonal (norm-preserving). I EXPECT THIS TO FAIL: the sedenion norm is not multiplicative.
* S3: L_a is symplectic for the doubling pairing Ω (e_k with e_{k+8}, the (q, p) of S = O ⊕ O) and for the shell pairing (e_k with e_{k⊕4}, the red/blue pairing of sigma_rb). I do not know; report the defects.
* S4: L_{e8} (multiplication by the doubling unit) satisfies L² = −I (a complex structure) and is symplectic with respect to Ω if it is the canonical J.
