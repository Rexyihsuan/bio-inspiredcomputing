"""Quick end-to-end smoke test. Run: python -m tests.smoke"""
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset

from data.synthetic import SyntheticEMG, make_source_target, N_GESTURES, N_CHANNELS
from models.spgesture import SpGesture
from models.jaccard import jaccard_attention
from sfda.adapt import adapt
from utils import set_seed, accuracy


def test_jaccard_identity():
    T, B, C, L = 4, 2, 3, 5
    q = (torch.rand(T, B, C, L) > 0.5).float()
    _, attn = jaccard_attention(q, q, q)
    diag = attn[:, range(L), range(L)]
    assert torch.all((diag >= 0) & (diag <= 1)), "Jaccard must be in [0,1]"
    has_spike = q.permute(1, 3, 0, 2).reshape(B, L, T * C).sum(-1) > 0
    assert torch.allclose(diag[has_spike], torch.ones_like(diag[has_spike]), atol=1e-5)
    print("[ok] jaccard_attention: self-similarity = 1, range [0,1]")


def test_forward_shapes():
    ds = SyntheticEMG(postures=[0], n_per_class=2, seed=0)
    x, y, d = ds[0]
    model = SpGesture(in_ch=N_CHANNELS, n=8, n_cls=N_GESTURES, T=4)
    logits = model(x.unsqueeze(0))
    assert logits.shape == (1, N_GESTURES), logits.shape
    _, vmem, feat = model(x.unsqueeze(0), return_feat=True)
    assert vmem.shape == (1, N_GESTURES) and feat.dim() == 2
    print(f"[ok] forward shapes: logits {tuple(logits.shape)}, "
          f"feat {tuple(feat.shape)}, seq_len={ds.seq_len}")


def test_overfit_tiny():
    set_seed(0)
    ds = SyntheticEMG(postures=[0], n_per_class=6, seed=0)
    loader = DataLoader(ds, batch_size=16, shuffle=True)
    model = SpGesture(in_ch=N_CHANNELS, n=16, n_cls=N_GESTURES, T=6)
    opt = torch.optim.Adam(model.parameters(), lr=2e-3)
    first = last = None
    for ep in range(8):
        tot = n = 0.0
        for x, y, _ in loader:
            loss = F.cross_entropy(model(x), y)
            opt.zero_grad(); loss.backward(); opt.step()
            tot += loss.item() * x.size(0); n += x.size(0)
        last = tot / n
        if first is None:
            first = last
    acc = accuracy(model, loader)
    print(f"[ok] overfit tiny: loss {first:.3f} -> {last:.3f}, train-acc {acc:.3f}")
    assert last < first, "loss did not decrease"


def test_sfda_runs():
    set_seed(0)
    _, tgt = make_source_target(seed=0)

    class Indexed(Dataset):
        def __init__(self, b): self.b = b
        def __len__(self): return len(self.b)
        def __getitem__(self, i):
            x, y, d = self.b[i]
            return x, y, d, i

    model = SpGesture(in_ch=N_CHANNELS, n=8, n_cls=N_GESTURES, T=4)
    loader = DataLoader(Indexed(tgt), batch_size=16, shuffle=True)
    adapt(model, loader, len(tgt), N_GESTURES, epochs=2, lr=1e-3, log=lambda *a: None)
    print("[ok] sfda adapt loop ran (memory list + kNN pseudo-labels + SNLL/KL)")


if __name__ == "__main__":
    test_jaccard_identity()
    test_forward_shapes()
    test_overfit_tiny()
    test_sfda_runs()
    print("\nALL SMOKE TESTS PASSED")
