import argparse
import os

import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, random_split

from data.synthetic import make_source_target, N_GESTURES, N_CHANNELS
from models.spgesture import SpGesture
from utils import set_seed, accuracy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--T", type=int, default=8)
    ap.add_argument("--n", type=int, default=32)
    ap.add_argument("--beta", type=float, default=0.5)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="runs/source.pt")
    args = ap.parse_args()

    set_seed(args.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    src, _ = make_source_target(seed=args.seed)
    n_val = max(1, int(0.2 * len(src)))
    g = torch.Generator().manual_seed(args.seed)
    train_set, val_set = random_split(src, [len(src) - n_val, n_val], generator=g)
    train_loader = DataLoader(train_set, batch_size=args.batch, shuffle=True)
    val_loader = DataLoader(val_set, batch_size=args.batch)

    model = SpGesture(in_ch=N_CHANNELS, n=args.n, n_cls=N_GESTURES,
                      T=args.T, beta=args.beta).to(device)
    opt = torch.optim.Adam(model.parameters(), lr=args.lr)

    best = prev = 0.0
    stall = 0
    for ep in range(args.epochs):
        model.train()
        run = hit = total = 0.0
        for x, y, _ in train_loader:
            x, y = x.to(device), y.to(device)
            logits = model(x)
            loss = F.cross_entropy(logits, y)
            opt.zero_grad()
            loss.backward()
            opt.step()
            run += loss.item() * x.size(0)
            hit += (logits.argmax(1) == y).sum().item()
            total += y.numel()

        tr_acc = hit / total
        va_acc = accuracy(model, val_loader, device)
        print(f"epoch {ep + 1}/{args.epochs}  loss={run / total:.4f}  "
              f"train-acc={tr_acc:.4f}  val-acc={va_acc:.4f}")

        if va_acc >= best:
            best = va_acc
            os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
            torch.save({"model": model.state_dict(), "args": vars(args)}, args.out)

        # paper's rule: stop once train-acc barely moves for 5 epochs
        if tr_acc - prev < 0.002:
            stall += 1
            if stall >= 5:
                print(f"converged (train-acc plateau) at epoch {ep + 1}")
                break
        else:
            stall = 0
        prev = tr_acc

    print(f"best val-acc={best:.4f}  checkpoint -> {args.out}")


if __name__ == "__main__":
    main()
