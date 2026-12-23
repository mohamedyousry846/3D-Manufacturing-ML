# Local experimental input

Use only a workbook you are authorized to analyze. Store it here as `Zahn_26.xlsx`. A sheet represents one specimen. Its name must contain a taper angle in degrees, a positive height in millimetres and a specimen number, such as `2° 4mm P1`. Reusing a number within the same geometry is a duplicate.

Column B starts with `Initial` in B1. Below it, supply finite numeric readings in newtons. Blank cells are ignored. Formulas, errors, booleans, text and empty series are rejected. The loader takes the magnitude before averaging, so −3 and 5 give 4 N. Other columns are excluded.

The paired comparison needs at least three specimens and two distinct geometries. A meaningful study also needs independent replicates. The public example is generated in [specimens.py](../src/specimens.py) and never reads this directory.
