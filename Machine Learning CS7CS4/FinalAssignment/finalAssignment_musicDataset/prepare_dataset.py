import os
import random
import re
os.chdir(os.path.dirname(os.path.abspath(__file__)))

NOTES = 'CcDdEFfGgAaB'  # the 12 semitones in order

def collapse_rests(melody):
    return re.sub('R+', 'R', melody)

def transpose(melody, shift):
    return ''.join(NOTES[(NOTES.index(t) + shift) % 12] if t in NOTES else t for t in melody)

with open('inputMelodies.txt', 'r', encoding='utf-8') as f:
    songs = [collapse_rests(line.replace(' ', '').strip()) for line in f]

random.seed(1337)
order = list(range(len(songs)))
random.shuffle(order)
n_train, n_val = int(0.8 * len(songs)), int(0.1 * len(songs))
split = {'train': order[:n_train],
         'val': order[n_train:n_train + n_val],
         'test': order[n_train + n_val:]}

for name, song_ids in split.items():
    shifts = range(12) if name == 'train' else [0]
    melodies = [transpose(songs[i], s) for s in shifts for i in song_ids]
    with open(f'melodies_{name}.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(melodies) + '\n')
    print(f"{name}: {len(song_ids)} songs, {len(melodies)} melodies, {sum(map(len, melodies))} tokens")

train_set = {transpose(songs[i], s) for i in split['train'] for s in range(12)}
leaks = sum(songs[i] in train_set for i in split['val'] + split['test'])
print("val/test songs also in training (any key):", leaks)