import torch
import torch.nn as nn
from spikingjelly.activation_based import layer

from .lif import make_lif

EPS = 1e-6


def jaccard_attention(q, k, v):
    # For binary spikes the Jaccard matrix is just one matmul + spike counts:
    #   intersection = <q, k>,  union = |q| + |k| - intersection
    T, B, C, L = q.shape
    qf = q.permute(1, 3, 0, 2).reshape(B, L, T * C)
    kf = k.permute(1, 3, 0, 2).reshape(B, L, T * C)

    inter = torch.bmm(qf, kf.transpose(1, 2))
    nq = qf.sum(-1, keepdim=True)
    nk = kf.sum(-1, keepdim=True)
    union = nq + nk.transpose(1, 2) - inter
    attn = inter / (union + EPS)

    vf = v.permute(1, 2, 3, 0).reshape(B, C, L, T)
    out = torch.einsum("bij,bcjt->bcit", attn, vf)
    return out.permute(3, 0, 1, 2).contiguous(), attn


class SpikingJaccardAttention(nn.Module):
    def __init__(self, channels, beta=0.5):
        super().__init__()
        mk = lambda: layer.Conv1d(channels, channels, 1, bias=False, step_mode="m")
        self.q_proj, self.k_proj, self.v_proj = mk(), mk(), mk()
        self.q_lif, self.k_lif, self.v_lif = make_lif(beta), make_lif(beta), make_lif(beta)
        self.proj = mk()
        self.bn = layer.BatchNorm1d(channels, step_mode="m")
        self.out_lif = make_lif(beta)
        self.last_attn = None

    def forward(self, x):
        q = self.q_lif(self.q_proj(x))
        k = self.k_lif(self.k_proj(x))
        v = self.v_lif(self.v_proj(x))
        attended, attn = jaccard_attention(q, k, v)
        self.last_attn = attn.detach()
        y = self.bn(self.proj(attended))
        return self.out_lif(y + x)            # residual spike fusion
