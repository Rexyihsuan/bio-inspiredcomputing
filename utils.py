import random

import numpy as np
import torch


def set_seed(seed=0):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


@torch.no_grad()
def accuracy(model, loader, device="cpu"):
    model.eval()
    hit = total = 0
    for x, y, _ in loader:
        x, y = x.to(device), y.to(device)
        hit += (model(x).argmax(1) == y).sum().item()
        total += y.numel()
    return hit / max(total, 1)
