# Local experimental input

The synthetic demo needs no workbook. For an authorised local analysis, save `Zahn_26.xlsx` here and keep it out of version control.

Each sheet represents one physical specimen. Its name must contain a taper angle in degrees, a positive height in millimetres and a specimen number, such as `2° 4mm P1`. Reusing a number within the same geometry is a duplicate.

Column B starts with `Initial` in B1. Below it, supply finite numeric readings in newtons. Blank cells are ignored. Formulas, errors, booleans, text and empty series are rejected. For readings of −3 N and 5 N, the loader averages the magnitudes, (3 + 5) / 2 = 4 N. Averaging the signed values first would give 1 N. Only column B supplies measurements.

The paired comparison needs at least three specimens and two distinct geometries. Those are minimum input checks. If a design has only one specimen, leaving that specimen out also removes its design. Check replication before interpreting the two scores. The public example is generated in [specimens.py](../src/specimens.py) and never reads this directory.
