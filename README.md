# DWSIM-Based ML Surrogate Modeling

## 1. Project Overview

This project develops and validates machine-learning surrogate models for a
benzene–toluene distillation process simulated using DWSIM.

The project workflow is:

DWSIM simulation → Dataset generation → Data analysis/validation →
ML model training → Model comparison → Final XGBoost models →
Sensitivity validation with DWSIM → Results

The final surrogate models predict four process outputs from seven process
operating variables.

---

## 2. Project Files

Keep the following files in the same project folder:

```text
Project/
│
├── Data_Analysis.ipynb
├── Model_train_validate.ipynb
├── DW_Dataset_final.csv
├── DWSIM_ML_Surrogate_Modeling_Report.pdf
├── DWSIM_ML_Results_Summary.pdf
└── README.md
```

### File descriptions

- `Data_Analysis.ipynb`
  - Performs exploratory data analysis and dataset validation.
  - Checks structure, data types, missing values, duplicates, distributions,
    correlations and physical consistency.

- `Model_train_validate.ipynb`
  - Main machine-learning notebook.
  - Trains Polynomial + Ridge, XGBoost and ANN models.
  - Performs model comparison, hyperparameter tuning, cross-validation,
    evaluation and sensitivity validation.
  - Contains the final independent single-output XGBoost models.

- `DW_Dataset_final.csv`
  - DWSIM-generated dataset used for machine-learning model development.
  - Contains 7 input variables and 4 output variables.

- `DWSIM_ML_Surrogate_Modeling_Report.pdf`
  - Concise project report covering methodology, dataset generation,
    modeling, validation, physical consistency and conclusion.

- `DWSIM_ML_Results_Summary.pdf`
  - Separate summary of the final model, performance metrics, sample
    predictions and important observations.

---

## 3. Input Variables

The dataset contains seven process inputs:

1. `Feed_T_K`
2. `Feed_P_kPa`
3. `Benzene_Fraction`
4. `Number_of_Stages`
5. `Feed_Stage`
6. `Reflux_Ratio`
7. `Bottoms_withdrawal_rate_kg_s`

## 4. Output Variables

The four predicted outputs are:

1. `xD_Benzene`
2. `xB_Benzene`
3. `Condenser_Duty_kW`
4. `Reboiler_Duty_kW`

---

## 5. Requirements

Use Python 3.9 or a compatible newer Python 3 environment.

Install the required packages using:

```bash
pip install numpy pandas matplotlib seaborn scikit-learn xgboost tensorflow jupyter
```

If TensorFlow installation differs on your operating system, install the
appropriate TensorFlow package for your Python environment before running the
ANN section.

---

## 6. How to Run the Project

### Step 1 — Create a project folder

Create one folder and place all project files inside it.

Example:

```text
DWSIM_ML_Project/
```

### Step 2 — Open a terminal in the project folder

```bash
cd path/to/DWSIM_ML_Project
```

### Step 3 — Start Jupyter Notebook

Run:

```bash
jupyter notebook
```

Alternatively, if you use JupyterLab:

```bash
jupyter lab
```

### Step 4 — Run Data Analysis

Open:

```text
Data_Analysis.ipynb
```

Run the notebook from top to bottom:

**Kernel → Restart Kernel and Run All**

This notebook performs dataset analysis and validation before ML modeling.

### Step 5 — Run Model Training and Validation

Open:

```text
Model_train_validate.ipynb
```

Run:

**Kernel → Restart Kernel and Run All**

This notebook performs:

- Data preprocessing
- Train/test split
- Polynomial + Ridge modeling
- XGBoost modeling
- ANN modeling
- Model comparison
- Single-output XGBoost development
- Hyperparameter tuning
- 5-fold cross-validation
- Test-set evaluation
- Sensitivity analysis
- DWSIM behaviour validation

---

## 7. Important Execution Order

For a clean reproduction of the project, use this order:

```text
1. DWSIM Dataset
       ↓
2. Data_Analysis.ipynb
       ↓
3. Model_train_validate.ipynb
       ↓
4. Final model metrics
       ↓
5. Sensitivity / DWSIM validation
```

The CSV dataset must be available in the same folder as the notebooks, or the
CSV path in the notebook must be updated.

---

## 8. Reproducibility

The final ML workflow uses a fixed train/test split with:

```python
test_size = 0.20
random_state = 42
```

The final single-output XGBoost models use 5-fold cross-validation during
hyperparameter optimization.

For reproducible results:

- Keep the final CSV unchanged.
- Keep `random_state=42`.
- Do not change the input/output column order.
- Run the notebook from a fresh kernel.
- Use the same Python/library environment where possible.

After opening the final notebook, use:

```text
Kernel → Restart Kernel and Run All
```

to verify that the complete workflow runs from beginning to end.

---

## 9. Final Model

The selected final model is:

**Independent single-output XGBoost regression**

A separate XGBoost model is trained for each output:

```text
7 inputs → XGBoost → xD Benzene

7 inputs → XGBoost → xB Benzene

7 inputs → XGBoost → Condenser Duty

7 inputs → XGBoost → Reboiler Duty
```

The final models are selected based on:

- Cross-validation performance
- Test-set R²
- Test-set MSE
- Train/test performance
- Sensitivity analysis
- Comparison with DWSIM process behaviour

---

## 10. Final Reported Performance

The final notebook reports approximately:

| Output | CV R² | Train R² | Test R² |
|---|---:|---:|---:|
| xD Benzene | 0.8563 | 0.9469 | 0.8708 |
| xB Benzene | 0.9990 | 0.9995 | 0.9995 |
| Condenser Duty | 0.9988 | ~1.0000 | 0.9992 |
| Reboiler Duty | 0.9982 | ~1.0000 | 0.9988 |

xD Benzene is the most challenging target, while xB Benzene and the two duty
outputs show very high predictive performance.

---

## 11. DWSIM Validation

The project also performs sensitivity validation by changing selected
operating variables while keeping other conditions fixed.

The ML predictions are compared with DWSIM behaviour to determine whether the
surrogate model reproduces the expected process trends.

The surrogate should be used within the operating domain represented by the
DWSIM-generated dataset. Predictions outside this domain should be treated as
extrapolation and require additional DWSIM simulations for validation.

---


## 6A. How to Run the Complete Project

### A. Open the DWSIM File

1. Install and open **DWSIM** on the computer.
2. Open the supplied benzene–toluene distillation flowsheet file.
3. Verify that the flowsheet contains the required feed/material streams,
   distillation column, product streams and spreadsheet object.
4. Open **Script Manager** from DWSIM.
5. Select/use the **IronPython interpreter**, because the data-generation
   script depends on DWSIM's scripting environment.
6. Open the supplied data-generation `.py` script in Script Manager.

The DWSIM flowsheet and the data-generation script must be used inside DWSIM.
The data-generation script is not intended to be executed as a normal
standalone Python program.

### B. Run the Data-Generation Code

1. Open the input spreadsheet associated with the DWSIM flowsheet.
2. Ensure that the required input columns are available:

```text
Feed_T_K
Feed_P_kPa
Benzene_Fraction
Number_of_Stages
Feed_Stage
Reflux_Ratio
Bottoms_withdrawal_rate_kg_s
```

3. Run the IronPython data-generation script from DWSIM Script Manager.
4. The script reads the selected operating conditions from the spreadsheet.
5. It applies the values to the DWSIM feed and distillation-column
   specifications.
6. The column is solved for each case.
7. Valid simulation results are collected and written to the spreadsheet.
8. Save/export the resulting spreadsheet data as:

```text
DW_Dataset_final.csv
```

**Important:** A new execution does not have to produce the same rows as
`DW_Dataset_final.csv`. Different valid operating-condition combinations and
DWSIM results are acceptable. The generated data must retain the required
seven inputs, four outputs, valid operating ranges and physical consistency.

### C. Analyse the Generated Dataset

After generating or updating the CSV:

1. Place `DW_Dataset_final.csv` in the same folder as the notebooks.
2. Open:

```text
Data_Analysis.ipynb
```

3. Restart the kernel.
4. Run all cells from beginning to end.
5. Check:
   - Dataset shape
   - Column names
   - Data types
   - Missing values
   - Duplicate rows
   - Input/output ranges
   - Correlations
   - Distributions
   - Physical consistency

Only use validated DWSIM records for ML training.

### D. Train the Machine-Learning Models

Open:

```text
Model_train_validate.ipynb
```

Before running:

1. Confirm that `DW_Dataset_final.csv` is available in the expected path.
2. Confirm that the input and output column names match the dataset.
3. Restart the notebook kernel.
4. Run the notebook from the first cell using **Run All**.

The notebook performs:

```text
Load dataset
    ↓
Select X and y
    ↓
Train/test split
    ↓
Data scaling where required
    ↓
Polynomial + Ridge
    ↓
XGBoost
    ↓
ANN
    ↓
Model comparison
    ↓
Final single-output XGBoost models
    ↓
Hyperparameter tuning
    ↓
5-fold cross-validation
    ↓
Test-set evaluation
    ↓
Sensitivity analysis
    ↓
DWSIM behaviour validation
```

The final XGBoost stage develops separate models for:

- `xD_Benzene`
- `xB_Benzene`
- `Condenser_Duty_kW`
- `Reboiler_Duty_kW`

### E. Reproduce the Reported Results

To reproduce the project results as closely as possible:

1. Use the supplied `DW_Dataset_final.csv`.
2. Do not replace the final dataset with a newly generated dataset.
3. Open `Data_Analysis.ipynb`.
4. Restart the kernel and select **Run All**.
5. Open `Model_train_validate.ipynb`.
6. Restart the kernel and select **Run All**.
7. Keep the train/test split settings unchanged:

```python
test_size = 0.20
random_state = 42
```

8. Keep the final model settings and cross-validation procedure unchanged.
9. Allow the hyperparameter-search cells to complete.
10. Compare the resulting R² and MSE values with the values reported in
    `DWSIM_ML_Results_Summary.pdf`.

The expected final model is **independent single-output XGBoost**, with separate
models for the four process outputs.

### F. Reproducing the Exact Supplied Dataset vs Reproducing the Method

There are two different reproduction cases:

**Reproducing the supplied ML results**

Use the supplied:

```text
DW_Dataset_final.csv
```

and run the notebooks with the documented settings. This is the recommended
method for reproducing the reported model metrics.

**Generating a new dataset**

Run the DWSIM IronPython data-generation script again. The resulting dataset
does not need to be identical to `DW_Dataset_final.csv`. It is considered a
valid new dataset if the DWSIM simulations are successfully calculated and
the required inputs, outputs, operating ranges and physical-validity
requirements are satisfied.

Therefore:

```text
Exact reported ML results
        ↓
Use supplied DW_Dataset_final.csv

New DWSIM dataset
        ↓
Run data-generation script
        ↓
Validate with Data_Analysis.ipynb
        ↓
Retrain Model_train_validate.ipynb
```

## 12. Troubleshooting

### CSV file not found

If you get:

```text
FileNotFoundError
```

make sure the CSV is in the same folder as the notebook, or update the path
used in `pd.read_csv()`.

Example:

```python
df = pd.read_csv("DW_Dataset_final.csv")
```

### Module not found

For an error such as:

```text
ModuleNotFoundError: No module named 'xgboost'
```

install the missing package:

```bash
pip install xgboost
```

Similarly:

```bash
pip install pandas numpy matplotlib seaborn scikit-learn tensorflow
```

### ANN/TensorFlow issue

If only the ANN section fails but the Polynomial and XGBoost sections work,
check that TensorFlow is installed correctly for the Python version being
used.

### Different final metrics

If the results differ from the reported results:

1. Confirm that the same final CSV is being used.
2. Confirm `random_state=42`.
3. Restart the kernel.
4. Run the notebook from the first cell using **Run All**.
5. Check that old experimental cells or manually changed parameters have not
   been used.

---

## 13. Recommended Way to Reproduce the Final Results

For evaluation/submission, the recommended procedure is:

```text
Open Data_Analysis.ipynb
        ↓
Restart Kernel
        ↓
Run All
        ↓
Open Model_train_validate.ipynb
        ↓
Restart Kernel
        ↓
Run All
        ↓
Check final model metrics
        ↓
Check sensitivity/DWSIM validation
```

Do not modify the final dataset, model parameters or train/test split before
reproducing the reported results.

---

## 14. Project Objective

The final objective is to develop a computationally efficient ML surrogate
capable of reproducing DWSIM distillation outputs within the defined operating
range.

The surrogate is intended for rapid prediction, process analysis, sensitivity
studies and as a foundation for future process optimization.

## 5A. DWSIM Data Generation Method

The dataset is generated directly inside **DWSIM Script Manager using the
IronPython interpreter**.

The required operating-condition data are provided through a DWSIM
spreadsheet. The data-generation script reads the selected input columns from
the spreadsheet, applies those values to the benzene–toluene distillation
flowsheet, runs the DWSIM calculation, validates the result, and collects the
required output columns.

### Data-generation workflow

```text
DWSIM Spreadsheet
        ↓
Select required input columns
        ↓
DWSIM Script Manager
        ↓
IronPython Interpreter
        ↓
Set DWSIM operating conditions
        ↓
Run / solve distillation column
        ↓
Check convergence and physical validity
        ↓
Extract output variables
        ↓
Write results to spreadsheet
        ↓
DW_Dataset_final.csv
```

### Input columns selected from the spreadsheet

The following seven columns are used as ML inputs:

1. `Feed_T_K` — Feed temperature (K)
2. `Feed_P_kPa` — Feed pressure (kPa)
3. `Benzene_Fraction` — Benzene mole fraction in the feed
4. `Number_of_Stages` — Number of distillation stages
5. `Feed_Stage` — Feed-stage location
6. `Reflux_Ratio` — Reflux ratio
7. `Bottoms_withdrawal_rate_kg_s` — Bottoms withdrawal rate (kg/s)

### Outputs collected from DWSIM

The generated process outputs are:

1. `xD_Benzene` — Benzene mole fraction in the distillate
2. `xB_Benzene` — Benzene mole fraction in the bottoms
3. `Condenser_Duty_kW` — Condenser duty (kW)
4. `Reboiler_Duty_kW` — Reboiler duty (kW)

### Important: generated data need not be identical

The dataset generated by the script **does not need to be identical to
`DW_Dataset_final.csv`**.

`DW_Dataset_final.csv` is one validated dataset generated from the DWSIM
flowsheet. Running the data-generation script again can produce different
valid operating-condition combinations and therefore different output values.

For example, a new execution may contain different:

- Feed temperatures
- Feed pressures
- Benzene fractions
- Stage counts
- Feed-stage locations
- Reflux ratios
- Bottoms withdrawal rates
- DWSIM output values

This is expected and does not mean the data-generation procedure is
incorrect.

What should remain consistent is:

- The same benzene–toluene DWSIM process/flowsheet
- The same seven required input columns
- The same four required output columns
- Physically meaningful operating conditions
- Successful/valid DWSIM calculations
- Valid composition values
- Correct bottoms-flow specification
- Appropriate operating ranges
- Only validated simulation cases being used for ML

Therefore, **row-for-row matching with `DW_Dataset_final.csv` is not required**.

### DWSIM validation

For each case, the script applies the selected spreadsheet inputs to the
DWSIM flowsheet and solves the column. The resulting case is checked for
successful calculation and required process outputs before it is accepted
into the generated dataset.

The generated dataset should subsequently be checked using
`Data_Analysis.ipynb` before being used for machine learning.

### Relationship to the ML workflow

```text
DWSIM Spreadsheet
        ↓
IronPython Data-Generation Script
        ↓
Validated DWSIM Dataset
        ↓
Data_Analysis.ipynb
        ↓
Model_train_validate.ipynb
        ↓
Final XGBoost Surrogate Models
```

The final ML surrogate should be used within the operating domain represented
by the generated DWSIM dataset. If the operating domain is changed
substantially, additional DWSIM simulations should be generated and validated
before retraining the ML models.


## Project Folder Structure

The submitted project folder is organized as follows:

```text
DWSIM surrogate model project/
│
├── all scripts/notebooks/
│   ├── Data_Analysis.ipynb
│   ├── Model_train_validate.ipynb
│   └── DWSIM data-generation script(s)
│
├── DWSIM_Dataset_final.csv
├── DWSIM_ML_Results_Summary.pdf
├── DWSIM_ML_Surrogate_Report.pdf
├── plots and visual representation/
├── project.dwxmz
└── README.md
```

### Important Note About the Provided Dataset

> **The dataset generated by the data-generation script may not be identical
> to the provided `DWSIM_Dataset_final.csv`.**

`DWSIM_Dataset_final.csv` is the dataset used for the reported ML results.
The data-generation script generates simulation cases through DWSIM, and a
new execution can produce different valid operating-condition combinations
and corresponding DWSIM outputs.

Therefore, differences between a newly generated dataset and the supplied
`DWSIM_Dataset_final.csv` are **expected** and do not by themselves indicate
an error.

For reproducing the **reported ML results exactly/as closely as possible**,
use the supplied:

```text
DWSIM_Dataset_final.csv
```

For generating a **new dataset**, run the DWSIM IronPython data-generation
script. The new dataset should then be validated using `Data_Analysis.ipynb`
before training the models.

The following should remain consistent even when the generated rows differ:

- Benzene–toluene DWSIM flowsheet/process
- Seven required input variables
- Four required output variables
- Defined operating ranges
- DWSIM convergence/validity checks
- Physical consistency requirements
- Valid records used for ML training
