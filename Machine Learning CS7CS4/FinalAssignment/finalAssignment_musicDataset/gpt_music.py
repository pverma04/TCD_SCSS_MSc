import json
import math
import os
import sys
import torch
import torch.nn as nn
from torch.nn import functional as F
from metrics import NOTES, load, interval_distance, in_key_share, copy_rate
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# hyperparameters
# Task 3 runs (val loss on whole songs after 5000 iterations):
#   baseline_5000: batch_size 64, block_size 64          -> 1.3766
#   block256_5000: batch_size 16, block_size 256         -> 1.0854 (kept)
#   intervals (2000 iterations, block 64): use_intervals -> worse than baseline, not kept
run_name = 'block256_5000'
use_intervals = False   # interval embedding from task 3 (tested, not kept)
batch_size = 16         # 16 x 256 = 4096 tokens per step, same as 64 x 64
block_size = 256        # covers 98% of repeated passages within a song
max_iters = 5000
eval_interval = 200
learning_rate = 3e-4
device = 'cuda' if torch.cuda.is_available() else ('mps' if torch.backends.mps.is_available() else 'cpu')
eval_iters = 50
n_embd = 192
n_head = 4
n_layer = 2
dropout = 0.2
# override any setting above from the command line, e.g. python3 gpt_music.py n_layer=4 run_name=layers4
for arg in sys.argv[1:]:
    key, value = arg.split('=')
    globals()[key] = type(globals()[key])(value)
print(f"run {run_name}: n_embd {n_embd}, n_layer {n_layer}, n_head {n_head}, dropout {dropout}, "
      f"learning_rate {learning_rate}, block_size {block_size}, batch_size {batch_size}, max_iters {max_iters}")
# ------------

torch.manual_seed(1337)

# melodies are joined with newlines, so '\n' marks where one ends and the next begins
train_songs, val_songs = load('train'), load('val')
train_text = '\n' + '\n'.join(train_songs) + '\n'
val_text = '\n' + '\n'.join(val_songs) + '\n'
chars = sorted(set(train_text))
vocab_size = len(chars)
# create a mapping from characters to integers
stoi = { ch:i for i,ch in enumerate(chars) }
itos = { i:ch for i,ch in enumerate(chars) }
encode = lambda s: [stoi[c] for c in s] # encoder: take a string, output a list of integers
decode = lambda l: ''.join([itos[i] for i in l]) # decoder: take a list of integers, output a string

# the split was already made by song in prepare_dataset.py
train_data = torch.tensor(encode(train_text), dtype=torch.long)
val_data = torch.tensor(encode(val_text), dtype=torch.long)

# data loading
def get_batch(split):
    # generate a small batch of data of inputs x and targets y
    data = train_data if split == 'train' else val_data
    ix = torch.randint(len(data) - block_size, (batch_size,))
    x = torch.stack([data[i:i+block_size] for i in ix])
    y = torch.stack([data[i+1:i+block_size+1] for i in ix])
    x, y = x.to(device), y.to(device)
    return x, y

@torch.no_grad()
def estimate_loss():
    out = {}
    model.eval()
    for split in ['train', 'val']:
        losses = torch.zeros(eval_iters)
        for k in range(eval_iters):
            X, Y = get_batch(split)
            logits, loss = model(X, Y)
            losses[k] = loss.item()
        out[split] = losses.mean()
    model.train()
    return out

class Head(nn.Module):
    """ one head of self-attention """

    def __init__(self, head_size):
        super().__init__()
        self.key = nn.Linear(n_embd, head_size, bias=False)
        self.query = nn.Linear(n_embd, head_size, bias=False)
        self.value = nn.Linear(n_embd, head_size, bias=False)
        self.register_buffer('tril', torch.tril(torch.ones(block_size, block_size)))

        self.dropout = nn.Dropout(dropout)

    def forward(self, x):
        # input of size (batch, time-step, channels)
        # output of size (batch, time-step, head size)
        B,T,C = x.shape
        k = self.key(x)   # (B,T,hs)
        q = self.query(x) # (B,T,hs)
        # compute attention scores ("affinities")
        wei = q @ k.transpose(-2,-1) * k.shape[-1]**-0.5 # (B, T, hs) @ (B, hs, T) -> (B, T, T)
        wei = wei.masked_fill(self.tril[:T, :T] == 0, float('-inf')) # (B, T, T)
        wei = F.softmax(wei, dim=-1) # (B, T, T)
        wei = self.dropout(wei)
        # perform the weighted aggregation of the values
        v = self.value(x) # (B,T,hs)
        out = wei @ v # (B, T, T) @ (B, T, hs) -> (B, T, hs)
        return out

class MultiHeadAttention(nn.Module):
    """ multiple heads of self-attention in parallel """

    def __init__(self, num_heads, head_size):
        super().__init__()
        self.heads = nn.ModuleList([Head(head_size) for _ in range(num_heads)])
        self.proj = nn.Linear(head_size * num_heads, n_embd)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x):
        out = torch.cat([h(x) for h in self.heads], dim=-1)
        out = self.dropout(self.proj(out))
        return out

class FeedFoward(nn.Module):
    """ a simple linear layer followed by a non-linearity """

    def __init__(self, n_embd):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_embd, 4 * n_embd),
            nn.ReLU(),
            nn.Linear(4 * n_embd, n_embd),
            nn.Dropout(dropout),
        )

    def forward(self, x):
        return self.net(x)

class Block(nn.Module):
    """ Transformer block: communication followed by computation """

    def __init__(self, n_embd, n_head):
        # n_embd: embedding dimension, n_head: the number of heads we'd like
        super().__init__()
        head_size = n_embd // n_head
        self.sa = MultiHeadAttention(n_head, head_size)
        self.ffwd = FeedFoward(n_embd)
        self.ln1 = nn.LayerNorm(n_embd)
        self.ln2 = nn.LayerNorm(n_embd)

    def forward(self, x):
        x = x + self.sa(self.ln1(x))
        x = x + self.ffwd(self.ln2(x))
        return x

class GPTLanguageModel(nn.Module):

    def __init__(self):
        super().__init__()
        # each token directly reads off the logits for the next token from a lookup table
        self.token_embedding_table = nn.Embedding(vocab_size, n_embd)
        self.position_embedding_table = nn.Embedding(block_size, n_embd)
        if use_intervals:
            # interval from the previous note (rests skipped): 0-11 semitones, or 12 for "no interval"
            self.interval_embedding_table = nn.Embedding(13, n_embd)
            pitch_of = [NOTES.index(ch) if ch in NOTES else (-2 if ch == '\n' else -1) for ch in chars]
            self.register_buffer('pitch_of', torch.tensor(pitch_of))
        self.blocks = nn.Sequential(*[Block(n_embd, n_head=n_head) for _ in range(n_layer)])
        self.ln_f = nn.LayerNorm(n_embd) # final layer norm
        self.lm_head = nn.Linear(n_embd, vocab_size)

        # better init, not covered in the original GPT video, but important, will cover in followup video
        self.apply(self._init_weights)

    def _init_weights(self, module):
        if isinstance(module, nn.Linear):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if module.bias is not None:
                torch.nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            torch.nn.init.normal_(module.weight, mean=0.0, std=0.02)

    def interval_ids(self, idx):
        T = idx.shape[1]
        pitch = self.pitch_of[idx] # (B,T): 0-11 for notes, -1 for rests, -2 for newline
        is_note = pitch >= 0
        # position of the last note OR newline before each position, so intervals never cross into a new melody
        marker_pos = torch.where(pitch != -1, torch.arange(T, device=idx.device), -1) # (B,T)
        earlier = torch.ones(T, T, dtype=torch.bool, device=idx.device).tril(-1)
        prev_pos = torch.where(earlier, marker_pos.unsqueeze(1), -1).amax(-1) # (B,T)
        prev_pitch = torch.where(prev_pos >= 0, pitch.gather(1, prev_pos.clamp(min=0)), -1)
        return torch.where(is_note & (prev_pitch >= 0), (pitch - prev_pitch) % 12, 12)

    def forward(self, idx, targets=None):
        B, T = idx.shape

        # idx and targets are both (B,T) tensor of integers
        tok_emb = self.token_embedding_table(idx) # (B,T,C)
        pos_emb = self.position_embedding_table(torch.arange(T, device=device)) # (T,C)
        x = tok_emb + pos_emb # (B,T,C)
        if use_intervals:
            x = x + self.interval_embedding_table(self.interval_ids(idx)) # (B,T,C)
        x = self.blocks(x) # (B,T,C)
        x = self.ln_f(x) # (B,T,C)
        logits = self.lm_head(x) # (B,T,vocab_size)

        if targets is None:
            loss = None
        else:
            B, T, C = logits.shape
            logits = logits.view(B*T, C)
            targets = targets.view(B*T)
            loss = F.cross_entropy(logits, targets)

        return logits, loss

    def generate(self, idx, max_new_tokens):
        # idx is (B, T) array of indices in the current context
        for _ in range(max_new_tokens):
            # crop idx to the last block_size tokens
            idx_cond = idx[:, -block_size:]
            # get the predictions
            logits, loss = self(idx_cond)
            # focus only on the last time step
            logits = logits[:, -1, :] # becomes (B, C)
            # apply softmax to get probabilities
            probs = F.softmax(logits, dim=-1) # (B, C)
            # sample from the distribution
            idx_next = torch.multinomial(probs, num_samples=1) # (B, 1)
            # append sampled index to the running sequence
            idx = torch.cat((idx, idx_next), dim=1) # (B, T+1)
        return idx

model = GPTLanguageModel()
m = model.to(device)
# print the number of parameters in the model
print(sum(p.numel() for p in m.parameters())/1e6, 'M parameters')

# create a PyTorch optimizer
optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate)
history = {'step': [], 'train_loss': [], 'val_loss': []}

for iter in range(max_iters):

    # every once in a while evaluate the loss on train and val sets
    if iter % eval_interval == 0 or iter == max_iters - 1:
        losses = estimate_loss()
        print(f"step {iter}: train loss {losses['train']:.4f}, val loss {losses['val']:.4f}")
        history['step'].append(iter)
        history['train_loss'].append(losses['train'].item())
        history['val_loss'].append(losses['val'].item())

    # sample a batch of data
    xb, yb = get_batch('train')

    # evaluate the loss
    logits, loss = model(xb, yb)
    optimizer.zero_grad(set_to_none=True)
    loss.backward()
    optimizer.step()

torch.save(model.state_dict(), f'{run_name}_weights.pth')

#-----EVALUATION-----
@torch.no_grad()
def evaluate_songs(songs):
    """Loss and accuracy over every token of every song, each with at least block_size/2 context."""
    model.eval()
    loss_sum, correct, total = 0, 0, 0
    half = block_size // 2
    for song in songs:
        ids = torch.tensor(encode('\n' + song + '\n'), device=device)
        for start in range(0, max(1, len(ids) - 1 - half), half):
            x = ids[start:start + block_size]
            y = ids[start + 1:start + block_size + 1]
            logits, _ = model(x[:len(y)].unsqueeze(0))
            skip = 0 if start == 0 else half  # already scored in the previous window
            logits, y = logits[0, skip:], y[skip:]
            loss_sum += F.cross_entropy(logits, y, reduction='sum').item()
            correct += (logits.argmax(-1) == y).sum().item()
            total += len(y)
    return loss_sum / total, correct / total, total

loss, acc, total = evaluate_songs(val_songs)
print(f"val songs ({total} tokens): loss {loss:.4f}, perplexity {math.exp(loss):.2f}, accuracy {acc:.4f}")

# generate 200 melodies, each ending at its first newline
model.eval()
start = torch.full((200, 1), stoi['\n'], dtype=torch.long, device=device)
samples = [decode(row[1:].tolist()).split('\n')[0] for row in model.generate(start, max_new_tokens=400)]
originals = train_songs[:292]
print(f"generated: interval distance {interval_distance(samples, originals):.4f}, "
      f"in-key share {in_key_share(samples):.4f}, copy rate {copy_rate(samples, originals):.4f}")
for sample in samples[:3]:
    print(sample[:100])

# save everything needed for the report's tables and figures
history.update(run_name=run_name, parameters=sum(p.numel() for p in model.parameters()),
               val_song_loss=loss, val_song_accuracy=acc,
               interval_distance=interval_distance(samples, originals),
               in_key_share=in_key_share(samples), copy_rate=copy_rate(samples, originals),
               samples=samples[:10])
with open(f'{run_name}_history.json', 'w') as f:
    json.dump(history, f, indent=1)
