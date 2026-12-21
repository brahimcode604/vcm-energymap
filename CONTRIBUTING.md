# Contributing and collaboration

Thank you for your interest in VCM EnergyMap. Research feedback, reproducibility reports, documentation improvements, and technically justified code contributions are welcome.

## Contact the maintainer

- Email: [b.elbahloul6370@uca.ac.ma](mailto:b.elbahloul6370@uca.ac.ma)
- Technical questions and reproducible bug reports: [GitHub Issues](https://github.com/brahimcode604/vcm-energymap/issues)

For research or data collaboration, briefly describe your research question, the data or experiment you are interested in, and any intended publication or redistribution. Do not send private, restricted, or personally identifiable data by email or in a public issue.

## Before opening an issue

1. Search existing issues to avoid duplicates.
2. State the operating system, Python version, hardware/CPU, and relevant dependency versions.
3. Include the exact command, a concise error excerpt, and the expected versus observed behavior.
4. Remove credentials, private paths, and sensitive data from logs before posting.

## Pull requests

1. Open an issue first for substantial changes or changes to the experimental protocol.
2. Keep changes focused and preserve the original behavior unless a change is documented.
3. Document new configuration options, dependencies, and data assumptions.
4. Do not commit generated large datasets, model weights, secrets, or third-party source unless their licensing and Git LFS handling are explicitly documented.
5. Run the relevant analysis or checks and report what was run. Do not present unverified results as reproduced.

## Research and data integrity

Please retain the measurement protocol and its limitations when interpreting results. In particular, current results cover only the sequences and CPU RAPL domains documented in the README; they should not be generalized to all content or total-system/GPU energy. Record changes to hardware, dataset splits, seeds, and dependency versions in any contributed experiment.

By contributing, you agree that your contribution may be distributed under this repository's MIT license, unless the contribution states otherwise and the maintainers agree before merging.