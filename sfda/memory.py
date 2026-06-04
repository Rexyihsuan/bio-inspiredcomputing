import numpy as np
import torch
import torch.nn.functional as F


class MembranePotentialMemory:
    """Stores per-sample membrane potentials and hands back kNN pseudo-labels."""

    def __init__(self, n_items, dim, delta=0.05, k=5, p=0.1, seed=0):
        self.bank = torch.zeros(n_items, dim)
        self.delta = delta
        self.k = k
        self.p = p
        self.rng = np.random.default_rng(seed)
        self.filled = torch.zeros(n_items, dtype=torch.bool)

    @torch.no_grad()
    def update(self, idx, mem):
        # store V = S + delta * N(0,1) so neighbours don't lock onto one point
        self.bank[idx] = (mem + self.delta * torch.randn_like(mem)).cpu()
        self.filled[idx] = True

    @torch.no_grad()
    def pseudo_labels(self, mem):
        bank = self.bank[self.filled]
        if bank.numel() == 0:
            return mem.argmax(1).cpu()

        labels = bank.argmax(1)
        sims = F.normalize(mem.cpu(), dim=1) @ F.normalize(bank, dim=1).t()
        k = min(self.k, bank.shape[0])
        neigh = labels[sims.topk(k, dim=1).indices]

        out = torch.empty(mem.shape[0], dtype=torch.long)
        for i in range(mem.shape[0]):
            votes = neigh[i].numpy()
            if self.rng.random() < self.p:
                out[i] = int(self.rng.choice(votes))            # random neighbour
            else:
                vals, counts = np.unique(votes, return_counts=True)
                out[i] = int(vals[counts.argmax()])             # majority vote
        return out
