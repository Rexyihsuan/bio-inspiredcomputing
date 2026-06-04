# SpGesture (Reproduction)

Unofficial PyTorch reproduction of:

> **SpGesture: Source-Free Domain-adaptive sEMG-based Gesture Recognition with
> Jaccard Attentive Spiking Neural Network** (NeurIPS 2024)
> Weiyu Guo, Ying Sun, Yijie Xu, Ziyue Qiao, Yongkui Yang, Hui Xiong
> arXiv:2405.14398

The authors' code was never released and their collected dataset is private, so
this is a clean-room implementation built from the paper's described method. It
runs on **synthetic sEMG data** out of the box so the full pipeline is verifiable
end-to-end without any download.

## What is implemented

1. **Synthetic sEMG dataset** — 8 channels, 10 gestures, 3 forearm postures used
   as 3 domains. RMS feature extraction (100 ms window) as in the paper.
2. **ConvLIF spike encoder / feature extractor** — Conv1d layers with `N` then
   `2N` channels, each followed by Leaky Integrate-and-Fire (LIF) neurons
   (SpikingJelly, multi-step, SuperSpike-style surrogate gradient).
3. **Spiking Jaccard Attention** — replaces dot-product attention with Jaccard
   similarity over spike trains: `J(x,y) = Σ min(x,y) / (Σ max(x,y) + ε)`.
4. **LIF classifier** + membrane-potential recording head.
5. **Source-Free Domain Adaptation** — membrane-potential memory list
   (`V = S + δ·N(0,1)`), k-NN pseudo-labels (mode w.p. `1-p`, random w.p. `p`),
   loss `L = (1-α)·SNLL + α·KL(p̄ ‖ uniform)`. No source data needed at adapt time.

## Layout

```
spgesture/
  requirements.txt
  data/synthetic.py        synthetic sEMG generator + RMS + Dataset
  models/lif.py            LIF node factory / config
  models/conv_lif.py       ConvLIF encoder + feature extractor
  models/jaccard.py        Spiking Jaccard Attention
  models/spgesture.py      full model (encoder + attention + classifier)
  sfda/memory.py           membrane-potential memory list + k-NN pseudo-labels
  sfda/adapt.py            source-free adaptation loop (SNLL + KL)
  train.py                 train on source domain (postures P1+P2)
  adapt.py                 source-free adapt to target domain (P3)
  utils.py                 seeding, metrics, helpers
```

## Usage

```bash
pip install -r requirements.txt

# 1) train on the source domains, save checkpoint
python train.py --epochs 20 --out runs/source.pt

# 2) source-free adapt to the target domain (no source data, no target labels)
python adapt.py --ckpt runs/source.pt --epochs 10
```

A fast smoke test of every component:

```bash
python -m tests.smoke
```

## Observed result (synthetic data)

Source training converges to ~100% within-domain. On the shifted target posture
the source model drops, and source-free adaptation recovers it:

```
target accuracy BEFORE adaptation: 0.6475
target accuracy AFTER  adaptation: 1.0000   (delta +0.3525)
```

The numbers are a property of the synthetic shift, not the paper's 89% (private
data); the point is that the implemented SFDA mechanism produces the expected
recovery with no source data and no target labels.

## Notes / deviations

* Hyperparameters are exposed as CLI flags. Defaults that make the SNN actually
  fire under direct input coding: LIF `beta=0.5`, `v_threshold=0.5`, `T=8`,
  `N=32`; SFDA `alpha=0.2`, `delta=0.05`, `k=5`, `p=0.1`. They are **not** tuned
  to match the paper's 89% number, which was on private data.
* The synthetic generator injects a per-posture distribution shift so the
  domain-adaptation gain is observable.
