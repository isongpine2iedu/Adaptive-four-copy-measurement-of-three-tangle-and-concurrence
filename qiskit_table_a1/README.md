# Reproducing Table A1 with Qiskit

This directory implements the two-copy singlet test and the two subsequent four-copy spin-zero tests shown in Figure 1 of *Adaptive four-copy measurement of three-tangle and concurrence*. The ideal simulation results for all five states are in [results.json](results.json).

## Installation and usage

The scripts were verified with Python 3.13.7, Qiskit 2.6.2, and Qiskit Aer 0.18.4. Run the following commands from this directory.

```sh
python -m pip install -r requirements.txt
python ghz.py
python k_state.py
python bell_ab_zero_c.py
python w_state.py
python omega.py
```

The five scripts correspond to GHZ, K, a Bell pair shared by A and B with C in the zero state, W, and Ω, respectively. Each script prints JSON and checks its results against the analytical values in Table A1. It exits with an error if any value differs by more than the numerical tolerance.

## Output and circuit

- `p` gives the probability of obtaining `11` when A, B, or C is tested first.
- `q` gives the probability of passing all three stages. The three-tangle `tau` is computed as `sqrt(96*q)`.
- `pair_concurrence_squared` gives the squared concurrences of the reduced states on AB, AC, and BC, computed using the Coffman–Kundu–Wootters relations.

The local gates act on disjoint sets of qubits, one per party. The ideal simulation applies all local gates first, then filters the joint outcomes using the adaptive circuit's acceptance conditions. The paper writes `1100` in copy order. Copy 1 maps to the least significant bit in the Qiskit classical register, so this readout corresponds to integer `3`.

To simulate mid-circuit measurements and feedforward, add `--shots-per-batch` to any script. The following command runs 4,096 shots with each of A, B, and C as the first party and reports the click counts and pooled estimates.

```sh
python omega.py --shots-per-batch 4096 --seed 730
```

By default, sampling starts with two prepared copies and prepares the other two only if the first test passes. Use `--upfront` to prepare all four copies at the start, as in Figure 1. The output reports raw estimates. Finite-shot fluctuations can move estimated squared concurrences outside the physical range. Sampling runs locally on Aer.

References include the [Qiskit dynamic circuits guide](https://quantum.cloud.ibm.com/docs/en/qiskit/classical-feedforward-and-control-flow) and the [Statevector API documentation](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.quantum_info.Statevector).
