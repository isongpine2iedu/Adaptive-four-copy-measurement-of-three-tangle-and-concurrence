"""Qiskit implementation of the adaptive four-copy detector in Figure 1."""

import argparse
import json
from math import atan, pi, sqrt

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, transpile
from qiskit.circuit.classical import expr
from qiskit.circuit.library import StatePreparation
from qiskit.quantum_info import Statevector

PARTIES = ("A", "B", "C")
ORDERS = (PARTIES, ("B", "C", "A"), ("C", "A", "B"))
PAIRS = (("A", "B", "C"), ("A", "C", "B"), ("B", "C", "A"))
SINGLET = 0b11
# Paper readout 1100 is in copy order. Copy 1 maps to classical bit 0.
SPIN_ZERO = (0b0000, 0b0011)


def _layout(amplitudes, order):
    if tuple(sorted(order)) != PARTIES:
        raise ValueError("The test order must be a permutation of A, B, C.")
    state = np.asarray(amplitudes, dtype=complex)
    if state.shape != (8,) or not np.all(np.isfinite(state)):
        raise ValueError("Supply eight finite amplitudes in ABC basis order.")
    scale = np.max(np.abs(state))
    if scale == 0:
        raise ValueError("The state must have nonzero norm.")
    state = state / scale
    preparation = StatePreparation(state / np.linalg.norm(state))
    registers = {party: QuantumRegister(4, party.lower()) for party in PARTIES}
    circuit = QuantumCircuit(*registers.values())
    return circuit, registers, tuple(registers[party] for party in order), preparation


def _prepare_copies(circuit, registers, preparation, indices):
    for index in indices:
        # Amplitudes are in ABC order, with C as the least significant bit.
        circuit.append(preparation, [registers[party][index] for party in reversed(PARTIES)])


def _bell(circuit, first, second):
    circuit.cx(first, second)
    circuit.h(first)


def _spin_zero(circuit, qubits):
    first, second, third, fourth = qubits
    _bell(circuit, first, second)
    _bell(circuit, third, fourth)
    circuit.cx(first, third)
    circuit.cx(second, fourth)

    theta = atan(1 / sqrt(2))
    circuit.ry(-3 * pi / 4, first)
    circuit.ry(-pi / 4, second)
    circuit.cx(first, second)
    circuit.ry(-theta, first)
    circuit.ry(-pi / 2 - theta, second)


def build_adaptive_circuit(amplitudes, order=PARTIES, *, on_demand=True):
    """Build the measured circuit with feedforward between the three tests."""
    circuit, registers, (x, y, z), preparation = _layout(amplitudes, order)
    m_x = ClassicalRegister(2, "m_x")
    m_y = ClassicalRegister(4, "m_y")
    m_z = ClassicalRegister(4, "m_z")
    circuit.add_register(m_x, m_y, m_z)

    _prepare_copies(circuit, registers, preparation, range(2 if on_demand else 4))
    _bell(circuit, x[0], x[1])
    circuit.measure(x[:2], m_x)
    with circuit.if_test((m_x, SINGLET)):
        if on_demand:
            _prepare_copies(circuit, registers, preparation, (2, 3))
        _spin_zero(circuit, y)
        circuit.measure(y, m_y)
        y_passes = expr.logic_or(expr.equal(m_y, SPIN_ZERO[0]), expr.equal(m_y, SPIN_ZERO[1]))
        with circuit.if_test(y_passes):
            _spin_zero(circuit, z)
            circuit.measure(z, m_z)
    return circuit


def _accepted_weights(outcomes):
    singlets = clicks = 0
    for record, weight in outcomes:
        if record & 0b11 != SINGLET:
            continue
        singlets += weight
        m_y = (record >> 2) & 0b1111
        m_z = (record >> 6) & 0b1111
        if m_y in SPIN_ZERO and m_z in SPIN_ZERO:
            clicks += weight
    return singlets, clicks


def exact_readout(amplitudes, order=PARTIES):
    """Return the first-pass and final-click probabilities of the circuit."""
    circuit, registers, (x, y, z), preparation = _layout(amplitudes, order)
    _prepare_copies(circuit, registers, preparation, range(4))
    _bell(circuit, x[0], x[1])
    _spin_zero(circuit, y)
    _spin_zero(circuit, z)

    # The local gates act on disjoint parties. Applying them before projection
    # preserves the joint probabilities of all accepted adaptive readouts.
    qargs = [circuit.find_bit(bit).index for bit in (*x[:2], *y, *z)]
    probabilities = Statevector.from_instruction(circuit).probabilities(qargs=qargs)
    singlets, clicks = _accepted_weights(enumerate(probabilities))
    return float(singlets), float(clicks)


def _table_row(first_pass, q, *, exact):
    tau = sqrt(96 * q)
    if exact and tau < 1e-12:
        q = tau = 0.0
    cuts = {party: 4 * first_pass[party] for party in PARTIES}
    pairs = {
        left + right: (cuts[left] + cuts[right] - cuts[other] - tau) / 2
        for left, right, other in PAIRS
    }
    if exact:
        # Remove floating-point noise at zero only for ideal probabilities.
        first_pass = {party: 0.0 if abs(p) < 1e-15 else p for party, p in first_pass.items()}
        pairs = {pair: 0.0 if abs(value) < 1e-14 else value for pair, value in pairs.items()}
    return {"p": first_pass, "q": q, "tau": tau, "pair_concurrence_squared": pairs}


def _sample_batches(amplitudes, shots, seed, *, on_demand):
    from qiskit_aer import AerSimulator

    simulator = AerSimulator(method="statevector", max_parallel_threads=2)
    circuits = [build_adaptive_circuit(amplitudes, order, on_demand=on_demand) for order in ORDERS]
    compiled = transpile(circuits, simulator, optimization_level=0, seed_transpiler=seed, num_processes=1)
    result = simulator.run(compiled, shots=shots, seed_simulator=seed).result()
    first_pass = {}
    clicks = {}
    for index, party in enumerate(PARTIES):
        counts = result.get_counts(index).int_outcomes()
        singlets, final_clicks = _accepted_weights(counts.items())
        first_pass[party] = singlets / shots
        clicks[party] = final_clicks
    row = _table_row(first_pass, sum(clicks.values()) / (len(ORDERS) * shots), exact=False)
    return {"shots_per_batch": shots, "seed": seed, "on_demand": on_demand, "clicks": clicks, **row}


def run_state(name, amplitudes, expected_p, expected_tau, expected_pairs):
    """Validate one Table A1 row and print it as JSON."""
    parser = argparse.ArgumentParser(description=f"Reproduce Table A1 for {name}.")
    parser.add_argument("--shots-per-batch", type=int, default=0,
                        help="Also run the dynamic Aer circuit this many times per first party.")
    parser.add_argument("--seed", type=int, default=73, help="Seed for Aer sampling.")
    parser.add_argument("--upfront", action="store_true", help="Prepare all four copies upfront in Aer.")
    args = parser.parse_args()
    if args.shots_per_batch < 0:
        parser.error("--shots-per-batch must be nonnegative")
    if args.seed < 0:
        parser.error("--seed must be nonnegative")

    readout = [exact_readout(amplitudes, order) for order in ORDERS]
    probabilities, click_probabilities = zip(*readout)
    row = _table_row(dict(zip(PARTIES, probabilities)), sum(click_probabilities) / len(ORDERS), exact=True)
    np.testing.assert_allclose(probabilities, expected_p, rtol=0, atol=1e-12, err_msg="first-pass probabilities")
    np.testing.assert_allclose(click_probabilities, expected_tau**2 / 96, rtol=0, atol=1e-12, err_msg="click probability")
    np.testing.assert_allclose(row["tau"], expected_tau, rtol=0, atol=1e-12, err_msg="three-tangle")
    np.testing.assert_allclose(list(row["pair_concurrence_squared"].values()), expected_pairs,
                               rtol=0, atol=1e-12, err_msg="squared pair concurrences")
    output = {"state": name, "exact": row}
    if args.shots_per_batch:
        output["sampled"] = _sample_batches(amplitudes, args.shots_per_batch, args.seed, on_demand=not args.upfront)
    print(json.dumps(output, indent=2, ensure_ascii=True))
