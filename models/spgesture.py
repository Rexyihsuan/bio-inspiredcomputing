import torch.nn as nn
from spikingjelly.activation_based import layer, functional

from .conv_lif import ConvLIFEncoder, direct_encode
from .jaccard import SpikingJaccardAttention
from .lif import make_lif


class SpGesture(nn.Module):
    def __init__(self, in_ch=8, n=32, n_cls=10, T=8, beta=0.5):
        super().__init__()
        self.T = T
        self.encoder = ConvLIFEncoder(in_ch, n, beta)
        c = self.encoder.out_channels
        self.attn = SpikingJaccardAttention(c, beta)
        self.conv3 = layer.Conv1d(c, c, 3, padding=1, bias=False, step_mode="m")
        self.bn3 = layer.BatchNorm1d(c, step_mode="m")
        self.lif3 = make_lif(beta)
        self.pool = layer.AdaptiveAvgPool1d(1, step_mode="m")
        self.readout = layer.Linear(c, n_cls, step_mode="m")

    def forward(self, x, return_feat=False):
        functional.reset_net(self)                  # SNN is stateful, clear it
        s = self.encoder(direct_encode(x, self.T))
        s = self.attn(s)
        s = self.lif3(self.bn3(self.conv3(s)))
        feat = self.pool(s).squeeze(-1)             # [T, B, c]
        vmem = self.readout(feat).mean(0)           # avg over T = logits = "vmem"
        if return_feat:
            return vmem, vmem.detach(), feat.mean(0).detach()
        return vmem
