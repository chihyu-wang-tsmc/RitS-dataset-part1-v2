RitS manuscript materials

Right into the Saddle: Stereochemistry-Aware Generation of Molecular Transition States
Filipp Nikitin, Dylan M. Anstine, Olexandr Isayev

Contents
--------
rgd1_chembl_extended.h5   Released GFN2-xTB transition-state dataset (1,687,236 records).
rits.ckpt               Original GFN2-xTB model used for the diverse-reaction and selectivity examples.
rits_finetuned.ckpt     GFN2-xTB model fine-tuned on the TSDiff/Grambow benchmark.
rits_tsdiff.ckpt        Model trained only on the TSDiff/Grambow benchmark.
selectivity/           Compressed UMA selectivity results.
reactions/             Small runnable reaction inputs and original reference structures.
RUN_CHECKPOINTS.md      Commands and preprocessing settings for all three checkpoints.
DATASET.txt            Dataset structure and provenance.
manifest.json          File inventory, source identities and validation information.
SHA256SUMS             Checksums for verifying this folder.

Models
------
Clone https://github.com/isayevlab/RitS and follow its installation instructions.
Copy or link the three checkpoint files into that repository's data/ directory.
Run the commands in RUN_CHECKPOINTS.md from the RitS repository root.
The dataset HDF5 file is needed for data processing/training, not for inference.

The documentation was committed in RitS as 52bd510d687de957fea79e72b7506363ce858e2a.
All three checkpoints passed strict loading and a 25-step CPU sampling check using
committed code. This confirms inference compatibility, not chemical validity of
an individual generated guess. Original and fine-tuned checkpoints use
--kekulize --add_stereo; the benchmark-only checkpoint uses neither flag.
The legacy ts1x_rits.ckpt is a different file and must not be substituted for
rits_tsdiff.ckpt. TSDiff/Grambow and Transition1x are distinct datasets.

Selectivity
-----------
Extract selectivity/uma_results.tar.gz into a working directory and read its
README and status metadata before using the geometries or energies. Geometry
files use angstrom; the energy tables declare units. The compact archive retains
geometries and lightweight numerical evidence needed to interpret them.

The UMA archive contains all 109 successful pathways from seven reaction cases,
including eight successful Hajos pathways out of ten attempts in each channel.
It includes TS and optimized endpoint geometries, full IRC trajectories,
electronic energies, frequencies, thermal data and the selected-path mapping.
Hajos rankings/free energies use 293.15 K. Source identifiers and ranks are
recorded so that later calculations can be matched to the correct UMA input.

Verification
------------
From this directory run: sha256sum -c SHA256SUMS

Code and data attribution
-------------------------
The RitS source repository includes its code license and third-party notices.
The HDF5 dataset includes an RGD-1 starting subset, ChEMBL3D-derived enumeration,
and model-guided augmentation; see DATASET.txt for source citations. The code
license does not by itself specify a license for the dataset or model weights.
