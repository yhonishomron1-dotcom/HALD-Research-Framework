# HALD Research Framework

## Version 0.2 | Experimental Research Framework

**Author:** Yhoni Hilton Shomron  
**Project:** HALD Research Framework  
**Version:** 0.2  
**Status:** Active Development | Not Frozen  
**Language:** Python  
**Research Type:** Computational Modelling and Synthetic-Agent Simulation

---

## 1. Project Overview

HALD is an experimental computational research framework designed to support structured investigations using synthetic-agent models.

The project provides Python-based experimental scripts, statistical reporting tools, automated testing, and research documentation.

HALD is intended to support reproducible computational research through clearly defined experiments, recorded predictions, statistical analysis, and transparent reporting.

**Important:** HALD uses synthetic agents. Its simulation outputs must not be interpreted as evidence about actual historical individuals, their motivations, decisions, or behaviour.

Version 0.2 remains under development and has not been frozen as a final research implementation.

---

## 2. Research Objectives

The principal objectives of HALD are to:

1. Develop a reproducible computational research framework.
2. Investigate behaviour within controlled synthetic-agent simulations.
3. Establish transparent experimental procedures.
4. Compare results across defined experimental configurations.
5. Apply statistical analysis to generated experimental outputs.
6. Document predictions before formal evaluation.
7. Support independent review and methodological refinement.
8. Produce structured research reports.
9. Prepare the framework for a future frozen experimental protocol.

The framework is intended as a research demonstrator rather than a validated historical or predictive system.

---

## 3. Research Methodology

HALD follows a structured computational workflow.

### Experimental Design

Experiments are implemented using Python scripts and synthetic-agent configurations.

The experimental framework supports the generation and recording of simulation outputs for subsequent analysis.

### Statistical Evaluation

Statistical reporting is handled through `report_stats.py`.

Separate analysis modes are available for:

- Version 0.1 experimental results
- Review experiments
- Judgement experiments

### Research Documentation

Registered research predictions are maintained in `predictions.md`.

This provides a documented reference against which subsequent experimental findings can be assessed.

### Reporting

The reporting workflow uses `make_report.py` to generate research reporting outputs.

Results should be interpreted within the assumptions, limitations, and experimental conditions of the synthetic-agent model.

---

## 4. Repository Structure

The principal project files include:

| File | Description |
|------|-------------|
| `README.md` | Project documentation and usage instructions |
| `requirements.txt` | Python package dependencies |
| `experiments.py` | Experimental simulation script |
| `review_experiment.py` | Review experiment script |
| `judgement.py` | Judgement experiment script |
| `report_stats.py` | Statistical reporting utility |
| `make_report.py` | Research report generation script |
| `predictions.md` | Registered research predictions |
| `HALD_0.3_Freeze_Protocol.pdf` | Draft protocol for a future research freeze |

Experimental scripts produce saved CSV outputs for subsequent examination and analysis.

Additional files may be introduced as the framework develops.

---

## 5. Installation

### Requirements

- Python
- pip
- Project dependencies listed in `requirements.txt`

### Install Dependencies

Clone or download the repository.

Open a terminal in the project directory and execute:

```bash
pip install -r requirements.txt
```

This installs the Python dependencies required by the project.

---

## 6. Automated Testing

HALD includes a pytest-based testing workflow.

Run the available tests using:

```bash
python -m pytest -q
```

The `-q` option enables concise test output.

Tests should be executed before interpreting experimental results or preparing research reports.

A successful test run confirms that the executed tests passed. It does not independently establish the scientific validity of the model.

---

## 7. Running Experiments

The repository includes three principal experimental scripts.

### Main Experiments

```bash
python experiments.py
```

### Review Experiments

```bash
python review_experiment.py
```

### Judgement Experiments

```bash
python judgement.py
```

These scripts generate experimental data and save CSV outputs.

The resulting data can be examined using the statistical reporting tools.

---

## 8. Statistical Analysis

HALD provides separate statistical reporting modes.

### Version 0.1 Analysis

```bash
python report_stats.py v01
```

### Review Analysis

```bash
python report_stats.py review
```

### Judgement Analysis

```bash
python report_stats.py judgement
```

These commands support the examination of results from the corresponding experimental workflows.

Statistical conclusions must remain consistent with the experimental design, available observations, and assumptions of the analysis.

---

## 9. Research Report Generation

Generate the project research report using:

```bash
python make_report.py
```

The reporting script supports the preparation of structured research outputs.

Reports should distinguish between:

- Experimental observations
- Statistical findings
- Model assumptions
- Interpretations
- Methodological limitations
- Questions requiring further investigation

No claim of historical validity should be inferred solely from synthetic-agent simulation results.

---

## 10. Recommended Execution Workflow

The following commands provide a practical project workflow.

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Run Automated Tests

```bash
python -m pytest -q
```

### Step 3: Run Experimental Scripts

```bash
python experiments.py
python review_experiment.py
python judgement.py
```

### Step 4: Generate Statistical Summaries

```bash
python report_stats.py v01
python report_stats.py review
python report_stats.py judgement
```

### Step 5: Generate Research Report

```bash
python make_report.py
```

Review the resulting outputs before drawing conclusions.

---

## 11. Registered Research Predictions

Research predictions are documented in:

```text
predictions.md
```

This file serves as the reference for registered predictions associated with the research framework.

Maintaining predictions separately from experimental results supports transparency and helps distinguish prior expectations from interpretations developed after observing results.

Changes to predictions should be documented clearly.

---

## 12. Version 0.3 Freeze Protocol

The repository includes:

```text
HALD_0.3_Freeze_Protocol.pdf
```

This document contains a draft plan for a future research freeze.

**The protocol is not currently finalised.**

Version 0.2 remains an active development version.

Any future freeze should clearly identify:

- The exact code version
- Experimental configurations
- Registered predictions
- Analysis procedures
- Software dependencies
- Data and output specifications
- Criteria for interpreting results
- Known limitations

A frozen research version should provide a stable reference for reproducibility and independent evaluation.

---

## 13. Scientific Scope and Limitations

HALD is a synthetic-agent computational research framework.

Its outputs represent behaviour generated under specified modelling assumptions.

### Important Limitations

1. Synthetic agents are not historical individuals.
2. Simulation behaviour does not establish historical motivations.
3. Statistical associations do not automatically demonstrate causation.
4. Model outcomes depend on experimental assumptions and implementation.
5. Reproducibility does not establish external validity.
6. Experimental findings require appropriate interpretation.
7. The framework has not been established as a validated historical prediction system.

The research should not be presented as reconstructing the thoughts, intentions, or decisions of actual historical people.

### Research Integrity Statement

**Results produced by HALD are evidence about the behaviour of the implemented synthetic model under its experimental conditions. They are not evidence about historical people.**

This distinction is fundamental to the project's scientific interpretation.

---

## 14. Reproducibility

Reproducibility is an important objective of HALD.

Researchers should document:

- Python environment and dependency versions
- Experimental parameters
- Random seeds, where applicable
- Input data and assumptions
- Generated CSV outputs
- Statistical analysis procedures
- Code revisions
- Research predictions

Experimental results should be associated with the corresponding software version and configuration.

Where stochastic processes are used, repeated runs may be necessary to characterise variability.

---

## 15. Development Status

| Component | Status |
|-----------|--------|
| HALD Version 0.2 | Active development |
| Synthetic-agent framework | Experimental |
| Main experiment script | Included |
| Review experiment script | Included |
| Judgement experiment script | Included |
| Statistical reporting utility | Included |
| Research report generator | Included |
| Registered predictions | Documented |
| Version 0.3 freeze protocol | Draft |
| Final research validation | Not established |

The inclusion of scripts and documentation does not imply that all experiments have been independently verified.

---

## 16. Future Development

Potential future development areas include:

- Refinement of experimental configurations
- Expanded automated testing
- Improved statistical validation
- Enhanced reproducibility documentation
- Independent review of modelling assumptions
- More comprehensive research reporting
- Finalisation of the Version 0.3 freeze protocol

Future modifications should preserve the distinction between experimental observations and claims supported by external evidence.

---

## 17. Author

**Yhoni Hilton Shomron**

Independent computational research and scientific modelling.

Research interests include:

- Computational modelling
- Synthetic-agent simulation
- Statistical analysis
- Artificial intelligence
- Reproducible scientific computing
- Research methodology

---

## 18. Research Disclaimer

HALD is provided as an experimental research framework.

It is not a validated historical reconstruction system, a clinical decision-support system, or an operational prediction platform.

All findings must be evaluated within the limitations of the synthetic model and the experimental methods employed.

The author makes no claim that simulated behaviour accurately represents the decisions or motivations of historical individuals.

---

## 19. Project Version

**HALD Research Framework**

Version: `0.2`

Status: `Not Frozen`

Future planned protocol: `HALD 0.3 Freeze Protocol`

---

**© 2026 Yhoni Hilton Shomron**

*HALD Research Framework | Computational Research and Synthetic-Agent Modelling*
