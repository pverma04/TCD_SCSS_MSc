"""Task 4: change one hyperparameter at a time from the final model and train each variant.
Each run saves <run_name>_history.json; runs that already have one are skipped, so the sweep can be restarted."""
import os
import subprocess
import sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# the centre is the final task 3 model: block256_5000 (n_embd 192, n_layer 2, dropout 0.2, lr 3e-4)
variants = [
    ('lr_1e-3',     ['learning_rate=1e-3']),
    ('layers_4',    ['n_layer=4']),
    ('embd_256',    ['n_embd=256']),
    ('dropout_0.4', ['dropout=0.4']),
]

for name, overrides in variants:
    if os.path.exists(f'{name}_history.json'):
        print('skipping', name, '(already done)')
        continue
    print('=== running', name, flush=True)
    # -u: write each line straight away, so progress shows in the terminal and the log
    process = subprocess.Popen([sys.executable, '-u', 'gpt_music.py', f'run_name={name}', *overrides],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    with open(f'{name}_log.txt', 'w') as log:
        for line in process.stdout:
            print(line, end='', flush=True)
            log.write(line)
    if process.wait() != 0:
        sys.exit(f'{name} failed, see {name}_log.txt')
print('sweep finished')