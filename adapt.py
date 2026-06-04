import argparse

import torch
from torch.utils.data import DataLoader, Dataset

from data.synthetic import make_source_target, N_GESTURES, N_CHANNELS
from models.spgesture import SpGesture
from sfda.adapt import adapt
from utils import set_seed, accuracy


class Indexed(Dataset):
    # the memory bank needs each sample's index alongside (x, y, d)
    def __init__(self, base):
        self.base = base

    def __len__(self):
        return len(self.base)

    def __getitem__(self, i):
        x, y, d = self.base[i]
        return x, y, d, i


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", default="runs/source.pt")
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--alpha", type=float, default=0.2)
    ap.add_argument("--delta", type=float, default=0.05)
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--p", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    set_seed(args.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    ckpt = torch.load(args.ckpt, map_location=device)
    a = ckpt["args"]
    model = SpGesture(in_ch=N_CHANNELS, n=a["n"], n_cls=N_GESTURES,
                      T=a["T"], beta=a["beta"]).to(device)
    model.load_state_dict(ckpt["model"])

    _, tgt = make_source_target(seed=args.seed)
    eval_loader = DataLoader(tgt, batch_size=args.batch)
    before = accuracy(model, eval_loader, device)
    print(f"target accuracy BEFORE adaptation: {before:.4f}")

    adapt_loader = DataLoader(Indexed(tgt), batch_size=args.batch, shuffle=True)
    adapt(model, adapt_loader, len(tgt), N_GESTURES, epochs=args.epochs,
          lr=args.lr, alpha=args.alpha, delta=args.delta, k=args.k, p=args.p,
          device=device)

    after = accuracy(model, eval_loader, device)
    print(f"target accuracy AFTER  adaptation: {after:.4f}  "
          f"(delta {after - before:+.4f})")


if __name__ == "__main__":
    main()
