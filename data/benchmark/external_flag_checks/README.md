# Exact check of arXiv:2611.00145v1

The source is *Hopf Algebra of Graphs for Operator
Splitting Methods*, [arXiv:2611.00145v1](https://arxiv.org/pdf/2611.00145v1).
The downloaded PDF has SHA-256
`0b9bb46da7bb308a2d31128799be90aee014cfa7e781c41272a7de13c629e594`,
matching the digest prefix in the external benchmark manifest.

In §4.3, p. 11, Theorem 4 states “For a rooted tree $t$,”
$S(t)=(-1)^{|V(t)|}K(t)$ (21), “where $S$ is the antipode of
Schmitt’s Hopf algebra of graphs.” Its proof starts “For a rooted tree
forest, $a(t)=1$.” Equation (10) defines
$K(t)=\sum_{A\subseteq E(t)}(-1)^{|E(t)|-|A|}c_A(t)$, with $c_A$
deleting the edges in $A$. Equation (20) uses $a(G/F)$, the number
of acyclic orientations of the contracted graph, as a coefficient factor.

The script computes the antipode recursively from §4.2's induced-subgraph
coproduct and disjoint-union product, then collects graph isomorphism
classes. Roots are forgotten in that basis, as §4.2 specifies. The single
edge $K_2$ has two ordered proper vertex splits, so its antipode is
$2[I_2]-[K_2]$, where $I_2$ is the edgeless two-vertex graph.
Equation (21) gives $[I_2]-[K_2]$. The script also counts all
acyclic orientations directly and checks a singleton, paths on three and
four vertices, and the four-vertex star.

Run from the repository root with Python 3.

```sh
python3 data/benchmark/external_flag_checks/check_2611_00145v1.py
```

The exact integer results are in [2611.00145v1.txt](2611.00145v1.txt).
