import torch
import torch.nn.functional as F

from .memory import MembranePotentialMemory


def snll(logits, target, smoothing=0.1):
    # label-smoothed NLL against the pseudo-labels
    n = logits.shape[1]
    logp = F.log_softmax(logits, dim=1)
    with torch.no_grad():
        true = torch.full_like(logp, smoothing / (n - 1))
        true.scatter_(1, target.unsqueeze(1), 1.0 - smoothing)
    return -(true * logp).sum(dim=1).mean()


def kl_balance(logits):
    # keep the batch-average prediction close to uniform -> no class collapse
    p = F.softmax(logits, dim=1).mean(dim=0)
    n = logits.shape[1]
    uniform = torch.full_like(p, 1.0 / n)
    return (p * (p.add(1e-8).log() - uniform.log())).sum()


def adapt(model, loader, dataset_size, n_classes, *, epochs=10, lr=1e-3,
          alpha=0.2, delta=0.05, k=5, p=0.1, smoothing=0.1, device="cpu",
          log=print):
    """Source-free adaptation. loader yields (x, y, d, idx); y is never used."""
    model.to(device).train()
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    mem = MembranePotentialMemory(dataset_size, n_classes, delta=delta, k=k, p=p)

    # warm-up: fill the memory with the initial membrane potentials
    with torch.no_grad():
        for x, _, _, idx in loader:
            _, vmem, _ = model(x.to(device), return_feat=True)
            mem.update(idx, vmem)

    for ep in range(epochs):
        run = hit = total = 0.0
        for x, y, _, idx in loader:
            logits, vmem, _ = model(x.to(device), return_feat=True)
            pseudo = mem.pseudo_labels(vmem).to(device)
            loss = (1 - alpha) * snll(logits, pseudo, smoothing) + alpha * kl_balance(logits)

            opt.zero_grad()
            loss.backward()
            opt.step()

            mem.update(idx, vmem)
            run += loss.item() * x.size(0)
            hit += (logits.argmax(1).cpu() == y).sum().item()
            total += y.numel()
        log(f"[adapt] epoch {ep + 1}/{epochs}  loss={run / total:.4f}  "
            f"target-acc(monitor)={hit / total:.4f}")
    return model
