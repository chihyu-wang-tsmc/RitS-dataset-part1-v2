RitS reaction examples

Six diverse reaction classes (amide hydrolysis, carbamate formation, click cycloaddition, Diels-Alder, epoxidation, esterification), the five-step Hajos cycle, and fourteen selectivity channel inputs. examples.json preserves the atom-mapped explicit-H reaction strings from the repository commands or validated selectivity definitions. No large optimization runs or renderings are included.

From an installed RitS environment:
  python reactions/run_example.py --list
  python reactions/run_example.py --repo /path/to/RitS --example amide --output amide.xyz
  python reactions/run_example.py --repo /path/to/RitS --example selectivity/cpd_mvk/endo --n-samples 10 --output endo.xyz

The default checkpoint is ../rits.ckpt (the original GFN2-xTB-trained model) relative to this reactions folder. --ckpt can select another compatible original-model checkpoint; use the repository's checkpoint-specific instructions for the benchmark models, which have different configurations/features. --device cpu is available. This generates new structures, not deterministic reproductions of stored samples. No optimization or IRC is run by this helper.

original_cmd.sh preserves the source scripts for provenance. The portable Hajos step2 input corrects the unchanged C4-bound hydrogen label from map16 in the legacy product to map17, matching the reactant; the correction is recorded in examples.json and changes no connectivity or stereochemistry. Their repository-relative output paths and legacy directory spellings are unchanged; use run_example.py for portable commands. original_generated.xyz and hajos_cycle/geometries retain the original sampled/reference coordinate files exactly; these are not newly generated release tests. Source mapping and hashes are in source_manifest.json.
