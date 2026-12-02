#!/usr/bin/env python3
"""
Exact counterexample to strong subadditivity of quantum subentropy.

The three systems A, B, C are qubits. Construct

    rho_ABC = (I_A / 2) tensor |Phi><Phi|_BC,
    |Phi>_BC = (|00> + |11>) / sqrt(2).

All density-matrix entries and all hypothesis checks use exact Fractions.
The conclusion's violation is exactly 1/12; logarithms cancel symbolically.
No external packages are required.
"""

from fractions import Fraction as F
from decimal import Decimal, localcontext


def identity(n):
    return [[F(int(i == j)) for j in range(n)] for i in range(n)]


def scale(matrix, scalar):
    return [[scalar * entry for entry in row] for row in matrix]


def tensor(a, b):
    return [
        [a[i][j] * b[k][ell]
         for j in range(len(a[0]))
         for ell in range(len(b[0]))]
        for i in range(len(a))
        for k in range(len(b))
    ]


def multiply(a, b):
    return [
        [sum((a[i][k] * b[k][j] for k in range(len(b))), F(0))
         for j in range(len(b[0]))]
        for i in range(len(a))
    ]


def trace(matrix):
    return sum((matrix[i][i] for i in range(len(matrix))), F(0))


def flat_index(indices, dimensions):
    result = 0
    for index, dimension in zip(indices, dimensions):
        result = result * dimension + index
    return result


def coordinates(index, dimensions):
    result = [0] * len(dimensions)
    for position in range(len(dimensions) - 1, -1, -1):
        result[position] = index % dimensions[position]
        index //= dimensions[position]
    return result


def partial_trace(matrix, dimensions, keep):
    """Compute the reduced matrix exactly in the indicated subsystem order."""
    kept_dimensions = [dimensions[position] for position in keep]
    size = 1
    for dimension in kept_dimensions:
        size *= dimension
    result = [[F(0) for _ in range(size)] for _ in range(size)]
    traced = [position for position in range(len(dimensions))
              if position not in keep]
    basis = [coordinates(i, dimensions) for i in range(len(matrix))]
    for i, row_coordinates in enumerate(basis):
        reduced_i = flat_index(
            [row_coordinates[position] for position in keep],
            kept_dimensions,
        )
        for j, column_coordinates in enumerate(basis):
            if all(row_coordinates[position] == column_coordinates[position]
                   for position in traced):
                reduced_j = flat_index(
                    [column_coordinates[position] for position in keep],
                    kept_dimensions,
                )
                result[reduced_i][reduced_j] += matrix[i][j]
    return result


def verify_normalized_projector_state(matrix, rank):
    """
    Certify that matrix has precisely rank eigenvalues equal to 1/rank,
    and all remaining eigenvalues zero.

    Exact real symmetry makes the matrix Hermitian. The identity
    matrix^2 = matrix/rank then forces each eigenvalue to be either
    zero or 1/rank, proving positive semidefiniteness. Trace one
    establishes the stated multiplicity and normalization.
    """
    size = len(matrix)
    assert size > 0 and all(len(row) == size for row in matrix)
    assert 1 <= rank <= size
    assert all(isinstance(entry, F) for row in matrix for entry in row)
    assert all(matrix[i][j] == matrix[j][i]
               for i in range(size) for j in range(size))
    assert trace(matrix) == F(1)
    assert multiply(matrix, matrix) == scale(matrix, F(1, rank))


def harmonic(n):
    return sum((F(1, k) for k in range(1, n + 1)), F(0))


def subentropy_uniform_support(rank):
    """
    Represent Q as (coefficient of ln(2), rational constant).

    The continuous extension in the proposition gives, for a state
    uniform on a support of dimension r,

        Q = ln(r) - H_r + 1.

    Indeed, coalescing its r positive eigenvalues at x=1/r turns the
    defining divided difference of f(x)=-x^r ln(x) into
    f^(r-1)(x)/(r-1)! = -r*x*(ln(x) + H_r - 1).

    Zero eigenvalues do not change this value: in the defining formula,
    each zero eigenvalue contributes a denominator factor x for each
    positive eigenvalue, cancelling the corresponding extra power of x;
    the zero-eigenvalue terms vanish in the continuous limit.

    Here every rank is a power of two, so logarithms can be cancelled
    exactly without numerical error.
    """
    assert rank > 0 and (rank & (rank - 1)) == 0
    log_coefficient = rank.bit_length() - 1
    return F(log_coefficient), F(1) - harmonic(rank)


def main():
    # Bell projector in basis |00>, |01>, |10>, |11>.
    bell_projector = [
        [F(1, 2), F(0), F(0), F(1, 2)],
        [F(0),    F(0), F(0), F(0)],
        [F(0),    F(0), F(0), F(0)],
        [F(1, 2), F(0), F(0), F(1, 2)],
    ]
    maximally_mixed_qubit = scale(identity(2), F(1, 2))
    rho_abc = tensor(maximally_mixed_qubit, bell_projector)

    # Check the tripartite dimensions and compute actual partial traces.
    dimensions = (2, 2, 2)
    assert len(rho_abc) == 8
    rho_b = partial_trace(rho_abc, dimensions, (1,))
    rho_ab = partial_trace(rho_abc, dimensions, (0, 1))
    rho_bc = partial_trace(rho_abc, dimensions, (1, 2))

    assert rho_b == maximally_mixed_qubit
    assert rho_ab == scale(identity(4), F(1, 4))
    assert rho_bc == bell_projector

    states = {
        "ABC": (rho_abc, 2),
        "B": (rho_b, 2),
        "AB": (rho_ab, 4),
        "BC": (rho_bc, 1),
    }
    for matrix, rank in states.values():
        verify_normalized_projector_state(matrix, rank)

    # Repeated and zero eigenvalues are expressly covered by the stated
    # continuous extension and its quantifier over every tripartite state.
    q = {
        name: subentropy_uniform_support(rank)
        for name, (_, rank) in states.items()
    }
    log_coefficient = (
        q["ABC"][0] + q["B"][0] - q["AB"][0] - q["BC"][0]
    )
    rational_part = (
        q["ABC"][1] + q["B"][1] - q["AB"][1] - q["BC"][1]
    )

    assert log_coefficient == 0
    assert rational_part == F(1, 12)
    assert rational_part > F(1, 1_000_000)

    print("Explicit witness: A, B, C each have dimension 2.")
    print("rho_ABC = (I_A/2) tensor |Phi><Phi|_BC")
    print("|Phi> = (|00> + |11>)/sqrt(2)")
    print("Basis order: |000>, |001>, ..., |111>.")
    print("Exact rho_ABC:")
    for row in rho_abc:
        print("  [" + ", ".join(str(entry) for entry in row) + "]")

    print("Exact hypothesis verification:")
    print("  rho_ABC is Hermitian, positive semidefinite, and trace one.")
    print("  All reductions were computed by exact partial traces.")
    print("  Nonzero spectra:")
    print("    ABC: [1/2, 1/2]")
    print("    B:   [1/2, 1/2]")
    print("    AB:  [1/4, 1/4, 1/4, 1/4]")
    print("    BC:  [1]")
    print("Subentropy values from the stated continuous extension:")
    print("  Q(ABC) = Q(B) = ln(2) - 1/2")
    print("  Q(AB) = ln(4) - 13/12")
    print("  Q(BC) = 0")
    print("Exact violation: Q(ABC)+Q(B)-Q(AB)-Q(BC) = 1/12 > 0.")

    with localcontext() as context:
        context.prec = 60
        ln2 = Decimal(2).ln()
        lhs = 2 * (ln2 - Decimal(1) / 2)
        rhs = 2 * ln2 - Decimal(13) / 12
        print("Numerical LHS:", lhs)
        print("Numerical RHS:", rhs)
        print("Numerical violation:", Decimal(1) / 12)

    print("VERDICT: COUNTEREXAMPLE_VERIFIED")


if __name__ == "__main__":
    main()
