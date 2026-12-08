# Leveling Survey Verifier

A lightweight Python script to calculate elevation changes and verify closure errors for leveling survey data against allowable tolerances.

## Features
- Computes height difference ($\Delta H = \sum BS - \sum FS$) and calculated elevation from CSV survey legs
- Calculates closure error in millimeters (`mm`)
- Checks whether error stays within the allowable tolerance ($k \sqrt{S_{\text{km}}}$)

## Usage
```bash
python leveling_check.py
