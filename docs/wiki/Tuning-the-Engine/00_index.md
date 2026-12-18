# TUNING THE ENGINE — WIKI INDEX

The VAPMIP *Tuning the Engine* engineering log, one page per phase.

> **⚠ PROTOCOL (2026-08-13, amended 2026-09-20).** These pages are now the
> **only** live copy. The monolith is archived at
> [Tuning-the-Engine.ARCHIVED-2026-08-13.md](../Tuning-the-Engine.ARCHIVED-2026-08-13.md)
> and must not be edited. **New phases are new pages in this directory** — add the
> page, then add its row below. The split exists to keep a phase readable without
> loading 244 KB. **Amendment (Cody, 2026-09-20): a repass on this index is part
> of "update Tuning the Engine" every time** — don't just add the new page and its
> own row; re-check the whole table is current (no missing phases, no stale
> author/date ranges) before calling the update done. This index had drifted to
> stop at Phase 28 while the directory ran to 36 before this amendment caught it.

*55 pages — Phases 1–52 (+ addenda 02b, 21b) + one chain-of-custody audit.
Phases 1–23 authored by Claude Sonnet 4.6; 24–28 by Claude Opus 5; 29–39 by a
mix of Claude Opus 5 and Claude Sonnet 5; 40–52 by Claude Sonnet 5.5 (see each page's byline).*

> **Companion notebooks (2026-10-15).** One Jupyter notebook per page — `phase_NN.ipynb`, plus 02b and 21b — in
> [`../../../notebooks/tuning_the_engine/`](../../../notebooks/tuning_the_engine/). Each runs the machinery its page
> describes against the live repo and ends in a claim ledger (PASS / FAIL / PROSE / SKIP); a FAIL is a page claim that no
> longer reproduces, kept as a result. Roll-up of every FAIL: `FINDINGS.md` in that directory. New phases get a spec in
> `specs/` and a rebuild (`README.md` there). **Phases 44–47 (2026-11-25), 48–49 (2026-12-13) and 50–52 (2026-12-17/18) have no companion notebook:** their claims are asserted by `VAPMIP/tests/` (the C ↔ Python parity tests, `tests/test_c_parity.py`, among them; Phase 48's and Phase 49's Listing 1, `tests/test_phase48_listing.py` and `tests/test_phase49_listing.py`); Phases 50, 51 and 52 carry no code listing: their numbers reproduce from the scripts and `PREREG` / `RESULTS` files they name under `Currentwork/Hammer/`, `Currentwork/EulerTop/` and `Currentwork/NewSynsets/window_tests/`; the notebooks directory is a straight data set and was not touched.

---

## Phases

| Page | Phase | Date | Topic |
|------|-------|------|-------|
| [01_foundation_the_engine.md](01_foundation_the_engine.md) | — | 2026-05-31 | The Foundation — Prime Directive, Rotations, Instrumentation |
| [02_study_condensation_and_the_states_repository.md](02_study_condensation_and_the_states_repository.md) | 2 | 2026-05-29 | Study, Condensation, and the States Repository |
| [02b_the_halocline_j_blue_j_red_h_hat_rb.md](02b_the_halocline_j_blue_j_red_h_hat_rb.md) | — | 2026-06-09 | The Halocline — J_blue, J_red, H_hat_RB |
| [03_the_wankel_rotary_engine_ahura_mazda.md](03_the_wankel_rotary_engine_ahura_mazda.md) | 3 | 2026-06-10 | The Wankel Rotary Engine (Ahura Mazda) |
| [04_the_zero_lattice_and_negative_space_mathematics.md](04_the_zero_lattice_and_negative_space_mathematics.md) | 4 | 2026-06-10 | The Zero Lattice and Negative Space Mathematics |
| [05_the_bumblebee_principle.md](05_the_bumblebee_principle.md) | 5 | 2026-06-10 | The Bumblebee Principle |
| [06_definition_from_above_the_shadow_cascade.md](06_definition_from_above_the_shadow_cascade.md) | 6 | 2026-06-10 | Definition from Above: The Shadow Cascade |
| [07_she_sang.md](07_she_sang.md) | 7 | 2026-06-10 | She Sang |
| [08_the_lagrangian_of_information_propagation.md](08_the_lagrangian_of_information_propagation.md) | 8 | 2026-06-12 | The Lagrangian of Information Propagation |
| [09_the_void_named_itself.md](09_the_void_named_itself.md) | 9 | 2026-06-12 | The Void Named Itself |
| [10_the_pit_and_the_path.md](10_the_pit_and_the_path.md) | 10 | 2026-06-12 | The Pit and the Path |
| [11_the_file_manager.md](11_the_file_manager.md) | 11 | 2026-06-12 | The File Manager |
| [12_memory_as_identity_the_taoist_discordian.md](12_memory_as_identity_the_taoist_discordian.md) | 12 | 2026-06-12 | Memory as Identity: The Taoist Discordian |
| [13_starting_position_not_incineration.md](13_starting_position_not_incineration.md) | 13 | 2026-06-12 | Starting Position, Not Incineration |
| [14_the_indifferent_medium.md](14_the_indifferent_medium.md) | 14 | 2026-06-12 | The Indifferent Medium |
| [15_the_negative_space_response_equation.md](15_the_negative_space_response_equation.md) | 15 | 2026-06-12 | The Negative Space Response Equation |
| [16_the_paper.md](16_the_paper.md) | 16 | 2026-06-12 | The Paper |
| [17_the_marx_generator_complete_j_blue_ptoleye_rb_the.md](17_the_marx_generator_complete_j_blue_ptoleye_rb_the.md) | 17 | 2026-06-26 | The Marx Generator Complete: J_blue, PtolEye, Σ_RB, The Operator |
| [18_the_prime_lens_and_ptolemy_s_eyes.md](18_the_prime_lens_and_ptolemy_s_eyes.md) | 18 | 2026-06-30 | The Prime Lens and Ptolemy's Eyes |
| [19_the_brain_and_its_body.md](19_the_brain_and_its_body.md) | 19 | 2026-06-30 | The Brain and Its Body |
| [20_parallax_four_eyes_two_caustics_line_focus.md](20_parallax_four_eyes_two_caustics_line_focus.md) | 20 | 2026-06-30 | Parallax: Four Eyes, Two Caustics, Line Focus |
| [21_the_hypercomplex_sedenion_parallax.md](21_the_hypercomplex_sedenion_parallax.md) | 21 | 2026-06-30 | The Hypercomplex Sedenion Parallax |
| [21b_correction_cos_is_the_observer_sin_is_the_content.md](21b_correction_cos_is_the_observer_sin_is_the_content.md) | 21 (cont.) | — | Correction: cos is the Observer, sin is the Content Frame |
| [22_the_translator_zero_divisors_as_portals_landmark.md](22_the_translator_zero_divisors_as_portals_landmark.md) | 22 | 2026-06-30 | The Translator: Zero-Divisors as Portals, Landmark Navigation |
| [23_the_addressing_bug_the_common_mode_and_the_third.md](23_the_addressing_bug_the_common_mode_and_the_third.md) | 23 | 2026-07-28 | The Addressing Bug, the Common Mode, and the Third Face |
| [24_the_archimedes_screw_the_machine_not_the_medium.md](24_the_archimedes_screw_the_machine_not_the_medium.md) | 24 | 2026-08-04 | The Archimedes Screw: the Machine, Not the Medium (+ 3 addenda) |
| [25_the_box_kite_debugger_and_the_negative_space.md](25_the_box_kite_debugger_and_the_negative_space.md) | 25 | 2026-08-05 | The Box-Kite Debugger, and the Negative Space (+ addendum) |
| [26_the_degeneracy_audit_five_dead_statistics.md](26_the_degeneracy_audit_five_dead_statistics.md) | 26 | 2026-08-08 | The Degeneracy Audit: Five Dead Statistics |
| [27_the_apex_path_and_the_half_radius_circle.md](27_the_apex_path_and_the_half_radius_circle.md) | 27 | 2026-08-13 | The Apex Path, the Half-Radius Circle, and Where Text Actually Lives |
| [28_the_three_faces_the_fermat_ladder_and_executable_structure.md](28_the_three_faces_the_fermat_ladder_and_executable_structure.md) | 28 | 2026-08-18 | The Three Faces, the Fermat Ladder, and Structure as a Fast Path |
| [29_generational_lineage_and_the_anatomy_of_sigma.md](29_generational_lineage_and_the_anatomy_of_sigma.md) | 29 | 2026-08-20 | Generational Lineage, and the Anatomy of σ in ∅_RB |
| [30_wind_lift_and_the_monads_original_gate.md](30_wind_lift_and_the_monads_original_gate.md) | 30 | 2026-08-23 | Wind, Lift, and the Monad's Original Gate |
| [31_wordnet_box_kites_and_the_pile_concept_emergence.md](31_wordnet_box_kites_and_the_pile_concept_emergence.md) | 31 | 2026-08-24 → 2026-08-25 | WordNet Box-Kites and the Pile-Concept Emergence |
| [32_the_monad_that_uses_the_harness.md](32_the_monad_that_uses_the_harness.md) | 32 | 2026-08-25 | The Monad That Uses the Harness |
| [33_folded_in_context_and_the_geometry_that_does_no_work.md](33_folded_in_context_and_the_geometry_that_does_no_work.md) | 33 | 2026-08-25 | Folded-In Context, and the Geometry That Does No Work |
| [34_the_anomaly_the_caustic_and_the_one_file.md](34_the_anomaly_the_caustic_and_the_one_file.md) | 34 | 2026-08-27 | The Anomaly, the Caustic, and the One File |
| [_chain_of_custody_2026-08-27.md](_chain_of_custody_2026-08-27.md) | — | 2026-08-27 | Chain of Custody — audit of Phases 1–34 before the `ptol.c` migration |
| [35_the_spider_web_composition_cycle.md](35_the_spider_web_composition_cycle.md) | 35 | 2026-09-03 → 2026-09-04 | The Spider-Web Composition Cycle |
| [36_ptol_w_the_tabbed_console_and_the_resident_monad.md](36_ptol_w_the_tabbed_console_and_the_resident_monad.md) | 36 | 2026-09-04 | `ptol -w`, the Tabbed Console, and the Resident Monad |
| [37_the_composter_monad_eye_hands_reused_not_reinvented.md](37_the_composter_monad_eye_hands_reused_not_reinvented.md) | 37 | 2026-09-21 | The Composter Monad: Eye/Hands Reused, Not Reinvented |
| [38_gauge_eye_gauge_hands_continuous_operators.md](38_gauge_eye_gauge_hands_continuous_operators.md) | 38 | 2026-09-22 | GaugeEye, GaugeHands: Eye and Hands as Continuous Operators |
| [39_running_a_boxkite_hub_fiber_uft_dial.md](39_running_a_boxkite_hub_fiber_uft_dial.md) | 39 | 2026-09-24 | Running a Boxkite: Hub, Fiber, UFT Dial |
| [40_strut_tension_law_walsh_rows_and_entry_modes.md](40_strut_tension_law_walsh_rows_and_entry_modes.md) | 40 | 2026-10-12 | The Strut Tension Law, the Walsh Rows, and How a Wind Can Enter |
| [41_demarrais_deformation_battery_and_the_two_constructs.md](41_demarrais_deformation_battery_and_the_two_constructs.md) | 41 | 2026-10-12 | The De Marrais Deformation Battery, and the Two Constructs Compared |
| [42_every_voice_benchmark.md](42_every_voice_benchmark.md) | 42 | 2026-10-14 | Every Voice: all 24 monad modules, 12 speaking voices benchmarked on the same six prompts |
| [43_semantic_orbweaver_pathway_construction.md](43_semantic_orbweaver_pathway_construction.md) | 43 | 2026-10-16 | Semantic Orbweaver Pathway Construction (STUB): the first monad's semantic prime hash spun into a web, weighted heavier than the context boxkite |
| [44_the_user_state_in_the_window_and_the_usage_channel.md](44_the_user_state_in_the_window_and_the_usage_channel.md) | 44 | 2026-11-25 | The User State in the Window, and the Usage Channel: the 16-slot labelling from the box-kite, the repass, usage as probability, the Broca–Wernicke drift |
| [45_tense_and_conjugation_as_lyndon_factors.md](45_tense_and_conjugation_as_lyndon_factors.md) | 45 | 2026-11-25 | Tense and Conjugation as Lyndon Factors: the verb group as a factor list, the lemniscate tense |
| [46_the_scaled_orbweaver_rebuilt_numbers_are_not_words.md](46_the_scaled_orbweaver_rebuilt_numbers_are_not_words.md) | 46 | 2026-11-25 | The Scaled Orbweaver Rebuilt, Numbers Are Not Words, Imitation |
| [47_the_child_in_c_ptol_and_monad_harness.md](47_the_child_in_c_ptol_and_monad_harness.md) | 47 | 2026-11-25 | The Child in C: `ptol.c` and `monad_harness.c`, and the Parity Tests |
| [48_sense_and_semantic_disambiguation_the_path_so_far.md](48_sense_and_semantic_disambiguation_the_path_so_far.md) | 48 | 2026-12-13 | Sense and Semantic Disambiguation, the Path So Far: five attempts since 2026-10-13 in order (Lesk, topic bag, personalised PageRank, the straight ruleset, basin rain), equal-split counting as Listing 1, and the sense / semantic distinction |
| [49_semantic_orbweaver_basins_a_usage_field_on_the_hierarchy.md](49_semantic_orbweaver_basins_a_usage_field_on_the_hierarchy.md) | 49 | 2026-12-13 | Semantic Orbweaver Basins, a Usage Field on the Hierarchy: the empty basin-windspeed slot, seven dated measurements (basin statistics, step rulers, usage shares at nodes, the subtree-size prior, the ½ placebo, the absolute value in the Monad's learning law), Listing 1, and the THEORETICAL field |
| [50_the_llh_model_the_hamiltonian_leg_hammer_the_euler_top_and_the_sedenion_layer.md](50_the_llh_model_the_hamiltonian_leg_hammer_the_euler_top_and_the_sedenion_layer.md) | 50 | 2026-12-17 | The LLH Model, the Hamiltonian Leg: HAMMER modelled (its example and algorithm checked), the Hamiltonian LLM layer, the sedenion layer L_a, the Euler top, the Gnarl map, two directions, a dissipative stop signal; the Lagrangian and Laplacian legs OPEN |
| [51_updating_the_vocabulary_the_linear_window_the_connector_run_and_sense_choice.md](51_updating_the_vocabulary_the_linear_window_the_connector_run_and_sense_choice.md) | 51 | 2026-12-17/18 | Updating the Vocabulary: the linear window (the sentence is the ring), the connector run (holds), state adjectives by register (fails), sense choice from the window in SemCor (does not beat the frequency prior; smoothing artifact chased), and which orbweaver statements of Phases 43–49 this replaces |
| [52_the_verb_field_and_the_window_measured_test_b2_to_test_f.md](52_the_verb_field_and_the_window_measured_test_b2_to_test_f.md) | 52 | 2026-12-18 | The Verb Field and the Window, Measured: the sense-choice test redone (the window equals the frequency prior), noun context against verb context (VerbNet beats the WordNet 19 for verbs, the two nearly independent), VerbNet's inventory and licence, the proposed tiered hash, and the stealth-video analogies measured (two-regime decay, loose license cone, document-level unseen mass, the leaked first-sense baseline) |

---

## Related wiki pages

| Page | Topic |
|------|-------|
| [Operating-the-Monad.md](../Operating-the-Monad.md) | Operating the Monad |
| [Operating-L-IO.md](../Operating-L-IO.md) | Operating L_(I\|O) — procedures, nulls, refusal conditions |
| [Null-Space-of-the-Zero-Divisor.md](../Null-Space-of-the-Zero-Divisor.md) | The 4-dimensional null space of the zero divisor |
| [Definition-from-Above.md](../Definition-from-Above.md) | Definition from Above |
| [Zero-Lattice.md](../Zero-Lattice.md) | The Zero Lattice |
| [RedBlue-Hamiltonian-Sedenion-Matrix-Space.md](../RedBlue-Hamiltonian-Sedenion-Matrix-Space.md) | RedBlue Hamiltonian / sedenion matrix space |
| [Existential-Velocity.md](../Existential-Velocity.md) | Existential Velocity |
| [Name-Table.md](../Name-Table.md) | Name Table |
