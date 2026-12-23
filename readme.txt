This README.txt file was generated on 20261201 by Filipp Nikitin


-------------------
GENERAL INFORMATION
-------------------

1. Title of Dataset:
RitS: Transition-State Dataset, Pretrained Models, and Reaction Pathway Data


2. Author Information
Authors in citation order: Filipp Nikitin; Dylan M. Anstine; Olexandr Isayev.

First Author Contact Information
    Name: Filipp Nikitin
    Institution: Carnegie Mellon University; Ray and Stephanie Lane Computational
        Biology Department and Department of Chemistry
    Address: Pittsburgh, Pennsylvania 15213, United States
    Email: fnikitin@alumni.cmu.edu
    Phone Number: N/A
    ORCID: https://orcid.org/0000-0002-1157-9471

Corresponding Author Contact Information
    Name: Olexandr Isayev
    Institution: Carnegie Mellon University; Ray and Stephanie Lane Computational
        Biology Department and Department of Chemistry
    Address: Pittsburgh, Pennsylvania 15213, United States
    Email: olexandr@olexandrisayev.com
    Phone Number: N/A
    ORCID: https://orcid.org/0000-0001-7581-8497

Author Contact Information
    Name: Dylan M. Anstine
    Institution: Michigan State University; Department of Chemical Engineering
        and Materials Science
    Address: East Lansing, Michigan 48824, United States
    Email: anstined@msu.edu
    Phone Number: N/A
    ORCID: https://orcid.org/0000-0002-4458-7080


---------------------
DATA & FILE OVERVIEW
---------------------

Directory of Files:
   A. Filename: RitS/data/rgd1_chembl_extended.h5
      Short description: GFN2-xTB dataset containing 1,687,236 reactant,
      transition-state, and product geometry records.

   B. Filename: RitS/data/rits.ckpt
      Short description: Original GFN2-xTB-trained RitS model used for the
      diverse-reaction and selectivity examples.

   C. Filename: RitS/data/rits_finetuned.ckpt
      Short description: GFN2-xTB-pretrained RitS model fine-tuned on the
      TSDiff/Grambow benchmark.

   D. Filename: RitS/data/rits_tsdiff.ckpt
      Short description: RitS model trained only on the TSDiff/Grambow benchmark.

   E. Filename: RitS/data/ts1x/processed/
      Short description: Processed benchmark graph datasets: train_h.pt,
      val_h.pt, and test_h.pt.

   F. Filename: RitS/data/Transition1x/wb97xd3/
      Short description: Reference structures, reaction CSV, and feature dictionary.

   G. Filename: RitS/data/reactions/
      Short description: Runnable reaction inputs, example runner, original
      commands, reference geometries, and source provenance.

   H. Filename: RitS/data/selectivity/uma_results.tar.gz
      Short description: UMA-S-1.2 geometries and numerical results for
      109 successful pathways from seven reactions and 14 competing channels.

   I. Filename: RitS/data/README.txt, DATASET.txt, and RUN_CHECKPOINTS.md
      Short description: Release overview, dataset schema and provenance,
      and checkpoint-specific installation and usage instructions.

   J. Filename: RitS/data/manifest.json and RitS/data/SHA256SUMS
      Short description: Release provenance, recorded checkpoint validation,
      file inventory, and checksums for the files listed therein.


Additional Notes on File Relationships, Context, or Content:
This README.txt is at the deposit top level, next to the RitS/ folder. All paths
above are relative to that level. RitS/ contains 45 files totaling approximately
23.24 GB; the main HDF5 file is approximately 22.12 GB.

The large HDF5 training dataset, TSDiff/Grambow benchmark, and Transition1x
reference data are distinct resources. The HDF5 file is needed for dataset
processing and training, but is not needed for inference with released models.

Documentation Note:
RitS/data/README.txt provides the release overview. DATASET.txt describes the
HDF5 schema and provenance. RUN_CHECKPOINTS.md gives commands and preprocessing
settings for all three models. The reactions directory and selectivity archive
include their own documentation and checksums.

To verify the release checksum list, run from the deposit top level:
    cd RitS/data
    sha256sum -c SHA256SUMS


File Naming Convention:
- *.h5: HDF5 dataset grouped by total atom count.
- *.ckpt: PyTorch/Lightning model checkpoint.
- train_h.pt, val_h.pt, test_h.pt: processed benchmark partitions.
- *.xyz: molecular coordinates in angstrom; files may contain multiple frames.
- *.csv: tabular data with column names in the first row.
- *.json: reaction definitions, metadata, or provenance.
- *.pkl: serialized Python feature dictionary.
- *.tar.gz: compressed archive; extract before accessing its contents.
- SHA256SUMS: SHA-256 checksums and relative file paths.


------------------------------------------------------
DATA DESCRIPTION FOR: RitS/data/rgd1_chembl_extended.h5
------------------------------------------------------

1. Number of variables:
8 arrays per total-atom-count group.

2. Number of cases/rows:
1,687,236 records across all groups.

3. Missing data codes:
No missing-data code is specified in the source documentation. Zero charge means
a neutral system; zero bond order means no bond.

4. Variable List

    A. Name: _id
       Description: Source identifier, shape (N,), fixed-length byte string.

    B. Name: numbers
       Description: Atomic numbers including explicit hydrogens, shape (N, A).

    C. Name: charge
       Description: Net system charge in elementary-charge units, shape (N,).

    D. Name: r_coord
       Description: Reactant coordinates in angstrom, shape (N, A, 3).

    E. Name: ts_coord
       Description: Transition-state coordinates in angstrom, shape (N, A, 3).

    F. Name: p_coord
       Description: Product coordinates in angstrom, shape (N, A, 3).

    G. Name: bmat_r
       Description: Reactant chemical bond-order matrices, shape (N, A, A).

    H. Name: bmat_p
       Description: Product chemical bond-order matrices, shape (N, A, A).

N is the number of records in a group; A is its total atom count. Arrays share
atom order within each record. Bond matrices contain source chemical bond
orders; model-specific preprocessing is described in DATASET.txt.

The dataset contains 121,085 retained RGD-1 records, 302,952 records from initial
ChEMBL3D enumeration, and 1,263,199 records from model-guided augmentation.
Total atom counts span 4-51; heavy-atom counts span 3-35; net charges span -4 to +2.
Elements present: H, B, C, N, O, F, Si, P, S, Cl, Br, and I.
There is no train/validation/test split field in this HDF5 file.


-------------------------------------------
DATA DESCRIPTION FOR: RitS/data/rits*.ckpt
-------------------------------------------

1. Number of variables:
N/A (serialized model parameters and checkpoint metadata).

2. Number of cases/rows:
Three model checkpoints.

3. Missing data codes:
N/A.

4. Variable List

    A. Name: rits.ckpt
       Description: Original GFN2-xTB-trained model.

    B. Name: rits_finetuned.ckpt
       Description: GFN2-xTB pretraining followed by benchmark fine-tuning.

    C. Name: rits_tsdiff.ckpt
       Description: Benchmark-only model.

Use the configuration and preprocessing settings in RUN_CHECKPOINTS.md.
The original and fine-tuned models use --kekulize --add_stereo; the benchmark-only
model uses neither flag and uses scripts/conf/ts1x_rits.yaml.


-------------------------------------------------
DATA DESCRIPTION FOR: Benchmark and reference data
-------------------------------------------------

1. Number of variables:
N/A for serialized graph/feature objects and XYZ files.
The reference CSV has two columns: AAM and ea.

2. Number of cases/rows:
Three processed benchmark partitions. The reference CSV contains 23,922 rows.

3. Missing data codes:
No missing-data code is specified in the accompanying source documentation.

4. Variable List

    A. Name: RitS/data/ts1x/processed/train_h.pt, val_h.pt, test_h.pt
       Description: Processed benchmark graph partitions.

    B. Name: RitS/data/Transition1x/wb97xd3/feat_dict.pkl
       Description: Serialized feature dictionary.

    C. Name: RitS/data/Transition1x/wb97xd3/raw_data/wb97xd3_ts.xyz
       Description: Reference molecular structures.

    D. Name: RitS/data/Transition1x/wb97xd3/raw_data/wb97xd3_fwd_rev_chemprop.csv
       Description: AAM reaction representations and the source ea target.
       Units and preprocessing follow the source data and repository code;
       the CSV header does not specify an energy unit.


------------------------------------------
DATA DESCRIPTION FOR: RitS/data/reactions/
------------------------------------------

1. Number of variables:
N/A (JSON definitions, Python/shell scripts, and XYZ geometry files).

2. Number of cases/rows:
25 runnable reaction definitions in examples.json.

3. Missing data codes:
N/A.

4. Variable List

    A. Name: examples.json
       Description: Reaction inputs covering diverse reaction classes,
       Hajos-cycle steps, and competing selectivity channels.

    B. Name: run_example.py
       Description: Portable interface for listing and sampling examples.

    C. Name: source_manifest.json
       Description: Source mapping and provenance.

    D. Name: original_cmd.sh, original_generated.xyz, hajos_cycle/geometries/*.xyz
       Description: Original commands and reference geometries retained in
       reaction-specific subdirectories. Coordinates are in angstrom.

See the reaction README for usage and input details.


---------------------------------------------------------
DATA DESCRIPTION FOR: RitS/data/selectivity/uma_results.tar.gz
---------------------------------------------------------

1. Number of variables:
Multiple geometry arrays and energy/frequency/thermal tables; field definitions
are provided in the archive README and table headers.

2. Number of cases/rows:
109 successful pathways from seven reactions and 14 competing channels;
327 stationary points, with multiple IRC frames per pathway.

3. Missing data codes:
See the archive's table definitions and status metadata for unavailable values.

4. Variable List

    A. Name: ts.xyz, r.xyz, p.xyz
       Description: Transition-state and relaxed endpoint coordinates in angstrom.

    B. Name: irc.xyz, irc_energies.csv
       Description: IRC trajectories and electronic energies in eV.

    C. Name: transition_states.csv
       Description: Electronic energies in eV/hartree, reduced RRHO free energies,
       temperatures, selection flags, and relative file paths.

    D. Name: stationary_points.csv, stationary_points.json
       Description: Stationary-point energies, spectra, and classifications.

    E. Name: selectivity_comparisons.csv
       Description: Seven right-minus-left free-energy comparisons, experimental
       estimates, source references, and selected-path mappings.

    F. Name: vibrational_input.npz
       Description: Transition-state coordinates, atomic numbers, masses,
       and vibrational frequencies.

The archive README defines G_reduced and the thermochemical conventions.
Hajos comparisons use 293.15 K. The archive also includes checksums and
validate_rrho.py for checking the stored RRHO calculations.


--------------------------
METHODOLOGICAL INFORMATION
--------------------------

1. Software-specific information:

Name: RitS and Python dataset-access tools
Version: Checkpoint compatibility validated with RitS code commit
    95adca1431f3d0f593242f404017ac48aed4c854; release documentation commit
    52bd510d687de957fea79e72b7506363ce858e2a.
System Requirements: Python with the RitS repository dependencies. CPU inference
    is supported; CUDA inference requires a compatible NVIDIA GPU. HDF5 readers
    such as h5py can read the training dataset by group or chunk.
Open Source? (Y/N): Y (RitS repository: MIT; third-party notices are included).
Executable URL: N/A (Python source and scripts)
Source Repository URL: https://github.com/isayevlab/RitS
Developer: RitS project authors and contributors
Product URL: https://github.com/isayevlab/RitS
Software source components: PyTorch, PyTorch Geometric, Lightning, RDKit,
    OmegaConf, einops, h5py, and NumPy. The archive's validate_rrho.py also uses ASE.

Additional Notes:
Installation and checkpoint commands are in the source repository and
RUN_CHECKPOINTS.md; manifest.json records the compatibility-check package versions.

The training dataset was constructed using GFN2-xTB (xtb 6.7.1) and pysisyphus
1.0.0. Selectivity refinement used Sella with the UMA-S-1.2 potential. Methods
and citations are provided in the associated article and selectivity archive.


2. Equipment-specific information:

Manufacturer: NVIDIA
Model: Four L40S GPUs used for model training.
Embedded Software / Firmware Name: N/A
Embedded Software / Firmware Version: N/A
Additional Notes: Computational resources included Expanse at SDSC and Bridges-2
    at PSC through ACCESS allocation CHE200122.


3. Date of data collection:
Individual computation dates are not recorded in the documented HDF5 schema.
The release manifest is dated 20261030.


-------------------------------
RELATED WORK, FUNDING, AND REUSE
-------------------------------

Associated article:
Nikitin, F.; Anstine, D. M.; Isayev, O. Right into the Saddle:
Stereochemistry-Aware Generation of Molecular Transition States. JACS Au.
https://doi.org/10.1021/jacsau.6c01298

Source references:
- RGD-1: https://doi.org/10.1038/s41597-023-02043-z
- ChEMBL3D/LoQI: https://doi.org/10.26434/chemrxiv-2025-k4h7v/v3
- TSDiff/Grambow benchmark: https://doi.org/10.1038/s41467-023-44629-6
- Transition1x: https://doi.org/10.1038/s41597-022-01870-w
- Source code and usage: https://github.com/isayevlab/RitS

Funding and computational support:
- NSF Center for Computer-Assisted Synthesis (C-CAS), CHE-2202693.
- ACCESS allocation CHE200122 (Expanse at SDSC and Bridges-2 at PSC), supported
  by NSF awards 2138259, 2138286, 2138307, 2137603, and 2138296.
- NVIDIA Academic Grant Program: GPU support for Dylan M. Anstine.

License:
See the license selected for this KiltHub deposit and the source attributions
in DATASET.txt. The RitS repository provides its code license and notices.
