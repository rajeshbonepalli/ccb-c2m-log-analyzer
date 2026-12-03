# CC&B / C2M Error Log Analyzer

A lightweight log triage tool built for **Oracle Utilities Customer Care and Billing (CC&B)**, **Customer to Meter (C2M)**, and **Meter Data Management (MDM)**.

It parses Oracle Utilities Application Framework (OUAF) logs (`spl_web.log`, `spl_service.log`, and batch thread logs), stitches multi-line Java stack traces, masks dynamic 10-digit OUAF IDs to group identical failures, pinpoints failing `com.splwg.cm` custom classes, and maps errors to actionable troubleshooting steps.

## Features
* **Smart OUAF Normalization:** Collapses thousands of repetitive errors across different Accounts/Persons/IMDs into unique root-cause groups while preserving OUAF `(Category, Number)` message codes.
* **Custom Code Pinpointing:** Automatically extracts the top `com.splwg.cm` class and line number from deep Java stack traces.
* **Dual Execution Modes:**
  * **CLI Mode (`cli.py`):** Zero external dependencies (Python 3 standard library only). Run directly on Linux app/batch servers against `$SPLOUTPUT`.
  * **Web UI (`app.py`):** Interactive Streamlit dashboard with filtering, stack trace inspection, and CSV export.

---

## Quick Start

### Option A: Server CLI Mode (Zero Dependencies)
Run directly on your Linux server where Python 3 is installed:

```bash
# Analyze service logs and print summary to terminal
python3 cli.py /path/to/sploutput/spl_service*.log

# Test with the included sample log and export to CSV
python3 cli.py samples/sample_spl_service.log --csv report.csv
```

### Option B: Local Web Dashboard (Streamlit)
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Launch the web app:
   ```bash
   streamlit run app.py
   ```

---

## Customizing Rules
Add your project's custom `CM` message numbers or specific integration errors in `analyzer/rules.py` under `TROUBLESHOOTING_RULES`.
