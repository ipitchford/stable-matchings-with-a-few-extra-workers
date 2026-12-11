"""Replay every finite check accompanying the paper and compare with the archived outputs.

Usage:  python3 -B run_all.py            (quick: everything except the large simulations)
        python3 -B run_all.py --full     (also regenerates the six simulation files
                                          and the n=4 pair-class run)

Needs Python 3.10+ and a C compiler (cc). Temporary files go to a fresh temporary
directory that is removed at the end. Exit status is non-zero on any mismatch.
None of these checks proves an asymptotic statement; they test finite identities,
counting conventions and the exact small-market values quoted in the paper."""
import hashlib, json, math, subprocess, sys, tempfile, shutil
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = [sys.executable, '-B']
failures = []

def report(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (': ' + detail if detail else ''), flush=True)
    if not ok:
        failures.append(name)

def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, check=True, stdout=subprocess.PIPE, text=True).stdout

def main(full):
    tmp = Path(tempfile.mkdtemp(prefix='matching-replay-'))
    try:
        # 1. Exhaustive enumeration in C.
        ex = HERE / 'exact'
        for prog in ('enum_exact', 'simulate'):
            subprocess.run(['cc', '-O2', '-o', str(tmp / prog), str(ex / (prog + '.c')), '-lm'], check=True)
        for n, d in [(2, 0), (2, 1), (2, 2), (2, 3), (3, 0), (3, 1), (3, 2)]:
            out = run([str(tmp / 'enum_exact'), str(n), str(d)], tmp)
            want = json.loads((ex / f'enum_{n}_{d}.json').read_text())
            got = json.loads(out)
            report(f'enum_exact n={n} d={d}', got == want and got['violations'] == 0)
        # 2. Simulator agrees with the exact n=3, d=1 mean (sampling check, 5 standard errors).
        out = run([str(tmp / 'simulate'), '3', '1', '200000', '1'], tmp)
        S = [int(line.split()[0]) for line in out.splitlines()]
        mu = sum(S) / len(S); se = math.sqrt(sum((s - mu) ** 2 for s in S) / len(S) / len(S))
        exact = float(Fraction(4277, 3888))
        report('simulate n=3 d=1 mean vs exact', abs(mu - exact) < 5 * se, f'{mu:.5f} vs {exact:.5f}')
        if full:
            for n, d, k in [(200, 1, 20000), (1000, 1, 5000), (4000, 1, 1500),
                            (1000, 31, 5000), (4000, 63, 1500), (4000, 400, 1500)]:
                out = run([str(tmp / 'simulate'), str(n), str(d), str(k), str(n + d)], tmp)
                report(f'simulate n={n} d={d} reproduces archived file',
                       out == (ex / 'mc' / f'big_{n}_{d}.txt').read_text())
            out = run(PY + [str(ex / 'n4_classes.py')], tmp)
            report('n4_classes.py reproduces mc_n4_d1_classes.json',
                   out == (ex / 'mc_n4_d1_classes.json').read_text())
        print(run(PY + [str(ex / 'summarise_mc.py')], tmp), end='')
        out = subprocess.run(PY + [str(ex / 'example_three_firms.py')], cwd=tmp, stdout=subprocess.PIPE, text=True)
        report('three-firm example', out.returncode == 0)
        # 3. Structural and pair-class checks (compares parsed JSON with archived JSON).
        st = HERE / 'structure'
        out = subprocess.run(PY + [str(st / 'replay.py')], cwd=st, stdout=subprocess.PIPE, text=True)
        print(out.stdout, end='')
        report('structure/replay.py', out.returncode == 0)
        # 4. Tuple, comparator and feedback checks (byte comparison with archived output).
        tu = HERE / 'tuples'
        for script, archived in [('audit.py', 'audit.json'), ('path_counts.py', 'path_counts.json'),
                                 ('verify_tuple_integral.py', 'tuple.log'),
                                 ('check_feedback.py', 'feedback.log'),
                                 ('verify_comparators.py', 'comparators.log')]:
            out = run(PY + [str(tu / script)], tu)
            report('tuples/' + script, out == (tu / archived).read_text())
        # 5. Figure data.
        fig = tmp / 'figure'; fig.mkdir()
        shutil.copy(HERE / 'figure' / 'transition.py', fig)
        run(PY + [str(fig / 'transition.py')], fig)
        report('figure/transition.csv', (fig / 'transition.csv').read_bytes() ==
               (HERE / 'figure' / 'transition.csv').read_bytes())
    finally:
        shutil.rmtree(tmp)
    print('ALL PASS' if not failures else 'FAILURES: ' + ', '.join(failures))
    return 1 if failures else 0

if __name__ == '__main__':
    sys.exit(main('--full' in sys.argv[1:]))
