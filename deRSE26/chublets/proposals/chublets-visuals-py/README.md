# Scripts of the revised figures (14 December 2026)

These are the versions of the `chublets-visuals` scripts (`py/`) that produced the figures of the revised paper. They belong to the repository `chublets-software/chublets-visuals` and need its other modules (`model_graphics.py`, `visuals_utils.py`, `captions.py`, `model_data.py`, fonts). Copy them into `py/` there and run, for example, `python py\step_class_tree.py`.

| Script | Figure in the paper | Output in `../../out/` |
|---|---|---|
| `step_efforts.py` | Figure 2, community efforts as equal parts | `chublets-community-efforts.png/.svg` |
| `step_class_tree.py` | Figure 4, Class and Property directly below software | `class-tree.png/.svg` |
| `step_interplay.py` | Figure 6, components, dashed links to Wikidata | `chublets-interplay.png/.svg` |
| `step_curation.py` | Figure 7, import and curation | `chublets-curation.png/.svg` |
| `step_repository_export.py` | Figure 11, all versions 0.17.4, text centred | `chublets-repository-export.png` |
| `four_steps.py` | shared box function, new option `vcenter` | – |

The PNG files in `../../out/` are the white copies used in the paper.

## Revision round 14.12.2026 (Figures 5/7 of the paper)
`step_interplay_v4.py` and `step_curation_v4.py` redraw the interplay and curation figures in three columns (larger text at print size); `step_pipeline_ab.py` joins both to one figure with panels A and B (output `out/chublets-pipeline-ab.png`, in the paper as `img/fig_pipeline.png`).
