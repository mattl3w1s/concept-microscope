"""The model, training, answering and checkpoints for experiment 301."""
import pathlib
import sys

import mlx.core as mx
import mlx.nn as nn
import mlx.optimizers as optim
from mlx.utils import tree_flatten

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
from blocks import DecoderBlock  # noqa: E402

import tasks  # noqa: E402

HIDDEN, INTERMEDIATE, LAYERS, HEADS, BATCH = 192, 512, 4, 6, 256


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.embedding = nn.Embedding(len(tasks.CHARS), HIDDEN)
        self.layers = [DecoderBlock(HIDDEN, INTERMEDIATE, HEADS, 0.0) for _ in range(LAYERS)]
        self.norm = nn.RMSNorm(HIDDEN, eps=1e-5)

    def __call__(self, ids):
        value = self.embedding(ids)
        for layer in self.layers:
            value = layer(value)
        return self.embedding.as_linear(self.norm(value))


def encode(items):
    """(ids, mask) for [(prompt, answer)]. Only answer characters are scored."""
    ids, mask = [], []
    for prompt, answer in items:
        text = prompt + answer
        pad = tasks.WIDTH - len(text)
        ids.append([tasks.IDS[c] for c in text] + [0] * pad)
        mask.append([0.0] * (len(prompt) - 1) + [1.0] * len(answer) + [0.0] * pad)
    return mx.array(ids, dtype=mx.int32), mx.array(mask, dtype=mx.float32)


class Trainer:
    def __init__(self, seed, rate=1e-3):
        mx.random.seed(seed)
        self.model = Model()
        mx.eval(self.model.parameters())
        self.optimizer = optim.AdamW(learning_rate=rate, weight_decay=0.01)
        self.optimizer.init(self.model.trainable_parameters())
        self.state = [self.model.state, self.optimizer.state]

        def loss(ids, mask):
            logits = self.model(ids[:, :-1])
            each = nn.losses.cross_entropy(logits, ids[:, 1:], reduction="none")
            return (each * mask[:, :tasks.WIDTH - 1]).sum() / mask.sum()

        grad = nn.value_and_grad(self.model, loss)

        def step(ids, mask):
            value, gradients = grad(ids, mask)
            self.optimizer.update(self.model, gradients)
            return value

        self.step = mx.compile(step, inputs=self.state, outputs=self.state)

    def train(self, items):
        """One step on exactly BATCH items."""
        ids, mask = encode(items)
        value = self.step(ids, mask)
        mx.eval(value, self.state)
        return float(value.item())

    def answer(self, prompts, temperature=0.0, batch=1024):
        """The model's answer to each prompt, up to and including "."."""
        out = []
        for offset in range(0, len(prompts), batch):
            chunk = prompts[offset:offset + batch]
            ids = mx.array([[tasks.IDS[c] for c in p] + [0] * (tasks.WIDTH - len(p)) for p in chunk])
            lengths = mx.array([len(p) for p in chunk])
            position = mx.arange(tasks.WIDTH)[None, :]
            for i in range(tasks.MAX_ANSWER):
                at = lengths + i - 1
                logits = self.model(ids)[mx.arange(len(chunk)), at]
                drawn = (mx.argmax(logits, axis=-1) if temperature == 0
                         else mx.random.categorical(logits / temperature))
                ids = mx.where(position == (at + 1)[:, None], drawn[:, None], ids)
                mx.eval(ids)
            for prompt, row in zip(chunk, ids.tolist()):
                text = "".join(tasks.CHARS[i] for i in row[len(prompt):])
                out.append(text[:text.index(".") + 1] if "." in text else text)
        return out

    def save(self, path):
        self.model.save_weights(str(path))

    def load(self, path):
        self.model.load_weights(str(path))
        mx.eval(self.model.parameters())

    def size(self):
        return sum(v.size for _, v in tree_flatten(self.model.parameters()))
