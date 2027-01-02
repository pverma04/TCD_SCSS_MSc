"""Task 4: table of every sweep run and the effect of each hyperparameter."""
import json
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

runs = ['block256_5000', 'lr_1e-3', 'layers_4', 'embd_128', 'embd_256', 'dropout_0.0', 'dropout_0.4']
groups = {'learning rate': ['lr_1e-3'], 'n_layer': ['layers_4'],
          'n_embd': ['embd_128', 'embd_256'], 'dropout': ['dropout_0.0', 'dropout_0.4']}

results = {}
for r in runs:
    if os.path.exists(f'{r}_history.json'):
        with open(f'{r}_history.json') as f:
            results[r] = json.load(f)

print(f"{'run':15s} {'params':>8s} {'val loss':>9s} {'acc':>7s} {'final train':>12s} {'gap':>7s} {'int.dist':>9s} {'in-key':>7s} {'copy':>7s}")
for r, h in results.items():
    gap = h['val_loss'][-1] - h['train_loss'][-1]
    print(f"{r:15s} {h['parameters']/1e6:7.3f}M {h['val_song_loss']:9.4f} {h['val_song_accuracy']:7.4f} "
          f"{h['train_loss'][-1]:12.4f} {gap:7.4f} {h['interval_distance']:9.4f} {h['in_key_share']:7.4f} {h['copy_rate']:7.4f}")

if 'block256_5000' in results:
    centre = results['block256_5000']['val_song_loss']
    print('\nbiggest change in val loss from the centre, per hyperparameter:')
    for g, rs in groups.items():
        changes = [results[r]['val_song_loss'] - centre for r in rs if r in results]
        if changes:
            print(f"  {g:14s} {max(changes, key=abs):+.4f}")
