import torch.nn as nn
from spikingjelly.activation_based import layer

from .lif import make_lif


def _conv(cin, cout, k=5):
    return layer.Conv1d(cin, cout, k, padding=k // 2, bias=False, step_mode="m")


def _bn(c):
    return layer.BatchNorm1d(c, step_mode="m")


class ConvLIFEncoder(nn.Module):
    """Two conv+BN+LIF stages that turn the RMS map into spike trains."""

    def __init__(self, in_ch=8, n=32, beta=0.5):
        super().__init__()
        self.conv1, self.bn1, self.lif1 = _conv(in_ch, n), _bn(n), make_lif(beta)
        self.conv2, self.bn2, self.lif2 = _conv(n, 2 * n), _bn(2 * n), make_lif(beta)
        self.out_channels = 2 * n

    def forward(self, x):
        x = self.lif1(self.bn1(self.conv1(x)))
        x = self.lif2(self.bn2(self.conv2(x)))
        return x


def direct_encode(x, T):
    # present the same static input at every timestep: [B,C,L] -> [T,B,C,L]
    return x.unsqueeze(0).repeat(T, 1, 1, 1)
