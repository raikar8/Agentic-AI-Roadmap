# Decision-Directed Wiener Gains Revisited: A Simple Strong Baseline (TOY PAPER)

*Fictional paper written for this course so the ResearchCrew can be exercised offline. Not a real publication.*

**Authors:** A. Example, B. Sample · **Venue:** Toy Workshop on Speech Enhancement 2026 · **arXiv-style id:** toy.0001
**Code:** `fixtures/official_code/enhance.py`

## Abstract
We revisit single-channel noise reduction with Wiener gains. Smoothing the a-priori SNR with the decision-directed
rule (α = 0.98) gives large SNR improvements over maximum-likelihood estimation and power spectral subtraction on
voiced speech in white noise, at negligible cost.

## 1 Method
STFT with a 512-point Hann window and hop 256 at 16 kHz. The noise PSD λ is estimated from the first 12 frames
(leading silence). With a-posteriori SNR γ = |Y|²/λ:
* **Spectral subtraction:** G = sqrt(max(1 − 1/γ, β²)), floor β = 0.05.
* **Wiener (ML):** ξ = max(γ − 1, 0), G = ξ/(1 + ξ).
* **Wiener (DD):** ξ_t = α·|Ĝ_{t−1}Y_{t−1}|²/λ + (1 − α)·max(γ_t − 1, 0), G = ξ/(1 + ξ), α = 0.98.

## 2 Experiments
Synthetic voiced signals (f0 ≈ 140 Hz, 15 harmonics, syllable-like envelopes), 3 s, with additive white noise at
0, 5 and 10 dB input SNR. Metric: SNR improvement in dB (output SNR − input SNR). Mean over seeds 0, 1, 2.

**Table 1.** SNR improvement (dB) ↑

| Method | 0 dB | 5 dB | 10 dB |
|---|---|---|---|
| Spectral subtraction | 4.15 | 4.05 | 3.96 |
| Wiener (ML) | 5.95 | 5.80 | 6.10 |
| Wiener (DD, α=0.98) | 11.20 | 8.93 | 8.40 |

## 3 Conclusions and limitations
Decision-directed smoothing gives the best SNR improvement at every input SNR. Limitations: synthetic voiced
signals only; stationary white noise; SNR improvement does not measure perceptual quality (PESQ/POLQA) or musical
noise; the noise estimate assumes leading silence. Future work: non-stationary noise, perceptual metrics, and
low-latency variants for hearing devices.
