"""Pre-norm decoder blocks in MLX.

Modified from the trainer in openwaldo-lab (experiment 006), which follows the model
in OpenWALDO's waldo (Apache-2.0). See NOTICE.
"""
import mlx.core as mx
import mlx.nn as nn


class Attention(nn.Module):
    def __init__(self, hidden, heads):
        super().__init__()
        self.heads = heads
        self.head_dim = hidden // heads
        self.q_proj = nn.Linear(hidden, hidden, bias=False)
        self.k_proj = nn.Linear(hidden, hidden, bias=False)
        self.v_proj = nn.Linear(hidden, hidden, bias=False)
        self.o_proj = nn.Linear(hidden, hidden, bias=False)
        self.rope = nn.RoPE(self.head_dim, traditional=False, base=10000)

    def __call__(self, value):
        batch, length, _ = value.shape

        def split(projected):
            return projected.reshape(batch, length, self.heads, self.head_dim).transpose(0, 2, 1, 3)

        query = self.rope(split(self.q_proj(value)))
        key = self.rope(split(self.k_proj(value)))
        attended = mx.fast.scaled_dot_product_attention(
            query, key, split(self.v_proj(value)), scale=self.head_dim ** -0.5, mask="causal")
        return self.o_proj(attended.transpose(0, 2, 1, 3).reshape(batch, length, -1))


class FeedForward(nn.Module):
    def __init__(self, hidden, intermediate):
        super().__init__()
        self.gate = nn.Linear(hidden, intermediate, bias=False)
        self.up = nn.Linear(hidden, intermediate, bias=False)
        self.down = nn.Linear(intermediate, hidden, bias=False)

    def __call__(self, value):
        return self.down(nn.silu(self.gate(value)) * self.up(value))


class DecoderBlock(nn.Module):
    def __init__(self, hidden, intermediate, heads, dropout):
        super().__init__()
        self.attention_norm = nn.RMSNorm(hidden, eps=1e-5)
        self.attention = Attention(hidden, heads)
        self.ffn_norm = nn.RMSNorm(hidden, eps=1e-5)
        self.feed_forward = FeedForward(hidden, intermediate)
        self.residual_dropout = nn.Dropout(dropout)

    def __call__(self, value):
        value = value + self.residual_dropout(self.attention(self.attention_norm(value)))
        return value + self.residual_dropout(self.feed_forward(self.ffn_norm(value)))
