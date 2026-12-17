# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun competition](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![make.fun rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/vickyair1/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![make.fun reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/vickyair1/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun bounty
[Futoshiki Blitz: Fastest Inequality Grid Solver](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989).

`main.py` (Python 3, standard library only) reads the batch from the
single file in `/input` and writes the solved grids to `/output/<id>.out`.
Each cell's possible values are a bitmask; a work queue propagates
singleton peer removal and inequality bound trimming, hidden singles
are found with once/twice unit masks over dirty units only, and search
branches on the minimum-remaining-values cell (inequality degree as
tie-break), trying values high-to-low.
