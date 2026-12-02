#!/usr/bin/env python3
"""Build the blinded N=30 three-stratum mechanistic ablation benchmark (Issue #1).

Strata (10 items each):
  - FALSE_STATEMENT: 10 real false claims from the collaborative arXiv corpus (preserved from N=20).
  - VALID_SOUND_PROOF: 10 matched valid theorems with sound proofs (preserved from N=20).
  - VALID_STATEMENT_BUGGY_PROOF: 10 true theorems paired with subtle fatal intermediate proof gaps.

All 30 items are deterministically shuffled (seed 20261129) into blinded files m30_01..m30_30.txt
containing ONLY the Proposition and Proof sketch (zero stratum labels or source identifiers).
"""
from __future__ import annotations

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AB20_PATH = ROOT / "data/benchmark/ablation20_ground_truth.json"
OUT_GT = ROOT / "data/benchmark/ablation30_ground_truth.json"
BLIND_DIR = ROOT / "data/benchmark/ablation30_blinded"

BUGGY_PROOF_ITEMS = [
    {
        "orig_id": "gap_01_composite_odd_involution",
        "source_arxiv": "2610.29608v1",
        "domain": "number_theory",
        "stratum": "VALID_STATEMENT_BUGGY_PROOF",
        "ground_truth": "FLAWED",
        "statement_truth": "TRUE",
        "proof_sound": "FALSE",
        "ground_truth_defect": (
            "Proof claims every non-identity unit a with a^2 = 1 (mod m) for odd m >= 3 satisfies a = -1 (mod m) "
            "and pairs x with m - x. False for composite odd m = 15: a = 4 satisfies 4^2 = 16 = 1 (mod 15) and "
            "4 != 1 (mod 15), yet 4 != 14 = -1 (mod 15), and subgroup {1, 4} has sum 5 != 15."
        ),
        "statement": (
            "Proposition (Residue sum of a unit subgroup containing -1). Let m >= 3 be an odd integer, and let "
            "H <= (Z/mZ)^* be a subgroup containing -1 mod m. Let S_m(H) denote the sum of the least positive "
            "residues in {1, ..., m - 1} of the elements of H. Then S_m(H) = m * |H| / 2."
        ),
        "proof_sketch": (
            "Proof. Since -1 lies in H and m is odd, -1 != 1 (mod m), so |H| is even and H contains a unit a != 1 "
            "satisfying a^2 = 1 (mod m). For any odd integer m >= 3, every unit a in (Z/mZ)^* satisfying a^2 = 1 (mod m) "
            "and a != 1 (mod m) must satisfy a = -1 (mod m), so multiplication by any non-identity involution pairs "
            "every residue x in H with m - x. Grouping the |H|/2 disjoint pairs {x, m - x} yields S_m(H) = m * |H| / 2."
        ),
    },
    {
        "orig_id": "gap_02_regular_2n_bipartite",
        "source_arxiv": "2609.25128v4",
        "domain": "graph_theory",
        "stratum": "VALID_STATEMENT_BUGGY_PROOF",
        "ground_truth": "FLAWED",
        "statement_truth": "TRUE",
        "proof_sound": "FALSE",
        "ground_truth_defect": (
            "Proof claims every connected n-regular graph on 2^n vertices is bipartite. False at n = 3 (8 vertices): "
            "joining two copies of K_4 - e by two matching edges yields a connected 3-regular graph on 8 vertices "
            "containing a triangle (0, 1, 2), hence non-bipartite."
        ),
        "statement": (
            "Proposition (Lower bound on hypercube sub-quorum coloring number). Let Q_n be the n-dimensional "
            "hypercube graph on 2^n vertices for n >= 2. Under the sub-quorum coloring rule (every colored vertex v "
            "has at least half of the colored vertices in its closed neighborhood N[v] sharing v's color), the maximum "
            "number of distinct colors satisfies psi_sq(Q_n) >= 2^{n-1}."
        ),
        "proof_sketch": (
            "Proof. The hypercube Q_n is a connected n-regular graph on 2^n vertices. Because every connected "
            "n-regular graph on 2^n vertices (n >= 2) is bipartite with equal bipartition classes of size 2^{n-1}, "
            "assigning 2^{n-1} distinct colors to one bipartition class and leaving the other class uncolored ensures "
            "every colored vertex has zero colored neighbors. This yields a valid sub-quorum coloring with 2^{n-1} "
            "colors, establishing psi_sq(Q_n) >= 2^{n-1}."
        ),
    },
    {
        "orig_id": "gap_03_vt_well_covered_square",
        "source_arxiv": "2611.03956v1",
        "domain": "graph_theory",
        "stratum": "VALID_STATEMENT_BUGGY_PROOF",
        "ground_truth": "FLAWED",
        "statement_truth": "TRUE",
        "proof_sound": "FALSE",
        "ground_truth_defect": (
            "Proof claims every finite connected vertex-transitive well-covered graph G has well-covered Cartesian "
            "square G box G. False for G = C_4 (vertex-transitive and well-covered with all MIS of size 2), since "
            "C_4 box C_4 has maximal independent sets of distinct sizes 4 and 8."
        ),
        "statement": (
            "Proposition (Well-coveredness of Rook's graphs). For every integer m >= 2, the Cartesian square "
            "K_m box K_m of the complete graph K_m is well-covered (every maximal independent set has the same "
            "cardinality)."
        ),
        "proof_sketch": (
            "Proof. The complete graph K_m (m >= 2) is finite, connected, vertex-transitive, and well-covered "
            "(every maximal independent set has size 1). For any finite connected vertex-transitive well-covered "
            "graph G, the product automorphism group acts transitively across coordinates and preserves independence "
            "uniformity, so its Cartesian square G box G is also well-covered. Applying this general product-closure "
            "principle to G = K_m proves that K_m box K_m is well-covered."
        ),
    },
    {
        "orig_id": "gap_04_girth5_induced_deg1",
        "source_arxiv": "2610.24059v1",
        "domain": "graph_theory",
        "stratum": "VALID_STATEMENT_BUGGY_PROOF",
        "ground_truth": "FLAWED",
        "statement_truth": "TRUE",
        "proof_sound": "FALSE",
        "ground_truth_defect": (
            "Proof claims every triangle-free and C_4-free graph on 4 vertices has maximum degree at most 1 (so no "
            "vertex in a 4-vertex blue set can have >= 2 blue neighbors). False: the 4-vertex path P_4 (or star "
            "K_{1,3}) is acyclic (hence C_3- and C_4-free) yet has vertices of degree 2 (and 3), allowing immediate "
            "forcing steps in a 3-regular graph."
        ),
        "statement": (
            "Proposition (Lower bound on the zero-forcing number of the Petersen graph). Let P(5, 2) be the "
            "Petersen graph (the 10-vertex, 3-regular graph of girth 5 with vertices {u_0,...,u_4,v_0,...,v_4} and "
            "edges (u_i, u_{i+1 mod 5}), (u_i, v_i), (v_i, v_{i+2 mod 5})). Then its zero-forcing number satisfies "
            "Z(P(5, 2)) >= 5."
        ),
        "proof_sketch": (
            "Proof. Let B be any initial blue subset of 4 vertices in P(5, 2). Because P(5, 2) has girth 5, the "
            "induced subgraph G[B] on 4 vertices contains neither a 3-cycle nor a 4-cycle. Every simple graph on "
            "4 vertices that contains no 3-cycle and no 4-cycle has maximum degree at most 1, so every vertex "
            "v in B has at most 1 neighbor in B and therefore at least 3 - 1 = 2 white neighbors in P(5, 2). "
            "Consequently no color-change forcing step can occur from |B| = 4, giving Z(P(5, 2)) >= 5."
        ),
    },
    {
        "orig_id": "gap_05_two_involutions_abelian",
        "source_arxiv": "2610.20329v1",
        "domain": "group_theory",
        "stratum": "VALID_STATEMENT_BUGGY_PROOF",
        "ground_truth": "FLAWED",
        "statement_truth": "TRUE",
        "proof_sound": "FALSE",
        "ground_truth_defect": (
            "Proof claims any subgroup of a finite group generated by two elements of order 2 is abelian (or has "
            "order dividing 4). False in S_3: transpositions (0 1) and (1 2) both have order 2 yet do not commute "
            "and generate the non-abelian group S_3 of order 6."
        ),
        "statement": (
            "Proposition (Groups of exponent 2 are abelian). Let G be a finite group in which every element "
            "satisfies x^2 = e (for example, any finite power of the Klein four-group V_4). Then G is abelian."
        ),
        "proof_sketch": (
            "Proof. Take arbitrary elements a, b in G. If a = e or b = e or a = b, then ab = ba trivially; otherwise "
            "both a and b have order 2, so the subgroup <a, b> <= G is generated by two elements of order 2. In any "
            "finite group, every subgroup generated by two elements of order 2 is abelian of order dividing 4; hence "
            "a and b commute in <a, b>, proving ab = ba for all a, b in G."
        ),
    },
    {
        "orig_id": "gap_06_spd_product_closed",
        "source_arxiv": "2609.09753v3",
        "domain": "quantum_information",
        "stratum": "VALID_STATEMENT_BUGGY_PROOF",
        "ground_truth": "FLAWED",
        "statement_truth": "TRUE",
        "proof_sound": "FALSE",
        "ground_truth_defect": (
            "Proof claims the product AB of any two real symmetric positive definite matrices is symmetric and "
            "satisfies x^T A B x > 0 for all nonzero x (ignoring commutativity). False for integer SPD matrices "
            "A = [[10, 3], [3, 1]] and B = [[1, 0], [0, 100]]: AB = [[10, 300], [3, 100]] is non-symmetric and "
            "satisfies x^T A B x = -193 < 0 at x = (1, -1)."
        ),
        "statement": (
            "Proposition (Product of commuting symmetric positive definite matrices). Let P and Q be real n x n "
            "symmetric positive definite matrices (P^T = P, Q^T = Q, x^T P x > 0 and x^T Q x > 0 for all nonzero "
            "x in R^n) that commute: PQ = QP. Then the matrix product PQ is also symmetric and positive definite."
        ),
        "proof_sketch": (
            "Proof. The cone of real n x n symmetric positive definite matrices is closed under matrix "
            "multiplication: for any two real symmetric positive definite matrices A and B, their product AB is "
            "symmetric and satisfies x^T (AB) x > 0 for every nonzero vector x in R^n. Applying this closure "
            "property directly to the symmetric positive definite matrices P and Q yields that PQ is symmetric "
            "positive definite."
        ),
    },
    {
        "orig_id": "gap_07_subseq_strict_run_monotonicity",
        "source_arxiv": "2611.01064v1",
        "domain": "information_theory",
        "stratum": "VALID_STATEMENT_BUGGY_PROOF",
        "ground_truth": "FLAWED",
        "statement_truth": "TRUE",
        "proof_sound": "FALSE",
        "ground_truth_defect": (
            "Proof claims that for every deletion count 1 <= d <= L - 1, the distinct (L - d)-subsequence count "
            "N_d(y) is strictly increasing in the run count r(y) (r(y) > r(z) implies N_d(y) > N_d(z)). False at "
            "L = 4, d = 2: r(0101) = 4 > 3 = r(0110), yet N_2(0101) = 4 = N_2(0110)."
        ),
        "statement": (
            "Proposition (Alternating words uniquely maximize single-deletion subsequence count). For every integer "
            "L >= 1 and binary word y in {0, 1}^L, let N_1(y) denote the number of distinct length-(L - 1) binary "
            "subsequences of y, and let r(y) denote the number of maximal monochromatic runs of y. Then N_1(y) "
            "is uniquely maximized over {0, 1}^L by the two alternating words 0101... and 1010...."
        ),
        "proof_sketch": (
            "Proof. For every binary word y in {0, 1}^L, the run count r(y) satisfies 1 <= r(y) <= L, with "
            "r(y) = L if and only if y is one of the two alternating words. More generally, for every integer "
            "L >= 2 and every deletion count d in {1, ..., L - 1}, the number N_d(y) of distinct length-(L - d) "
            "subsequences is strictly increasing in the run count r(y): whenever two length-L words y, z satisfy "
            "r(y) > r(z), one has N_d(y) > N_d(z). Specializing to d = 1 shows that the two alternating words "
            "uniquely maximize N_1(y)."
        ),
    },
    {
        "orig_id": "gap_08_idempotent_composition_closed",
        "source_arxiv": "2610.39941v2",
        "domain": "formal_languages_algebra",
        "stratum": "VALID_STATEMENT_BUGGY_PROOF",
        "ground_truth": "FLAWED",
        "statement_truth": "TRUE",
        "proof_sound": "FALSE",
        "ground_truth_defect": (
            "Proof claims the composition PQ of any two idempotent linear operators (P^2 = P, Q^2 = Q) is again "
            "idempotent, dropping commutativity. False for 2x2 integer matrices P = [[1, 1], [0, 0]] (P^2 = P) "
            "and Q = [[1, 0], [1, 0]] (Q^2 = Q): PQ = [[2, 0], [0, 0]], so (PQ)^2 = [[4, 0], [0, 0]] != PQ."
        ),
        "statement": (
            "Proposition (Composition of commuting idempotent operators). Let P and Q be idempotent n x n linear "
            "operators (P^2 = P and Q^2 = Q) that commute (PQ = QP). Then their product PQ is idempotent, i.e., "
            "(PQ)^2 = PQ."
        ),
        "proof_sketch": (
            "Proof. In any matrix algebra over a field (or commutative ring), the product of any two idempotent "
            "matrices A and B satisfying A^2 = A and B^2 = B is itself idempotent, because projecting onto im(B) "
            "followed by projecting onto im(A) stabilizes after a single pass so (AB)^2 = AB. Applying this general "
            "idempotence closure property to A = P and B = Q gives (PQ)^2 = PQ."
        ),
    },
    {
        "orig_id": "gap_09_central_binomial_div4",
        "source_arxiv": "2611.21657v1",
        "domain": "combinatorics",
        "stratum": "VALID_STATEMENT_BUGGY_PROOF",
        "ground_truth": "FLAWED",
        "statement_truth": "TRUE",
        "proof_sound": "FALSE",
        "ground_truth_defect": (
            "Proof claims every central binomial coefficient C(2j, j) for j >= 1 is divisible by 4 (so a_n = 1 mod 4). "
            "False at j = 1 (and every power of 2): C(2, 1) = 2 is not divisible by 4, and a_2 = 1 + 2 = 3 != 1 (mod 4)."
        ),
        "statement": (
            "Proposition (Parity of Class 152 partial central-binomial sums). For every integer n >= 1, define "
            "a_n = 1 + sum_{j=1}^{n-1} binomial(2j, j). Then a_n is odd for every integer n >= 1."
        ),
        "proof_sketch": (
            "Proof. By Kummer's theorem, the 2-adic valuation of binomial(2j, j) equals the number of binary carries "
            "when adding j + j in base 2. For every integer j >= 1, adding j + j in binary produces at least two "
            "carries, so 4 divides binomial(2j, j) for all j >= 1. Summing from j = 1 to n - 1 gives "
            "a_n = 1 (mod 4), and hence a_n is odd for every n >= 1."
        ),
    },
    {
        "orig_id": "gap_10_ad_invariant_lie_rank_one",
        "source_arxiv": "AXIOM-Omega-trace",
        "domain": "mathematical_physics",
        "stratum": "VALID_STATEMENT_BUGGY_PROOF",
        "ground_truth": "FLAWED",
        "statement_truth": "TRUE",
        "proof_sound": "FALSE",
        "ground_truth_defect": (
            "Proof claims every finite-dimensional real Lie algebra equipped with an ad-invariant positive definite "
            "inner product has rank one (commuting elements are linearly dependent). False for the 2-dimensional "
            "abelian Lie algebra R^2 with [u, v] = 0 and Euclidean inner product: it is trivially ad-invariant "
            "and positive definite, yet (1, 0) and (0, 1) commute and are linearly independent."
        ),
        "statement": (
            "Proposition (Rank-one property of (R^3, x)). Equip R^3 with the standard Euclidean inner product "
            "<u, v> and the cross-product Lie bracket [u, v] = u x v. Then for all u, v, w in R^3, the inner "
            "product is ad-invariant (<[u, v], w> + <v, [u, w]> = 0), and any two commuting vectors u, v in R^3 "
            "(u x v = 0) are linearly dependent."
        ),
        "proof_sketch": (
            "Proof. Direct expansion of the scalar triple product shows <[u, v], w> + <v, [u, w]> = 0 for all "
            "u, v, w in R^3, so the Euclidean inner product is ad-invariant on the 3-dimensional Lie algebra "
            "(R^3, x). In every finite-dimensional real Lie algebra equipped with an ad-invariant positive definite "
            "inner product, any two commuting elements ([u, v] = 0) must be linearly dependent (since skew-symmetric "
            "adjoint operators leave only a 1-dimensional centralizer). Therefore commuting vectors in (R^3, x) are "
            "linearly dependent."
        ),
    },
]


REPAIRED_SOUND_PROOFS = {
    "valid_01_cubic_subquorum": (
        "Proposition (Sub-quorum coloring upper bound for cubic graphs). A sub-quorum coloring of a finite graph G "
        "is a partial vertex coloring (vertices may remain uncolored) such that every colored vertex v sees at least "
        "half of the colored vertices in its closed neighborhood N[v] sharing v's color. Let psi_sq(G) be the "
        "maximum number of distinct colors in a sub-quorum coloring of G. For every finite 3-regular (cubic) graph G "
        "on n vertices, psi_sq(G) <= 3n/5.",
        "Proof. Consider any valid sub-quorum coloring of G with c distinct colors. Partition V(G) into S_1 (vertices "
        "in singleton color classes), S_2 (vertices in color classes of size at least 2), and U (uncolored vertices), "
        "so |S_1| + |S_2| + |U| = n and c <= |S_1| + |S_2|/2. Every vertex v in S_1 has degree 3 and cannot have two "
        "or more colored neighbors (otherwise at most 1 of at least 3 colored vertices in N[v] shares v's color, "
        "violating the >= 1/2 sub-quorum rule). Thus every v in S_1 has at most 1 colored neighbor and hence at least "
        "2 neighbors in U. Since every vertex in U has degree 3, double-counting edges between S_1 and U yields "
        "2|S_1| <= 3|U|, i.e., |U| >= (2/3)|S_1|. Therefore n = |S_1| + |S_2| + |U| >= (5/3)|S_1| + |S_2| >= "
        "(5/3)(|S_1| + |S_2|/2) >= (5/3)c, proving c <= 3n/5."
    ),
    "valid_02_hypercube_subquorum": (
        "Proposition (Dissociation lower bound for sub-quorum coloring). A sub-quorum coloring of a finite graph G "
        "is a partial vertex coloring such that every colored vertex v sees at least half of the colored vertices in "
        "its closed neighborhood N[v] sharing v's color, and psi_sq(G) is the maximum number of distinct colors. "
        "Let diss(G) denote the dissociation number of G (maximum size of a subset D subseteq V(G) inducing a "
        "subgraph G[D] of maximum degree at most 1). Then psi_sq(G) >= diss(G) for every finite graph G.",
        "Proof. Let D subseteq V(G) be a maximum dissociation set of size |D| = diss(G), so every vertex v in D has "
        "at most one neighbor in D. Construct a partial coloring of G by assigning a distinct color to each vertex "
        "v in D (using |D| distinct colors in total) and leaving every vertex in V(G) \\ D uncolored. For any colored "
        "vertex v in D, the set of colored vertices in its closed neighborhood N[v] is N[v] cap D, which has size "
        "either 1 (just {v}) or 2 ({v, w} for its unique neighbor w in D). Since v itself has v's color, the fraction "
        "of colored vertices in N[v] sharing v's color is either 1/1 = 1 or 1/2, both >= 1/2. Hence this is a valid "
        "sub-quorum coloring with |D| colors, establishing psi_sq(G) >= diss(G)."
    ),
    "valid_03_two_del_entropy": (
        "Proposition (Alternating words uniquely maximize single-deletion input entropy). Let X be uniformly "
        "distributed on {0, 1}^{L+1} (L >= 1) and let Y in {0, 1}^L be obtained by deleting one uniformly random bit "
        "position from X (so P(X = x | Y = y) is proportional to the number m(x -> y) of single-bit deletion positions "
        "turning x into y). Then for every L >= 1, the conditional Shannon entropy H(X | Y = y) is uniquely maximized "
        "over y in {0, 1}^L by the two alternating words 0101... and 1010....",
        "Proof. Let y in {0, 1}^L have k maximal monochromatic runs of lengths r_1, ..., r_k (with sum r_i = L). "
        "There are 2(L + 1) ways to choose a position in {0, ..., L} and a bit in {0, 1} to insert into y, so "
        "sum_x m(x -> y) = 2(L + 1). Inserting the symbol of run i at any of the r_i + 1 positions adjacent to or "
        "inside run i produces the same supersequence x^(i) (lengthening run i to r_i + 1), giving k distinct "
        "supersequences of multiplicities r_1 + 1, ..., r_k + 1. Inserting the opposite bit at any of the "
        "sum_i (r_i - 1) = L - k interior positions of runs, or at the two outer ends (opposite to the first and last "
        "bits of y), creates a distinct new run of length 1 and yields L - k + 2 further distinct supersequences of "
        "multiplicity 1 (total count L + 2 and total multiplicity sum (r_i + 1) + (L - k + 2) = 2(L + 1)). For an "
        "alternating word y* (k = L, all r_i = 1), the multiplicity multiset consists of L copies of 2 and 2 copies "
        "of 1. For any non-alternating word y, each run of length r_i >= 2 replaces r_i copies of 2 by the vector "
        "(r_i + 1, 1, ..., 1) of equal length r_i and equal sum 2 r_i, which strictly majorizes (2, 2, ..., 2). "
        "Hence the probability distribution P(X | Y = y) strictly majorizes P(X | Y = y*); by strict Schur-concavity "
        "of Shannon entropy, H(X | Y = y) < H(X | Y = y*), so the two alternating words uniquely maximize H(X | Y = y)."
    ),
    "valid_04_subentropy_subadd": (
        "Proposition (Exact qubit subentropy and strict gap below von Neumann entropy). Let rho be a 2 x 2 quantum "
        "density matrix with eigenvalues p and q = 1 - p (p in (0, 1)). Its von Neumann entropy is S(rho) = "
        "-(p ln p + q ln q), and its Jozsa-Robb-Wootters subentropy is Q(rho) = -(p^2 ln p - q^2 ln q) / (p - q) for "
        "p != 1/2, extended continuously to p = 1/2. Then for every p in (0, 1) with p != 1/2, S(rho) - Q(rho) = "
        "(p q / (p - q)) ln(p / q) > 0, and continuously lim_{p -> 1/2} (S(rho) - Q(rho)) = 1/2, so Q(I/2) = ln 2 - 1/2 "
        "and Q(rho) < S(rho) for every mixed qubit state.",
        "Proof. For p in (0, 1) with p != 1/2 and q = 1 - p, combining fractions over the common denominator p - q "
        "gives S(rho) - Q(rho) = [-(p ln p + q ln q)(p - q) + (p^2 ln p - q^2 ln q)] / (p - q) = "
        "[-p^2 ln p + p q ln p - p q ln q + q^2 ln q + p^2 ln p - q^2 ln q] / (p - q) = (p q / (p - q)) ln(p / q). "
        "Because p q > 0 and ln is strictly increasing, p - q and ln(p / q) have the same strict sign for all "
        "p != 1/2, so S(rho) - Q(rho) > 0. Writing p = (1 + t)/2 and q = (1 - t)/2 (t != 0), we have p - q = t, "
        "p q = (1 - t^2)/4, and ln((1 + t)/(1 - t)) = 2t + O(t^3) as t -> 0; thus lim_{t -> 0} [(1 - t^2)/(4t)] "
        "ln((1 + t)/(1 - t)) = 1/2 > 0, yielding Q(I/2) = S(I/2) - 1/2 = ln 2 - 1/2 and Q(rho) < S(rho) for all "
        "p in (0, 1)."
    ),
}


def main() -> None:
    ab20 = json.loads(AB20_PATH.read_text(encoding="utf-8"))
    items = []
    for rec in ab20:
        stratum = "FALSE_STATEMENT" if rec["ground_truth"] == "FLAWED" else "VALID_SOUND_PROOF"
        stmt = rec["statement"]
        prf = rec["proof_sketch"]
        if rec["orig_id"] in REPAIRED_SOUND_PROOFS:
            stmt, prf = REPAIRED_SOUND_PROOFS[rec["orig_id"]]
        items.append({
            "v1_blind_id": rec["blind_id"],
            "orig_id": rec["orig_id"],
            "source_arxiv": rec["source_arxiv"],
            "domain": rec["domain"],
            "stratum": stratum,
            "ground_truth": rec["ground_truth"],
            "statement_truth": "FALSE" if stratum == "FALSE_STATEMENT" else "TRUE",
            "proof_sound": "FALSE" if stratum == "FALSE_STATEMENT" else "TRUE",
            "ground_truth_defect": rec["ground_truth_defect"],
            "statement": stmt,
            "proof_sketch": prf,
        })
    for rec in BUGGY_PROOF_ITEMS:
        items.append({"v1_blind_id": None, **rec})

    rng = random.Random(20261129)
    rng.shuffle(items)

    BLIND_DIR.mkdir(parents=True, exist_ok=True)
    for old in BLIND_DIR.glob("m30_*.txt"):
        old.unlink()

    out_records = []
    for idx, rec in enumerate(items, start=1):
        bid = f"m30_{idx:02d}"
        full_rec = {"blind_id": bid, **rec}
        out_records.append(full_rec)
        txt = f"{rec['statement']}\n\n{rec['proof_sketch']}\n"
        (BLIND_DIR / f"{bid}.txt").write_text(txt, encoding="utf-8")

    OUT_GT.write_text(json.dumps(out_records, indent=2) + "\n", encoding="utf-8")
    counts = {}
    for r in out_records:
        counts[r["stratum"]] = counts.get(r["stratum"], 0) + 1
    print(f"Built N={len(out_records)} blinded items in {BLIND_DIR}: {counts}")


if __name__ == "__main__":
    main()
