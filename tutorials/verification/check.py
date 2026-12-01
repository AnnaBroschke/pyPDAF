#!/usr/bin/env python3
"""Check outputs of the 3D-Var tutorials against reference outputs.

Usage: python3 check_3dvar.py RUNDIR REFNAME [LIMIT]

All files in the reference directory ../verification/REFNAME are
compared with the files of the same name in RUNDIR. The check passes
if the maximum absolute difference over all files is below LIMIT
(default 1.e-9) and no file is missing in RUNDIR.

The script only uses the Python standard library.
"""

import os
import sys


def load(fname):
    """Read all numbers from a text file into a flat list"""
    with open(fname) as f:
        return [float(x) for x in f.read().split()]


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    rundir = sys.argv[1]
    refname = sys.argv[2]
    limit = float(sys.argv[3]) if len(sys.argv) > 3 else 1.e-9

    refdir = os.path.join('..', 'verification', refname)
    if not os.path.isdir(refdir):
        print('\033[91mCheck ---> reference directory %s not found  WARNING!\033[0m' % refdir)
        sys.exit(1)

    maxdiff = 0.0
    maxfile = ''
    missing = []
    nfiles = 0

    for fname in sorted(os.listdir(refdir)):
        runfile = os.path.join(rundir, fname)
        if not os.path.exists(runfile):
            missing.append(fname)
            continue

        field_ref = load(os.path.join(refdir, fname))
        field = load(runfile)
        nfiles += 1

        if len(field) != len(field_ref):
            missing.append(fname + ' (size differs)')
            continue

        mdiff = max(abs(a - b) for a, b in zip(field, field_ref))
        if mdiff >= maxdiff:
            maxdiff = mdiff
            maxfile = fname

    if not missing and nfiles > 0 and maxdiff < limit:
        print('\033[92mCheck %10.2e   %s vs %s (%i files, max in %s)  OK\033[0m'
              % (maxdiff, rundir, refname, nfiles, maxfile))
    else:
        print('\033[91mCheck ---> %10.2e   %s vs %s (%i files, max in %s)  WARNING!\033[0m'
              % (maxdiff, rundir, refname, nfiles, maxfile))
        for m in missing:
            print('\033[91m           missing: %s\033[0m' % m)
