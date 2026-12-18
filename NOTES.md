# Futoshiki blitz — build notes

Bitmask domains per cell, arc consistency on
the inequality pairs, peer elimination for
placed values, then search branching on the
smallest remaining domain. Unique solutions
and small grids mean propagation does nearly
all the work; the search only settles the
stubborn cells. Parsing is one split of the
whole file into integers, nothing fancier.
Revision: sample puzzle solved and verified.
