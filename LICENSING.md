# Licensing and attribution

Copyright (c) 2026 Raymond Garcia, to the extent applicable rights are controlled by the licensor.

This reproducibility package uses **MIT for software** and **Creative Commons Attribution 4.0 International (CC BY 4.0) for research content**. These are allocations to different components, not a choice to apply either license to every component.

## Software: MIT

The [MIT License](LICENSE) applies to executable software code, including Python and shell scripts, and operational configuration/build material such as `.gitignore`, `.gitattributes`, `requirements-analysis.txt` and `hosts.example.json`.

## Research content: CC BY 4.0

[CC BY 4.0](LICENSE-DATA) applies, wherever copyright or applicable database rights exist and are controlled by the licensor, to:

- Synthetic source passages, claims, templates, benchmark labels and construction records.
- Verification prompt text and frozen scientific task messages.
- Recorded model responses, measurements, evaluation tables, analysis results, figures and scientific provenance records.
- Released human-adjudication verdicts, justifications and calculation notes; the separately recorded post-review author correction; and their derived sensitivity results.
- Research documentation, methodological disclosures, handoffs, data manifests and citation metadata.

Facts, numerical values and other material not protected by applicable rights are not made restricted by this notice. The license grants only rights the licensor controls.

## Content embedded in code

Some `.py` files contain both executable code and identifiable research content: for example, the generator's fictional experiment records and passage/claim templates, frozen verification prompt strings, figure captions and scientific report prose. MIT applies to the software implementation; CC BY 4.0 applies to those research-content portions. A file extension alone does not move embedded research content into the software license. Generated research artifacts use the research-content license.

The root MIT text's term “Software” refers to the software components identified here; it does not override the separately designated research-content license. Existing scientific files have not been edited to add headers, preserving their frozen bytes and hashes.

## Credit and citation

For CC BY 4.0 material, give appropriate credit, link to the license and identify modifications as required by the standard license. Suggested credit is “Raymond Garcia, ICONI 2026 Evidence Verification Experiment,” with the repository/release URL. Do not imply endorsement by the author.

[CITATION.cff](CITATION.cff) supplies the preferred machine-readable citation for the reproducibility package:

> Garcia, R. (2026). *ICONI 2026 Evidence Verification Experiment: Reproducibility Package* (v1.3). https://github.com/raygarcia/iconi-2026-evidence-verification/releases/tag/iconi-2026-experiment-v1.3

This artifact citation does not assert a manuscript publication status or invent a DOI/ORCID. A scholarly citation request adds no restriction beyond the applicable license terms. The full standard texts in `LICENSE` and `LICENSE-DATA` govern; this document identifies their component scopes.

## Paper and presentation

The PDF in `publication/` and the full presentation attached to the `iconi-2026-publication-v1.0` Release are provided for public access with distribution permission confirmed by Raymond Garcia on 2026-12-23. The PDF retains its KSII copyright notice. The author also confirmed that the presentation's footage, voice and any music are cleared for public distribution.

These publication files are excluded from the package-wide MIT and CC BY 4.0 grants above. Hosting permission does not grant an additional reuse license; existing copyright notices and applicable rights remain in force. [Publication metadata](publication/artifacts.json) records the exact files, sizes and SHA-256 hashes.

## Third-party material and prior releases

External dependencies, model weights and referenced publications retain their own licenses and terms. Model weights are not distributed here. These notices do not purport to relicense third-party rights or grant rights beyond those controlled by the licensor.

v1.3 adds license and citation metadata to the existing reproducibility package. Earlier release tags, archives, notes and attachments remain unchanged. Their historical “license unselected” statements describe those release snapshots; this document records the subsequent author-approved licensing for the package's software and research content. No experimental artifact, scientific result or sealed human judgment was modified for licensing.
