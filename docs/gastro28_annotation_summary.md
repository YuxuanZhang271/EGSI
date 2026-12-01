# Gastro28 sparse context annotation inventory

- Generated: `2026-11-30T11:39:13.665230+00:00`
- Dataset root: `/run/media/yuxuanzhang/yuxuazha/Datasets/Gastro28`
- Cases scanned: **28**
- Context JSON clips: **697 / 697 valid**
- Context frames found under `context_frames/<clip>/`: **11152**
- Per-context frame counts: `{16: 697}`
- Clips with non-empty action annotation: **689**
- Clips with non-empty intent annotation: **460**
- Clips with non-empty tissue-state annotation: **216**
- Phase records: **727** (48 clips have no phase label; 77 have multiple phase labels)

> **Interpretation boundary:** this is a sparse, descriptive inventory of the available Gastro28 context annotations. The labels describe selected recorded clips; they do not establish a complete procedure chronology, a clinical guideline, task completion, or an optimal action. The summary does not inspect or copy the images.

## Collection method

The collector scans every `S<number>/context/*.json`, reads the paired `S<number>/context_frames/<context-stem>/*.jpg` filenames, and records phase names, annotation-field coverage, clip-center time, and visible-label names. It keeps references relative to the dataset root rather than duplicating frame data; the optional JSON manifest lists every paired frame path. Case IDs are used as provided by the dataset.

## Phase-level descriptive summary

Counts below are annotated context clips carrying a phase label, not duration or prevalence in the full operation. Action-related verbs/device names and anatomy terms are simple text matches in annotation strings; they are not independently verified.

| Phase label | Clips | Cases | Annotation text themes (clip count) | Anatomy mentions (clip count) |
|---|---:|---:|---|---|
| Common hepatic dissection | 198 | 27 | retract (162), separate/dissect (157), irrigate/absorb (55), clean/remove (51), lift (35) | Common hepatic artery (102), Left gastric vein (79), Left gastric artery (40), Pancreas (32), Proper hepatic artery (23) |
| Coronary vein division | 58 | 19 | separate/dissect (35), retract (33), clip/hem-o-lok (26), irrigate/absorb (15), cut/divide (9) | Left gastric vein (54), Pancreas (12), Left gastric artery (11), Common hepatic artery (11), Stomach (4) |
| Duodenum transection | 11 | 9 | cut/divide (5), staple (5), clean/remove (4), grasp/hold (2), irrigate/absorb (2) | Duodenum (7), Stomach (6), Duodenal stump (3), Pancreas (1), Gallbladder (1) |
| Hepatic artery dissection | 122 | 25 | retract (96), separate/dissect (84), irrigate/absorb (38), clip/hem-o-lok (27), cut/divide (26) | Proper hepatic artery (73), Common hepatic artery (35), Right gastric artery (34), Right gastric vein (18), Lesser omentum (15) |
| Hepatic artery exposure | 155 | 27 | retract (108), separate/dissect (100), lift (31), irrigate/absorb (21), place (19) | Proper hepatic artery (46), Common hepatic artery (44), Right gastric artery (42), Pancreas (29), Stomach (21) |
| Ligament incision | 32 | 17 | separate/dissect (18), retract (15), cut/divide (14), lift (13), clean/remove (3) | Lesser omentum (21), Proper hepatic artery (8), Pancreas (7), Right gastric artery (6), Liver (5) |
| Right gastric division | 151 | 27 | retract (119), separate/dissect (100), clip/hem-o-lok (53), irrigate/absorb (26), cut/divide (25) | Right gastric artery (112), Right gastric vein (31), Proper hepatic artery (28), Common hepatic artery (20), Pancreas (15) |

**Coverage snapshot:** the most frequently tagged phases in this sparse set are Common hepatic dissection (198), Hepatic artery exposure (155), Right gastric division (151), Hepatic artery dissection (122). This is a count of labeled context clips, not a measure of phase duration, frequency in a target population, or a recommended procedural order.


### What the labels describe

Across available action strings, the most frequently matched verbs and anatomy names are shown above. The table should be read as a summary of annotation wording only. It does not prescribe an order or say that one observed demonstration is correct.

### Visibility fields

| Field | Marked checked | Non-empty note |
|---|---:|---:|
| smoke | 25 | 24 |
| bleeding | 85 | 84 |
| occlusion | 16 | 17 |

## Per-case coverage

`Phase counts` are counts of context clips carrying each phase label, ordered by descending count. `Example frame` points to the first available paired context frame and is not embedded in this report.

| Case | Context clips | Context frames | Action notes | Intent notes | Phase counts | Example frame |
|---|---:|---:|---:|---:|---|---|
| S01 | 25 / 25 | 400 | 25 | 16 | Common hepatic dissection: 16, Ligament incision: 4, Right gastric division: 4, Hepatic artery exposure: 3, Hepatic artery dissection: 2 | `S01/context_frames/000000/000000.jpg` |
| S02 | 25 / 25 | 400 | 23 | 20 | Common hepatic dissection: 14, Hepatic artery exposure: 6, Right gastric division: 3, Hepatic artery dissection: 2 | `S02/context_frames/000000/000000.jpg` |
| S03 | 25 / 25 | 400 | 25 | 23 | Hepatic artery dissection: 10, Hepatic artery exposure: 8, Common hepatic dissection: 4, Duodenum transection: 3, Right gastric division: 3, Coronary vein division: 1 | `S03/context_frames/000000/000000.jpg` |
| S04 | 25 / 25 | 400 | 25 | 17 | Common hepatic dissection: 10, Hepatic artery exposure: 5, Hepatic artery dissection: 4, Right gastric division: 2, Duodenum transection: 1 | `S04/context_frames/000000/000000.jpg` |
| S05 | 25 / 25 | 400 | 24 | 23 | Common hepatic dissection: 7, Hepatic artery dissection: 7, Hepatic artery exposure: 5, Right gastric division: 3, Coronary vein division: 2 | `S05/context_frames/000000/000000.jpg` |
| S06 | 23 / 23 | 368 | 23 | 18 | Common hepatic dissection: 10, Coronary vein division: 6, Hepatic artery exposure: 4, Right gastric division: 4, Ligament incision: 1 | `S06/context_frames/000000/000000.jpg` |
| S07 | 25 / 25 | 400 | 24 | 18 | Common hepatic dissection: 14, Right gastric division: 6, Ligament incision: 4, Hepatic artery dissection: 3, Duodenum transection: 1, Hepatic artery exposure: 1 | `S07/context_frames/000000/000000.jpg` |
| S08 | 25 / 25 | 400 | 25 | 21 | Common hepatic dissection: 11, Hepatic artery exposure: 8, Right gastric division: 5, Coronary vein division: 3, Hepatic artery dissection: 1 | `S08/context_frames/000000/000000.jpg` |
| S09 | 25 / 25 | 400 | 25 | 19 | Right gastric division: 9, Common hepatic dissection: 7, Hepatic artery dissection: 5, Hepatic artery exposure: 4, Coronary vein division: 1, Ligament incision: 1 | `S09/context_frames/000000/000000.jpg` |
| S10 | 25 / 25 | 400 | 24 | 21 | Hepatic artery dissection: 10, Right gastric division: 8, Common hepatic dissection: 5, Coronary vein division: 2, Hepatic artery exposure: 2 | `S10/context_frames/000000/000000.jpg` |
| S11 | 25 / 25 | 400 | 25 | 22 | Hepatic artery exposure: 11, Common hepatic dissection: 7, Hepatic artery dissection: 5, Coronary vein division: 3, Right gastric division: 2, Duodenum transection: 1, Ligament incision: 1 | `S11/context_frames/000000/000000.jpg` |
| S12 | 25 / 25 | 400 | 24 | 18 | Hepatic artery dissection: 8, Right gastric division: 5, Hepatic artery exposure: 4, Common hepatic dissection: 2, Duodenum transection: 1 | `S12/context_frames/000000/000000.jpg` |
| S14 | 25 / 25 | 400 | 25 | 12 | Duodenum transection: 1, Right gastric division: 1 | `S14/context_frames/000000/000000.jpg` |
| S15 | 25 / 25 | 400 | 25 | 24 | Hepatic artery exposure: 8, Common hepatic dissection: 6, Hepatic artery dissection: 5, Right gastric division: 3, Coronary vein division: 2, Ligament incision: 2 | `S15/context_frames/000000/000000.jpg` |
| S16 | 25 / 25 | 400 | 25 | 11 | Hepatic artery dissection: 10, Common hepatic dissection: 9, Hepatic artery exposure: 6, Right gastric division: 3, Ligament incision: 2, Coronary vein division: 1 | `S16/context_frames/000000/000000.jpg` |
| S17 | 25 / 25 | 400 | 25 | 14 | Coronary vein division: 10, Right gastric division: 9, Common hepatic dissection: 4, Hepatic artery dissection: 3, Hepatic artery exposure: 3, Duodenum transection: 1, Ligament incision: 1 | `S17/context_frames/000000/000000.jpg` |
| S18 | 24 / 24 | 384 | 24 | 10 | Right gastric division: 12, Common hepatic dissection: 8, Hepatic artery exposure: 3, Ligament incision: 2, Coronary vein division: 1 | `S18/context_frames/000000/000000.jpg` |
| S19 | 25 / 25 | 400 | 25 | 14 | Right gastric division: 8, Hepatic artery dissection: 7, Common hepatic dissection: 6, Hepatic artery exposure: 3, Coronary vein division: 2, Ligament incision: 2 | `S19/context_frames/000000/000000.jpg` |
| S20 | 25 / 25 | 400 | 25 | 11 | Right gastric division: 13, Common hepatic dissection: 6, Hepatic artery exposure: 4, Coronary vein division: 2, Hepatic artery dissection: 2, Ligament incision: 1 | `S20/context_frames/000000/000000.jpg` |
| S21 | 25 / 25 | 400 | 23 | 10 | Hepatic artery exposure: 16, Common hepatic dissection: 5, Right gastric division: 4, Hepatic artery dissection: 2, Coronary vein division: 1 | `S21/context_frames/000000/000000.jpg` |
| S22 | 25 / 25 | 400 | 25 | 9 | Hepatic artery exposure: 13, Coronary vein division: 5, Common hepatic dissection: 4, Right gastric division: 3, Ligament incision: 2, Hepatic artery dissection: 1 | `S22/context_frames/000000/000000.jpg` |
| S23 | 25 / 25 | 400 | 25 | 17 | Right gastric division: 9, Common hepatic dissection: 7, Coronary vein division: 6, Hepatic artery dissection: 2, Hepatic artery exposure: 2, Ligament incision: 2, Duodenum transection: 1 | `S23/context_frames/000000/000000.jpg` |
| S27 | 25 / 25 | 400 | 25 | 18 | Hepatic artery exposure: 7, Common hepatic dissection: 5, Hepatic artery dissection: 5, Coronary vein division: 4, Right gastric division: 4, Ligament incision: 1 | `S27/context_frames/000000/000000.jpg` |
| S28 | 25 / 25 | 400 | 25 | 14 | Right gastric division: 9, Hepatic artery exposure: 7, Hepatic artery dissection: 6, Common hepatic dissection: 3 | `S28/context_frames/000000/000000.jpg` |
| S29 | 25 / 25 | 400 | 25 | 13 | Common hepatic dissection: 10, Right gastric division: 4, Coronary vein division: 3, Hepatic artery exposure: 2, Hepatic artery dissection: 1, Ligament incision: 1 | `S29/context_frames/000000/000000.jpg` |
| S30 | 25 / 25 | 400 | 25 | 17 | Hepatic artery dissection: 12, Right gastric division: 5, Hepatic artery exposure: 4, Coronary vein division: 3, Common hepatic dissection: 2, Ligament incision: 2 | `S30/context_frames/000000/000000.jpg` |
| S31 | 25 / 25 | 400 | 25 | 13 | Common hepatic dissection: 9, Hepatic artery exposure: 9, Hepatic artery dissection: 7, Ligament incision: 3 | `S31/context_frames/000000/000000.jpg` |
| S33 | 25 / 25 | 400 | 25 | 17 | Right gastric division: 10, Common hepatic dissection: 7, Hepatic artery exposure: 7, Hepatic artery dissection: 2, Duodenum transection: 1 | `S33/context_frames/000000/000000.jpg` |

## Case context index

Each timestamp is `clip.center` in the source video's seconds when available. Phase labels are shown in the dataset order for that context; repeated clips are retained. This sparse index is not a continuous phase timeline.

### S01

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S01/context/000000.json` | Hepatic artery exposure | yes | no | no | 16 | `S01/context_frames/000000` |
| 01:06 | `S01/context/001980.json` | Hepatic artery exposure | yes | yes | no | 16 | `S01/context_frames/001980` |
| 02:22 | `S01/context/004260.json` | Hepatic artery exposure, Ligament incision | yes | yes | no | 16 | `S01/context_frames/004260` |
| 04:27 | `S01/context/008010.json` | Ligament incision | yes | no | no | 16 | `S01/context_frames/008010` |
| 06:26 | `S01/context/011580.json` | Ligament incision, Right gastric division | yes | yes | yes | 16 | `S01/context_frames/011580` |
| 06:36 | `S01/context/011880.json` | Ligament incision, Right gastric division | yes | no | no | 16 | `S01/context_frames/011880` |
| 08:53 | `S01/context/015990.json` | Right gastric division | yes | yes | no | 16 | `S01/context_frames/015990` |
| 09:18 | `S01/context/016740.json` | Right gastric division | yes | yes | no | 16 | `S01/context_frames/016740` |
| 13:36 | `S01/context/024480.json` | Common hepatic dissection | yes | no | no | 16 | `S01/context_frames/024480` |
| 18:14 | `S01/context/032820.json` | Common hepatic dissection | yes | yes | no | 16 | `S01/context_frames/032820` |
| 19:08 | `S01/context/034440.json` | Common hepatic dissection | yes | yes | no | 16 | `S01/context_frames/034440` |
| 20:36 | `S01/context/037080.json` | Common hepatic dissection | yes | yes | no | 16 | `S01/context_frames/037080` |
| 21:06 | `S01/context/037980.json` | Common hepatic dissection | yes | yes | no | 16 | `S01/context_frames/037980` |
| 23:06 | `S01/context/041580.json` | Hepatic artery dissection | yes | yes | no | 16 | `S01/context_frames/041580` |
| 24:32 | `S01/context/044160.json` | Hepatic artery dissection, Common hepatic dissection | yes | yes | no | 16 | `S01/context_frames/044160` |
| 25:54 | `S01/context/046620.json` | Common hepatic dissection | yes | yes | no | 16 | `S01/context_frames/046620` |
| 27:01 | `S01/context/048630.json` | Common hepatic dissection | yes | yes | no | 16 | `S01/context_frames/048630` |
| 28:25 | `S01/context/051150.json` | Common hepatic dissection | yes | no | no | 16 | `S01/context_frames/051150` |
| 29:02 | `S01/context/052260.json` | Common hepatic dissection | yes | no | no | 16 | `S01/context_frames/052260` |
| 33:30 | `S01/context/060300.json` | Common hepatic dissection | yes | no | no | 16 | `S01/context_frames/060300` |
| 35:00 | `S01/context/063000.json` | Common hepatic dissection | yes | no | no | 16 | `S01/context_frames/063000` |
| 35:27 | `S01/context/063810.json` | Common hepatic dissection | yes | no | no | 16 | `S01/context_frames/063810` |
| 39:17 | `S01/context/070710.json` | Common hepatic dissection | yes | yes | yes | 16 | `S01/context_frames/070710` |
| 39:34 | `S01/context/071220.json` | Common hepatic dissection | yes | yes | yes | 16 | `S01/context_frames/071220` |
| 40:30 | `S01/context/072900.json` | Common hepatic dissection | yes | yes | yes | 16 | `S01/context_frames/072900` |

### S02

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S02/context/000000.json` | Hepatic artery exposure | no | no | no | 16 | `S02/context_frames/000000` |
| 06:03 | `S02/context/010890.json` | Hepatic artery exposure | yes | no | no | 16 | `S02/context_frames/010890` |
| 07:01 | `S02/context/012630.json` | Hepatic artery exposure | yes | yes | no | 16 | `S02/context_frames/012630` |
| 08:23 | `S02/context/015090.json` | Hepatic artery exposure | yes | yes | no | 16 | `S02/context_frames/015090` |
| 08:55 | `S02/context/016050.json` | Hepatic artery exposure | yes | yes | no | 16 | `S02/context_frames/016050` |
| 12:40 | `S02/context/022800.json` | Hepatic artery exposure | no | no | no | 16 | `S02/context_frames/022800` |
| 18:27 | `S02/context/033210.json` | Right gastric division | yes | yes | no | 16 | `S02/context_frames/033210` |
| 19:42 | `S02/context/035460.json` | Right gastric division | yes | yes | no | 16 | `S02/context_frames/035460` |
| 19:50 | `S02/context/035700.json` | Right gastric division | yes | yes | yes | 16 | `S02/context_frames/035700` |
| 24:56 | `S02/context/044880.json` | Hepatic artery dissection | yes | yes | no | 16 | `S02/context_frames/044880` |
| 25:57 | `S02/context/046710.json` | Hepatic artery dissection | yes | no | yes | 16 | `S02/context_frames/046710` |
| 32:54 | `S02/context/059220.json` | Common hepatic dissection | yes | yes | no | 16 | `S02/context_frames/059220` |
| 34:04 | `S02/context/061320.json` | Common hepatic dissection | yes | yes | no | 16 | `S02/context_frames/061320` |
| 38:35 | `S02/context/069450.json` | Common hepatic dissection | yes | yes | no | 16 | `S02/context_frames/069450` |
| 38:45 | `S02/context/069750.json` | Common hepatic dissection | yes | yes | no | 16 | `S02/context_frames/069750` |
| 46:42 | `S02/context/084060.json` | Common hepatic dissection | yes | no | no | 16 | `S02/context_frames/084060` |
| 47:14 | `S02/context/085020.json` | Common hepatic dissection | yes | yes | no | 16 | `S02/context_frames/085020` |
| 47:31 | `S02/context/085530.json` | Common hepatic dissection | yes | yes | no | 16 | `S02/context_frames/085530` |
| 47:44 | `S02/context/085920.json` | Common hepatic dissection | yes | yes | no | 16 | `S02/context_frames/085920` |
| 49:03 | `S02/context/088290.json` | Common hepatic dissection | yes | yes | no | 16 | `S02/context_frames/088290` |
| 49:27 | `S02/context/089010.json` | Common hepatic dissection | yes | yes | no | 16 | `S02/context_frames/089010` |
| 50:42 | `S02/context/091260.json` | Common hepatic dissection | yes | yes | no | 16 | `S02/context_frames/091260` |
| 53:04 | `S02/context/095520.json` | Common hepatic dissection | yes | yes | yes | 16 | `S02/context_frames/095520` |
| 58:12 | `S02/context/104760.json` | Common hepatic dissection | yes | yes | no | 16 | `S02/context_frames/104760` |
| 60:00 | `S02/context/108000.json` | Common hepatic dissection | yes | yes | no | 16 | `S02/context_frames/108000` |

### S03

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S03/context/000000.json` | Duodenum transection | yes | no | no | 16 | `S03/context_frames/000000` |
| 01:38 | `S03/context/002940.json` | Duodenum transection | yes | no | no | 16 | `S03/context_frames/002940` |
| 02:51 | `S03/context/005130.json` | Duodenum transection, Hepatic artery exposure | yes | yes | yes | 16 | `S03/context_frames/005130` |
| 08:41 | `S03/context/015630.json` | Hepatic artery exposure | yes | yes | no | 16 | `S03/context_frames/015630` |
| 10:02 | `S03/context/018060.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S03/context_frames/018060` |
| 10:34 | `S03/context/019020.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S03/context_frames/019020` |
| 11:16 | `S03/context/020280.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S03/context_frames/020280` |
| 11:24 | `S03/context/020520.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S03/context_frames/020520` |
| 11:56 | `S03/context/021480.json` | Hepatic artery exposure | yes | yes | no | 16 | `S03/context_frames/021480` |
| 14:01 | `S03/context/025230.json` | Hepatic artery exposure, Right gastric division | yes | yes | no | 16 | `S03/context_frames/025230` |
| 15:43 | `S03/context/028290.json` | Right gastric division | yes | yes | no | 16 | `S03/context_frames/028290` |
| 16:44 | `S03/context/030120.json` | Right gastric division, Hepatic artery dissection | yes | yes | no | 16 | `S03/context_frames/030120` |
| 22:00 | `S03/context/039600.json` | Hepatic artery dissection | yes | yes | no | 16 | `S03/context_frames/039600` |
| 25:49 | `S03/context/046470.json` | Hepatic artery dissection | yes | yes | no | 16 | `S03/context_frames/046470` |
| 28:33 | `S03/context/051390.json` | Hepatic artery dissection | yes | yes | no | 16 | `S03/context_frames/051390` |
| 28:59 | `S03/context/052170.json` | Hepatic artery dissection | yes | yes | no | 16 | `S03/context_frames/052170` |
| 29:13 | `S03/context/052590.json` | Hepatic artery dissection | yes | yes | no | 16 | `S03/context_frames/052590` |
| 29:23 | `S03/context/052890.json` | Hepatic artery dissection | yes | yes | no | 16 | `S03/context_frames/052890` |
| 30:57 | `S03/context/055710.json` | Hepatic artery dissection | yes | yes | no | 16 | `S03/context_frames/055710` |
| 31:47 | `S03/context/057210.json` | Hepatic artery dissection | yes | yes | no | 16 | `S03/context_frames/057210` |
| 32:40 | `S03/context/058800.json` | Hepatic artery dissection, Common hepatic dissection | yes | yes | yes | 16 | `S03/context_frames/058800` |
| 34:35 | `S03/context/062250.json` | Common hepatic dissection | yes | yes | yes | 16 | `S03/context_frames/062250` |
| 36:57 | `S03/context/066510.json` | Common hepatic dissection | yes | yes | no | 16 | `S03/context_frames/066510` |
| 38:16 | `S03/context/068880.json` | Common hepatic dissection | yes | yes | no | 16 | `S03/context_frames/068880` |
| 42:14 | `S03/context/076020.json` | Coronary vein division | yes | yes | yes | 16 | `S03/context_frames/076020` |

### S04

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S04/context/000000.json` | Duodenum transection | yes | yes | no | 16 | `S04/context_frames/000000` |
| 01:40 | `S04/context/003000.json` | — | yes | no | no | 16 | `S04/context_frames/003000` |
| 02:58 | `S04/context/005340.json` | — | yes | yes | no | 16 | `S04/context_frames/005340` |
| 06:37 | `S04/context/011910.json` | — | yes | yes | no | 16 | `S04/context_frames/011910` |
| 07:19 | `S04/context/013170.json` | — | yes | yes | no | 16 | `S04/context_frames/013170` |
| 08:03 | `S04/context/014490.json` | — | yes | yes | no | 16 | `S04/context_frames/014490` |
| 10:24 | `S04/context/018720.json` | Hepatic artery exposure | yes | no | no | 16 | `S04/context_frames/018720` |
| 10:39 | `S04/context/019170.json` | Hepatic artery exposure | yes | no | no | 16 | `S04/context_frames/019170` |
| 11:08 | `S04/context/020040.json` | Hepatic artery exposure | yes | no | no | 16 | `S04/context_frames/020040` |
| 15:43 | `S04/context/028290.json` | Hepatic artery exposure | yes | yes | no | 16 | `S04/context_frames/028290` |
| 17:05 | `S04/context/030750.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S04/context_frames/030750` |
| 21:40 | `S04/context/039000.json` | Right gastric division | yes | yes | no | 16 | `S04/context_frames/039000` |
| 22:09 | `S04/context/039870.json` | Right gastric division | yes | yes | no | 16 | `S04/context_frames/039870` |
| 25:01 | `S04/context/045030.json` | Common hepatic dissection | yes | no | no | 16 | `S04/context_frames/045030` |
| 25:16 | `S04/context/045480.json` | Common hepatic dissection | yes | yes | no | 16 | `S04/context_frames/045480` |
| 25:45 | `S04/context/046350.json` | Common hepatic dissection | yes | yes | no | 16 | `S04/context_frames/046350` |
| 26:36 | `S04/context/047880.json` | Common hepatic dissection | yes | yes | no | 16 | `S04/context_frames/047880` |
| 37:13 | `S04/context/066990.json` | Common hepatic dissection | yes | yes | yes | 16 | `S04/context_frames/066990` |
| 43:03 | `S04/context/077490.json` | Hepatic artery dissection | yes | no | no | 16 | `S04/context_frames/077490` |
| 43:14 | `S04/context/077820.json` | Hepatic artery dissection | yes | no | no | 16 | `S04/context_frames/077820` |
| 44:01 | `S04/context/079230.json` | Hepatic artery dissection, Common hepatic dissection | yes | no | no | 16 | `S04/context_frames/079230` |
| 44:34 | `S04/context/080220.json` | Hepatic artery dissection, Common hepatic dissection | yes | yes | no | 16 | `S04/context_frames/080220` |
| 45:08 | `S04/context/081240.json` | Common hepatic dissection | yes | yes | no | 16 | `S04/context_frames/081240` |
| 46:06 | `S04/context/082980.json` | Common hepatic dissection | yes | yes | yes | 16 | `S04/context_frames/082980` |
| 47:02 | `S04/context/084660.json` | Common hepatic dissection | yes | yes | no | 16 | `S04/context_frames/084660` |

### S05

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S05/context/000000.json` | — | no | no | no | 16 | `S05/context_frames/000000` |
| 04:43 | `S05/context/008490.json` | Hepatic artery exposure | yes | yes | no | 16 | `S05/context_frames/008490` |
| 06:57 | `S05/context/012510.json` | Hepatic artery exposure | yes | yes | no | 16 | `S05/context_frames/012510` |
| 08:33 | `S05/context/015390.json` | Hepatic artery exposure | yes | yes | no | 16 | `S05/context_frames/015390` |
| 13:09 | `S05/context/023670.json` | Hepatic artery exposure | yes | yes | no | 16 | `S05/context_frames/023670` |
| 13:16 | `S05/context/023880.json` | Hepatic artery exposure | yes | yes | no | 16 | `S05/context_frames/023880` |
| 26:07 | `S05/context/047010.json` | Right gastric division | yes | yes | no | 16 | `S05/context_frames/047010` |
| 26:23 | `S05/context/047490.json` | Right gastric division | yes | yes | no | 16 | `S05/context_frames/047490` |
| 26:50 | `S05/context/048300.json` | Right gastric division | yes | yes | no | 16 | `S05/context_frames/048300` |
| 29:30 | `S05/context/053100.json` | Hepatic artery dissection | yes | yes | no | 16 | `S05/context_frames/053100` |
| 33:56 | `S05/context/061080.json` | Hepatic artery dissection | yes | yes | no | 16 | `S05/context_frames/061080` |
| 34:53 | `S05/context/062790.json` | Hepatic artery dissection | yes | yes | no | 16 | `S05/context_frames/062790` |
| 35:18 | `S05/context/063540.json` | Hepatic artery dissection | yes | yes | no | 16 | `S05/context_frames/063540` |
| 37:31 | `S05/context/067530.json` | Hepatic artery dissection | yes | no | no | 16 | `S05/context_frames/067530` |
| 39:20 | `S05/context/070800.json` | Common hepatic dissection | yes | yes | no | 16 | `S05/context_frames/070800` |
| 50:24 | `S05/context/090720.json` | Common hepatic dissection | yes | yes | no | 16 | `S05/context_frames/090720` |
| 52:21 | `S05/context/094230.json` | Common hepatic dissection, Hepatic artery dissection | yes | yes | no | 16 | `S05/context_frames/094230` |
| 61:06 | `S05/context/109980.json` | Hepatic artery dissection, Common hepatic dissection | yes | yes | no | 16 | `S05/context_frames/109980` |
| 62:18 | `S05/context/112140.json` | Common hepatic dissection | yes | yes | no | 16 | `S05/context_frames/112140` |
| 64:22 | `S05/context/115860.json` | Common hepatic dissection | yes | yes | no | 16 | `S05/context_frames/115860` |
| 64:52 | `S05/context/116760.json` | Common hepatic dissection | yes | yes | no | 16 | `S05/context_frames/116760` |
| 72:36 | `S05/context/130680.json` | Coronary vein division | yes | yes | no | 16 | `S05/context_frames/130680` |
| 74:17 | `S05/context/133710.json` | Coronary vein division | yes | yes | no | 16 | `S05/context_frames/133710` |
| 75:07 | `S05/context/135210.json` | — | yes | yes | no | 16 | `S05/context_frames/135210` |
| 75:30 | `S05/context/135900.json` | — | yes | yes | no | 16 | `S05/context_frames/135900` |

### S06

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S06/context/000000.json` | Hepatic artery exposure | yes | no | yes | 16 | `S06/context_frames/000000` |
| 01:21 | `S06/context/002430.json` | Hepatic artery exposure | yes | yes | no | 16 | `S06/context_frames/002430` |
| 02:47 | `S06/context/005010.json` | Hepatic artery exposure | yes | yes | no | 16 | `S06/context_frames/005010` |
| 03:23 | `S06/context/006090.json` | Hepatic artery exposure | yes | yes | no | 16 | `S06/context_frames/006090` |
| 06:30 | `S06/context/011700.json` | Right gastric division | yes | yes | yes | 16 | `S06/context_frames/011700` |
| 06:47 | `S06/context/012210.json` | Right gastric division | yes | yes | yes | 16 | `S06/context_frames/012210` |
| 07:31 | `S06/context/013530.json` | Right gastric division | yes | yes | yes | 16 | `S06/context_frames/013530` |
| 09:41 | `S06/context/017430.json` | Right gastric division, Ligament incision | yes | no | yes | 16 | `S06/context_frames/017430` |
| 11:52 | `S06/context/021360.json` | Common hepatic dissection | yes | no | no | 16 | `S06/context_frames/021360` |
| 14:02 | `S06/context/025260.json` | Common hepatic dissection | yes | yes | no | 16 | `S06/context_frames/025260` |
| 15:14 | `S06/context/027420.json` | Common hepatic dissection | yes | yes | no | 16 | `S06/context_frames/027420` |
| 15:31 | `S06/context/027930.json` | Common hepatic dissection | yes | yes | no | 16 | `S06/context_frames/027930` |
| 16:48 | `S06/context/030240.json` | Common hepatic dissection | yes | yes | no | 16 | `S06/context_frames/030240` |
| 19:17 | `S06/context/034710.json` | Common hepatic dissection | yes | yes | no | 16 | `S06/context_frames/034710` |
| 23:10 | `S06/context/041700.json` | Common hepatic dissection | yes | yes | yes | 16 | `S06/context_frames/041700` |
| 23:36 | `S06/context/042480.json` | Common hepatic dissection | yes | yes | yes | 16 | `S06/context_frames/042480` |
| 24:13 | `S06/context/043590.json` | Common hepatic dissection | yes | yes | yes | 16 | `S06/context_frames/043590` |
| 25:46 | `S06/context/046380.json` | Common hepatic dissection, Coronary vein division | yes | yes | yes | 16 | `S06/context_frames/046380` |
| 28:49 | `S06/context/051870.json` | Coronary vein division | yes | yes | no | 16 | `S06/context_frames/051870` |
| 31:05 | `S06/context/055950.json` | Coronary vein division | yes | no | no | 16 | `S06/context_frames/055950` |
| 31:13 | `S06/context/056190.json` | Coronary vein division | yes | no | no | 16 | `S06/context_frames/056190` |
| 32:21 | `S06/context/058230.json` | Coronary vein division | yes | yes | no | 16 | `S06/context_frames/058230` |
| 32:42 | `S06/context/058860.json` | Coronary vein division | yes | yes | no | 16 | `S06/context_frames/058860` |

### S07

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S07/context/000000.json` | Duodenum transection | yes | no | no | 16 | `S07/context_frames/000000` |
| 01:30 | `S07/context/002700.json` | — | no | no | no | 16 | `S07/context_frames/002700` |
| 04:00 | `S07/context/007200.json` | Hepatic artery exposure | yes | yes | no | 16 | `S07/context_frames/007200` |
| 06:08 | `S07/context/011040.json` | Ligament incision | yes | yes | yes | 16 | `S07/context_frames/011040` |
| 06:49 | `S07/context/012270.json` | Ligament incision | yes | yes | yes | 16 | `S07/context_frames/012270` |
| 10:58 | `S07/context/019740.json` | Ligament incision, Hepatic artery dissection | yes | no | no | 16 | `S07/context_frames/019740` |
| 11:12 | `S07/context/020160.json` | Ligament incision, Hepatic artery dissection | yes | yes | no | 16 | `S07/context_frames/020160` |
| 15:30 | `S07/context/027900.json` | Hepatic artery dissection, Right gastric division | yes | yes | no | 16 | `S07/context_frames/027900` |
| 19:14 | `S07/context/034620.json` | Right gastric division | yes | yes | no | 16 | `S07/context_frames/034620` |
| 19:38 | `S07/context/035340.json` | Right gastric division | yes | yes | no | 16 | `S07/context_frames/035340` |
| 19:49 | `S07/context/035670.json` | Right gastric division | yes | yes | no | 16 | `S07/context_frames/035670` |
| 20:43 | `S07/context/037290.json` | Right gastric division, Common hepatic dissection | yes | yes | no | 16 | `S07/context_frames/037290` |
| 21:08 | `S07/context/038040.json` | Right gastric division, Common hepatic dissection | yes | no | no | 16 | `S07/context_frames/038040` |
| 21:35 | `S07/context/038850.json` | Common hepatic dissection | yes | no | no | 16 | `S07/context_frames/038850` |
| 21:43 | `S07/context/039090.json` | Common hepatic dissection | yes | no | no | 16 | `S07/context_frames/039090` |
| 26:40 | `S07/context/048000.json` | Common hepatic dissection | yes | yes | no | 16 | `S07/context_frames/048000` |
| 27:16 | `S07/context/049080.json` | Common hepatic dissection | yes | yes | no | 16 | `S07/context_frames/049080` |
| 28:53 | `S07/context/051990.json` | Common hepatic dissection | yes | yes | no | 16 | `S07/context_frames/051990` |
| 29:34 | `S07/context/053220.json` | Common hepatic dissection | yes | yes | no | 16 | `S07/context_frames/053220` |
| 31:37 | `S07/context/056910.json` | Common hepatic dissection | yes | yes | no | 16 | `S07/context_frames/056910` |
| 37:53 | `S07/context/068190.json` | Common hepatic dissection | yes | yes | no | 16 | `S07/context_frames/068190` |
| 39:11 | `S07/context/070530.json` | Common hepatic dissection | yes | yes | no | 16 | `S07/context_frames/070530` |
| 43:57 | `S07/context/079110.json` | Common hepatic dissection | yes | yes | no | 16 | `S07/context_frames/079110` |
| 44:23 | `S07/context/079890.json` | Common hepatic dissection | yes | no | no | 16 | `S07/context_frames/079890` |
| 46:14 | `S07/context/083220.json` | Common hepatic dissection | yes | yes | no | 16 | `S07/context_frames/083220` |

### S08

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S08/context/000000.json` | Hepatic artery exposure | yes | no | no | 16 | `S08/context_frames/000000` |
| 01:38 | `S08/context/002940.json` | Hepatic artery exposure | yes | no | no | 16 | `S08/context_frames/002940` |
| 03:38 | `S08/context/006540.json` | Hepatic artery exposure | yes | yes | no | 16 | `S08/context_frames/006540` |
| 04:21 | `S08/context/007830.json` | Hepatic artery exposure | yes | yes | no | 16 | `S08/context_frames/007830` |
| 05:03 | `S08/context/009090.json` | Hepatic artery exposure | yes | yes | no | 16 | `S08/context_frames/009090` |
| 14:41 | `S08/context/026430.json` | Hepatic artery exposure | yes | yes | no | 16 | `S08/context_frames/026430` |
| 14:52 | `S08/context/026760.json` | Hepatic artery exposure | yes | yes | no | 16 | `S08/context_frames/026760` |
| 15:05 | `S08/context/027150.json` | Hepatic artery exposure, Right gastric division | yes | yes | no | 16 | `S08/context_frames/027150` |
| 16:00 | `S08/context/028800.json` | Right gastric division | yes | yes | yes | 16 | `S08/context_frames/028800` |
| 19:50 | `S08/context/035700.json` | Right gastric division | yes | yes | no | 16 | `S08/context_frames/035700` |
| 20:20 | `S08/context/036600.json` | Right gastric division | yes | yes | no | 16 | `S08/context_frames/036600` |
| 22:19 | `S08/context/040170.json` | Right gastric division, Hepatic artery dissection | yes | yes | no | 16 | `S08/context_frames/040170` |
| 28:35 | `S08/context/051450.json` | Common hepatic dissection | yes | yes | no | 16 | `S08/context_frames/051450` |
| 28:45 | `S08/context/051750.json` | Common hepatic dissection | yes | yes | no | 16 | `S08/context_frames/051750` |
| 30:18 | `S08/context/054540.json` | Common hepatic dissection | yes | yes | no | 16 | `S08/context_frames/054540` |
| 30:31 | `S08/context/054930.json` | Common hepatic dissection | yes | yes | no | 16 | `S08/context_frames/054930` |
| 31:45 | `S08/context/057150.json` | Common hepatic dissection | yes | yes | no | 16 | `S08/context_frames/057150` |
| 34:35 | `S08/context/062250.json` | Common hepatic dissection | yes | yes | no | 16 | `S08/context_frames/062250` |
| 37:38 | `S08/context/067740.json` | Common hepatic dissection | yes | no | no | 16 | `S08/context_frames/067740` |
| 37:58 | `S08/context/068340.json` | Common hepatic dissection | yes | no | no | 16 | `S08/context_frames/068340` |
| 38:35 | `S08/context/069450.json` | Common hepatic dissection | yes | yes | no | 16 | `S08/context_frames/069450` |
| 41:30 | `S08/context/074700.json` | Common hepatic dissection | yes | yes | no | 16 | `S08/context_frames/074700` |
| 46:52 | `S08/context/084360.json` | Common hepatic dissection, Coronary vein division | yes | yes | yes | 16 | `S08/context_frames/084360` |
| 48:08 | `S08/context/086640.json` | Coronary vein division | yes | yes | yes | 16 | `S08/context_frames/086640` |
| 48:26 | `S08/context/087180.json` | Coronary vein division | yes | yes | yes | 16 | `S08/context_frames/087180` |

### S09

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S09/context/000000.json` | Hepatic artery exposure | yes | yes | no | 16 | `S09/context_frames/000000` |
| 08:51 | `S09/context/026550.json` | Hepatic artery exposure | yes | yes | no | 16 | `S09/context_frames/026550` |
| 09:37 | `S09/context/028850.json` | Hepatic artery exposure | yes | yes | no | 16 | `S09/context_frames/028850` |
| 09:47 | `S09/context/029350.json` | Hepatic artery exposure | yes | yes | no | 16 | `S09/context_frames/029350` |
| 18:30 | `S09/context/055500.json` | Coronary vein division | yes | yes | yes | 16 | `S09/context_frames/055500` |
| 29:32 | `S09/context/088600.json` | Ligament incision | yes | no | no | 16 | `S09/context_frames/088600` |
| 31:40 | `S09/context/095000.json` | Right gastric division | yes | yes | no | 16 | `S09/context_frames/095000` |
| 33:05 | `S09/context/099250.json` | Right gastric division | yes | no | no | 16 | `S09/context_frames/099250` |
| 34:24 | `S09/context/103200.json` | Right gastric division | yes | yes | no | 16 | `S09/context_frames/103200` |
| 34:30 | `S09/context/103500.json` | Right gastric division | yes | yes | no | 16 | `S09/context_frames/103500` |
| 36:00 | `S09/context/108000.json` | Right gastric division | yes | yes | no | 16 | `S09/context_frames/108000` |
| 36:15 | `S09/context/108750.json` | Right gastric division | yes | yes | no | 16 | `S09/context_frames/108750` |
| 44:18 | `S09/context/132900.json` | Right gastric division | yes | yes | yes | 16 | `S09/context_frames/132900` |
| 54:44 | `S09/context/164200.json` | Right gastric division, Hepatic artery dissection | yes | yes | no | 16 | `S09/context_frames/164200` |
| 54:53 | `S09/context/164650.json` | Right gastric division, Hepatic artery dissection | yes | yes | no | 16 | `S09/context_frames/164650` |
| 56:40 | `S09/context/170000.json` | Hepatic artery dissection | yes | no | no | 16 | `S09/context_frames/170000` |
| 57:23 | `S09/context/172150.json` | Hepatic artery dissection | yes | no | no | 16 | `S09/context_frames/172150` |
| 61:27 | `S09/context/184350.json` | Hepatic artery dissection | yes | no | no | 16 | `S09/context_frames/184350` |
| 63:39 | `S09/context/190950.json` | Common hepatic dissection | yes | no | no | 16 | `S09/context_frames/190950` |
| 67:21 | `S09/context/202050.json` | Common hepatic dissection | yes | yes | no | 16 | `S09/context_frames/202050` |
| 67:32 | `S09/context/202600.json` | Common hepatic dissection | yes | yes | no | 16 | `S09/context_frames/202600` |
| 67:50 | `S09/context/203500.json` | Common hepatic dissection | yes | yes | no | 16 | `S09/context_frames/203500` |
| 68:36 | `S09/context/205800.json` | Common hepatic dissection | yes | yes | no | 16 | `S09/context_frames/205800` |
| 71:54 | `S09/context/215700.json` | Common hepatic dissection | yes | yes | no | 16 | `S09/context_frames/215700` |
| 72:36 | `S09/context/217800.json` | Common hepatic dissection | yes | yes | no | 16 | `S09/context_frames/217800` |

### S10

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S10/context/000000.json` | Right gastric division | no | no | no | 16 | `S10/context_frames/000000` |
| 00:52 | `S10/context/001560.json` | Right gastric division | yes | no | no | 16 | `S10/context_frames/001560` |
| 04:15 | `S10/context/007650.json` | Right gastric division | yes | yes | no | 16 | `S10/context_frames/007650` |
| 08:15 | `S10/context/014850.json` | Right gastric division | yes | yes | no | 16 | `S10/context_frames/014850` |
| 09:36 | `S10/context/017280.json` | Hepatic artery exposure | yes | yes | no | 16 | `S10/context_frames/017280` |
| 09:56 | `S10/context/017880.json` | Hepatic artery exposure | yes | yes | no | 16 | `S10/context_frames/017880` |
| 14:06 | `S10/context/025380.json` | — | yes | yes | no | 16 | `S10/context_frames/025380` |
| 14:51 | `S10/context/026730.json` | — | yes | yes | no | 16 | `S10/context_frames/026730` |
| 20:21 | `S10/context/036630.json` | Right gastric division | yes | yes | yes | 16 | `S10/context_frames/036630` |
| 20:55 | `S10/context/037650.json` | Right gastric division | yes | yes | yes | 16 | `S10/context_frames/037650` |
| 21:36 | `S10/context/038880.json` | Right gastric division | yes | yes | no | 16 | `S10/context_frames/038880` |
| 21:50 | `S10/context/039300.json` | Right gastric division, Hepatic artery dissection | yes | yes | no | 16 | `S10/context_frames/039300` |
| 23:49 | `S10/context/042870.json` | Hepatic artery dissection | yes | yes | no | 16 | `S10/context_frames/042870` |
| 29:37 | `S10/context/053310.json` | Hepatic artery dissection | yes | yes | no | 16 | `S10/context_frames/053310` |
| 31:46 | `S10/context/057180.json` | Hepatic artery dissection | yes | yes | no | 16 | `S10/context_frames/057180` |
| 31:56 | `S10/context/057480.json` | Hepatic artery dissection | yes | yes | no | 16 | `S10/context_frames/057480` |
| 32:09 | `S10/context/057870.json` | Hepatic artery dissection | yes | yes | no | 16 | `S10/context_frames/057870` |
| 34:43 | `S10/context/062490.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S10/context_frames/062490` |
| 35:17 | `S10/context/063510.json` | Hepatic artery dissection | yes | no | no | 16 | `S10/context_frames/063510` |
| 36:18 | `S10/context/065340.json` | Hepatic artery dissection | yes | no | no | 16 | `S10/context_frames/065340` |
| 37:09 | `S10/context/066870.json` | Hepatic artery dissection, Common hepatic dissection | yes | yes | no | 16 | `S10/context_frames/066870` |
| 43:43 | `S10/context/078690.json` | Coronary vein division, Common hepatic dissection | yes | yes | no | 16 | `S10/context_frames/078690` |
| 44:08 | `S10/context/079440.json` | Coronary vein division, Common hepatic dissection | yes | yes | no | 16 | `S10/context_frames/079440` |
| 44:20 | `S10/context/079800.json` | Common hepatic dissection | yes | yes | no | 16 | `S10/context_frames/079800` |
| 44:57 | `S10/context/080910.json` | Common hepatic dissection | yes | yes | no | 16 | `S10/context_frames/080910` |

### S11

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S11/context/000000.json` | Duodenum transection, Hepatic artery exposure | yes | yes | no | 16 | `S11/context_frames/000000` |
| 06:40 | `S11/context/012000.json` | Hepatic artery exposure | yes | no | no | 16 | `S11/context_frames/012000` |
| 08:13 | `S11/context/014790.json` | Hepatic artery exposure | yes | yes | no | 16 | `S11/context_frames/014790` |
| 08:37 | `S11/context/015510.json` | Hepatic artery exposure | yes | yes | no | 16 | `S11/context_frames/015510` |
| 08:55 | `S11/context/016050.json` | Hepatic artery exposure | yes | yes | no | 16 | `S11/context_frames/016050` |
| 10:15 | `S11/context/018450.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S11/context_frames/018450` |
| 10:27 | `S11/context/018810.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S11/context_frames/018810` |
| 10:38 | `S11/context/019140.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S11/context_frames/019140` |
| 13:30 | `S11/context/024300.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S11/context_frames/024300` |
| 13:50 | `S11/context/024900.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S11/context_frames/024900` |
| 17:32 | `S11/context/031560.json` | Hepatic artery exposure, Ligament incision | yes | yes | yes | 16 | `S11/context_frames/031560` |
| 20:14 | `S11/context/036420.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S11/context_frames/036420` |
| 20:32 | `S11/context/036960.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S11/context_frames/036960` |
| 22:39 | `S11/context/040770.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S11/context_frames/040770` |
| 24:20 | `S11/context/043800.json` | Hepatic artery dissection | yes | no | no | 16 | `S11/context_frames/043800` |
| 24:45 | `S11/context/044550.json` | Hepatic artery dissection | yes | no | no | 16 | `S11/context_frames/044550` |
| 27:47 | `S11/context/050010.json` | Right gastric division | yes | yes | no | 16 | `S11/context_frames/050010` |
| 28:26 | `S11/context/051180.json` | Right gastric division, Common hepatic dissection | yes | yes | no | 16 | `S11/context_frames/051180` |
| 29:11 | `S11/context/052530.json` | Common hepatic dissection | yes | yes | no | 16 | `S11/context_frames/052530` |
| 36:34 | `S11/context/065820.json` | Common hepatic dissection | yes | yes | no | 16 | `S11/context_frames/065820` |
| 41:39 | `S11/context/074970.json` | Common hepatic dissection | yes | yes | no | 16 | `S11/context_frames/074970` |
| 41:55 | `S11/context/075450.json` | Common hepatic dissection | yes | yes | no | 16 | `S11/context_frames/075450` |
| 42:22 | `S11/context/076260.json` | Common hepatic dissection, Coronary vein division | yes | yes | yes | 16 | `S11/context_frames/076260` |
| 42:30 | `S11/context/076500.json` | Common hepatic dissection, Coronary vein division | yes | yes | yes | 16 | `S11/context_frames/076500` |
| 44:31 | `S11/context/080130.json` | Coronary vein division | yes | yes | yes | 16 | `S11/context_frames/080130` |

### S12

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S12/context/000000.json` | Duodenum transection, Hepatic artery exposure | yes | yes | no | 16 | `S12/context_frames/000000` |
| 04:28 | `S12/context/008040.json` | Hepatic artery exposure | yes | yes | no | 16 | `S12/context_frames/008040` |
| 04:35 | `S12/context/008250.json` | Hepatic artery exposure | yes | yes | no | 16 | `S12/context_frames/008250` |
| 07:29 | `S12/context/013470.json` | Hepatic artery exposure | no | no | no | 16 | `S12/context_frames/013470` |
| 16:17 | `S12/context/029310.json` | — | yes | no | no | 16 | `S12/context_frames/029310` |
| 17:08 | `S12/context/030840.json` | — | yes | no | no | 16 | `S12/context_frames/030840` |
| 17:21 | `S12/context/031230.json` | — | yes | no | no | 16 | `S12/context_frames/031230` |
| 20:12 | `S12/context/036360.json` | — | yes | no | no | 16 | `S12/context_frames/036360` |
| 22:15 | `S12/context/040050.json` | — | yes | yes | yes | 16 | `S12/context_frames/040050` |
| 23:34 | `S12/context/042420.json` | — | yes | yes | yes | 16 | `S12/context_frames/042420` |
| 29:59 | `S12/context/053970.json` | Right gastric division | yes | yes | yes | 16 | `S12/context_frames/053970` |
| 30:22 | `S12/context/054660.json` | Right gastric division | yes | yes | yes | 16 | `S12/context_frames/054660` |
| 32:19 | `S12/context/058170.json` | Right gastric division | yes | yes | yes | 16 | `S12/context_frames/058170` |
| 36:12 | `S12/context/065160.json` | Right gastric division | yes | yes | yes | 16 | `S12/context_frames/065160` |
| 38:53 | `S12/context/069990.json` | Right gastric division | yes | yes | yes | 16 | `S12/context_frames/069990` |
| 42:03 | `S12/context/075690.json` | Hepatic artery dissection | yes | yes | no | 16 | `S12/context_frames/075690` |
| 43:50 | `S12/context/078900.json` | Hepatic artery dissection | yes | yes | no | 16 | `S12/context_frames/078900` |
| 50:45 | `S12/context/091350.json` | Hepatic artery dissection | yes | yes | no | 16 | `S12/context_frames/091350` |
| 57:32 | `S12/context/103560.json` | Hepatic artery dissection | yes | yes | no | 16 | `S12/context_frames/103560` |
| 58:15 | `S12/context/104850.json` | Hepatic artery dissection | yes | yes | no | 16 | `S12/context_frames/104850` |
| 58:28 | `S12/context/105240.json` | Hepatic artery dissection | yes | yes | no | 16 | `S12/context_frames/105240` |
| 60:27 | `S12/context/108810.json` | Hepatic artery dissection | yes | yes | no | 16 | `S12/context_frames/108810` |
| 61:32 | `S12/context/110760.json` | Hepatic artery dissection | yes | no | no | 16 | `S12/context_frames/110760` |
| 65:12 | `S12/context/117360.json` | Common hepatic dissection | yes | no | no | 16 | `S12/context_frames/117360` |
| 69:41 | `S12/context/125430.json` | Common hepatic dissection | yes | yes | yes | 16 | `S12/context_frames/125430` |

### S14

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S14/context/000000.json` | Duodenum transection, Right gastric division | yes | yes | no | 16 | `S14/context_frames/000000` |
| 09:01 | `S14/context/027050.json` | — | yes | no | no | 16 | `S14/context_frames/027050` |
| 11:02 | `S14/context/033100.json` | — | yes | yes | yes | 16 | `S14/context_frames/033100` |
| 13:05 | `S14/context/039250.json` | — | yes | yes | yes | 16 | `S14/context_frames/039250` |
| 13:16 | `S14/context/039800.json` | — | yes | yes | yes | 16 | `S14/context_frames/039800` |
| 13:59 | `S14/context/041950.json` | — | yes | yes | yes | 16 | `S14/context_frames/041950` |
| 15:26 | `S14/context/046300.json` | — | yes | no | no | 16 | `S14/context_frames/046300` |
| 17:50 | `S14/context/053500.json` | — | yes | no | yes | 16 | `S14/context_frames/053500` |
| 18:40 | `S14/context/056000.json` | — | yes | no | no | 16 | `S14/context_frames/056000` |
| 19:58 | `S14/context/059900.json` | — | yes | no | no | 16 | `S14/context_frames/059900` |
| 20:02 | `S14/context/060100.json` | — | yes | no | no | 16 | `S14/context_frames/060100` |
| 21:26 | `S14/context/064300.json` | — | yes | no | no | 16 | `S14/context_frames/064300` |
| 25:55 | `S14/context/077750.json` | — | yes | no | no | 16 | `S14/context_frames/077750` |
| 26:00 | `S14/context/078000.json` | — | yes | no | no | 16 | `S14/context_frames/078000` |
| 27:27 | `S14/context/082350.json` | — | yes | no | no | 16 | `S14/context_frames/082350` |
| 28:01 | `S14/context/084050.json` | — | yes | no | no | 16 | `S14/context_frames/084050` |
| 28:15 | `S14/context/084750.json` | — | yes | no | no | 16 | `S14/context_frames/084750` |
| 28:23 | `S14/context/085150.json` | — | yes | no | no | 16 | `S14/context_frames/085150` |
| 30:06 | `S14/context/090300.json` | — | yes | yes | no | 16 | `S14/context_frames/090300` |
| 30:51 | `S14/context/092550.json` | — | yes | yes | no | 16 | `S14/context_frames/092550` |
| 31:24 | `S14/context/094200.json` | — | yes | yes | no | 16 | `S14/context_frames/094200` |
| 31:52 | `S14/context/095600.json` | — | yes | yes | no | 16 | `S14/context_frames/095600` |
| 32:12 | `S14/context/096600.json` | — | yes | yes | no | 16 | `S14/context_frames/096600` |
| 33:44 | `S14/context/101200.json` | — | yes | yes | no | 16 | `S14/context_frames/101200` |
| 33:59 | `S14/context/101950.json` | — | yes | yes | no | 16 | `S14/context_frames/101950` |

### S15

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S15/context/000000.json` | Hepatic artery exposure | yes | yes | no | 16 | `S15/context_frames/000000` |
| 01:15 | `S15/context/003750.json` | Hepatic artery exposure | yes | yes | no | 16 | `S15/context_frames/003750` |
| 02:12 | `S15/context/006600.json` | Hepatic artery exposure, Ligament incision | yes | yes | no | 16 | `S15/context_frames/006600` |
| 04:53 | `S15/context/014650.json` | Ligament incision | yes | yes | yes | 16 | `S15/context_frames/014650` |
| 06:31 | `S15/context/019550.json` | Hepatic artery exposure | yes | yes | no | 16 | `S15/context_frames/019550` |
| 07:16 | `S15/context/021800.json` | Hepatic artery exposure | yes | yes | no | 16 | `S15/context_frames/021800` |
| 12:21 | `S15/context/037050.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S15/context_frames/037050` |
| 12:47 | `S15/context/038350.json` | Hepatic artery exposure | yes | yes | no | 16 | `S15/context_frames/038350` |
| 13:41 | `S15/context/041050.json` | Hepatic artery exposure | yes | yes | no | 16 | `S15/context_frames/041050` |
| 18:37 | `S15/context/055850.json` | Right gastric division | yes | yes | no | 16 | `S15/context_frames/055850` |
| 19:01 | `S15/context/057050.json` | Right gastric division | yes | yes | no | 16 | `S15/context_frames/057050` |
| 19:29 | `S15/context/058450.json` | Right gastric division | yes | yes | no | 16 | `S15/context_frames/058450` |
| 21:32 | `S15/context/064600.json` | Hepatic artery dissection | yes | yes | no | 16 | `S15/context_frames/064600` |
| 21:39 | `S15/context/064950.json` | Hepatic artery dissection | yes | yes | no | 16 | `S15/context_frames/064950` |
| 21:53 | `S15/context/065650.json` | Hepatic artery dissection | yes | yes | no | 16 | `S15/context_frames/065650` |
| 22:02 | `S15/context/066100.json` | Hepatic artery dissection | yes | yes | no | 16 | `S15/context_frames/066100` |
| 22:26 | `S15/context/067300.json` | Hepatic artery dissection | yes | yes | no | 16 | `S15/context_frames/067300` |
| 33:37 | `S15/context/100850.json` | Common hepatic dissection | yes | yes | yes | 16 | `S15/context_frames/100850` |
| 34:07 | `S15/context/102350.json` | Common hepatic dissection | yes | yes | yes | 16 | `S15/context_frames/102350` |
| 35:11 | `S15/context/105550.json` | Common hepatic dissection | yes | yes | yes | 16 | `S15/context_frames/105550` |
| 37:03 | `S15/context/111150.json` | Common hepatic dissection | yes | yes | no | 16 | `S15/context_frames/111150` |
| 38:13 | `S15/context/114650.json` | Common hepatic dissection | yes | yes | no | 16 | `S15/context_frames/114650` |
| 38:29 | `S15/context/115450.json` | Common hepatic dissection | yes | yes | no | 16 | `S15/context_frames/115450` |
| 40:34 | `S15/context/121700.json` | Coronary vein division | yes | yes | no | 16 | `S15/context_frames/121700` |
| 42:17 | `S15/context/126850.json` | Coronary vein division | yes | no | no | 16 | `S15/context_frames/126850` |

### S16

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S16/context/000000.json` | Hepatic artery exposure | yes | no | no | 16 | `S16/context_frames/000000` |
| 00:34 | `S16/context/001700.json` | Hepatic artery exposure | yes | no | no | 16 | `S16/context_frames/001700` |
| 01:33 | `S16/context/004650.json` | Hepatic artery exposure | yes | no | no | 16 | `S16/context_frames/004650` |
| 02:29 | `S16/context/007450.json` | Hepatic artery exposure | yes | no | no | 16 | `S16/context_frames/007450` |
| 03:37 | `S16/context/010850.json` | Hepatic artery exposure | yes | no | no | 16 | `S16/context_frames/010850` |
| 06:20 | `S16/context/019000.json` | Hepatic artery exposure, Ligament incision | yes | yes | yes | 16 | `S16/context_frames/019000` |
| 07:36 | `S16/context/022800.json` | Ligament incision, Right gastric division | yes | no | no | 16 | `S16/context_frames/022800` |
| 10:30 | `S16/context/031500.json` | Right gastric division | yes | no | no | 16 | `S16/context_frames/031500` |
| 11:09 | `S16/context/033450.json` | Right gastric division, Hepatic artery dissection | yes | yes | yes | 16 | `S16/context_frames/033450` |
| 14:24 | `S16/context/043200.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S16/context_frames/043200` |
| 15:26 | `S16/context/046300.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S16/context_frames/046300` |
| 16:27 | `S16/context/049350.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S16/context_frames/049350` |
| 19:00 | `S16/context/057000.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S16/context_frames/057000` |
| 20:14 | `S16/context/060700.json` | Hepatic artery dissection | yes | no | no | 16 | `S16/context_frames/060700` |
| 20:31 | `S16/context/061550.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S16/context_frames/061550` |
| 20:57 | `S16/context/062850.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S16/context_frames/062850` |
| 22:00 | `S16/context/066000.json` | Hepatic artery dissection, Common hepatic dissection | yes | yes | yes | 16 | `S16/context_frames/066000` |
| 22:41 | `S16/context/068050.json` | Hepatic artery dissection, Common hepatic dissection | yes | no | no | 16 | `S16/context_frames/068050` |
| 23:55 | `S16/context/071750.json` | Common hepatic dissection | yes | no | no | 16 | `S16/context_frames/071750` |
| 25:17 | `S16/context/075850.json` | Common hepatic dissection | yes | no | no | 16 | `S16/context_frames/075850` |
| 26:59 | `S16/context/080950.json` | Common hepatic dissection | yes | no | no | 16 | `S16/context_frames/080950` |
| 27:46 | `S16/context/083300.json` | Common hepatic dissection | yes | no | no | 16 | `S16/context_frames/083300` |
| 28:16 | `S16/context/084800.json` | Common hepatic dissection | yes | no | no | 16 | `S16/context_frames/084800` |
| 29:02 | `S16/context/087100.json` | Common hepatic dissection | yes | yes | yes | 16 | `S16/context_frames/087100` |
| 33:01 | `S16/context/099050.json` | Common hepatic dissection, Coronary vein division | yes | yes | yes | 16 | `S16/context_frames/099050` |

### S17

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S17/context/000000.json` | Duodenum transection, Hepatic artery exposure | yes | no | no | 16 | `S17/context_frames/000000` |
| 01:01 | `S17/context/003050.json` | Hepatic artery exposure | yes | no | no | 16 | `S17/context_frames/003050` |
| 01:42 | `S17/context/005100.json` | Hepatic artery exposure | yes | no | no | 16 | `S17/context_frames/005100` |
| 04:29 | `S17/context/013450.json` | Ligament incision, Right gastric division | yes | no | no | 16 | `S17/context_frames/013450` |
| 04:51 | `S17/context/014550.json` | Right gastric division | yes | yes | no | 16 | `S17/context_frames/014550` |
| 04:59 | `S17/context/014950.json` | Right gastric division | yes | yes | no | 16 | `S17/context_frames/014950` |
| 05:17 | `S17/context/015850.json` | Right gastric division | yes | yes | no | 16 | `S17/context_frames/015850` |
| 07:11 | `S17/context/021550.json` | Right gastric division | yes | yes | yes | 16 | `S17/context_frames/021550` |
| 08:48 | `S17/context/026400.json` | Right gastric division | yes | yes | yes | 16 | `S17/context_frames/026400` |
| 09:24 | `S17/context/028200.json` | Right gastric division | yes | yes | yes | 16 | `S17/context_frames/028200` |
| 09:32 | `S17/context/028600.json` | Right gastric division | yes | yes | yes | 16 | `S17/context_frames/028600` |
| 10:47 | `S17/context/032350.json` | Right gastric division | yes | no | yes | 16 | `S17/context_frames/032350` |
| 16:33 | `S17/context/049650.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S17/context_frames/049650` |
| 17:23 | `S17/context/052150.json` | Hepatic artery dissection | yes | yes | no | 16 | `S17/context_frames/052150` |
| 17:30 | `S17/context/052500.json` | Hepatic artery dissection | yes | yes | no | 16 | `S17/context_frames/052500` |
| 21:21 | `S17/context/064050.json` | Common hepatic dissection, Coronary vein division | yes | no | no | 16 | `S17/context_frames/064050` |
| 21:28 | `S17/context/064400.json` | Common hepatic dissection, Coronary vein division | yes | no | no | 16 | `S17/context_frames/064400` |
| 21:50 | `S17/context/065500.json` | Common hepatic dissection, Coronary vein division | yes | yes | yes | 16 | `S17/context_frames/065500` |
| 22:08 | `S17/context/066400.json` | Common hepatic dissection, Coronary vein division | yes | yes | yes | 16 | `S17/context_frames/066400` |
| 22:25 | `S17/context/067250.json` | Coronary vein division | yes | yes | yes | 16 | `S17/context_frames/067250` |
| 22:43 | `S17/context/068150.json` | Coronary vein division | yes | yes | yes | 16 | `S17/context_frames/068150` |
| 23:19 | `S17/context/069950.json` | Coronary vein division | yes | no | no | 16 | `S17/context_frames/069950` |
| 24:34 | `S17/context/073700.json` | Coronary vein division | yes | no | no | 16 | `S17/context_frames/073700` |
| 24:57 | `S17/context/074850.json` | Coronary vein division | yes | no | yes | 16 | `S17/context_frames/074850` |
| 25:25 | `S17/context/076250.json` | Coronary vein division | yes | no | yes | 16 | `S17/context_frames/076250` |

### S18

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S18/context/000000.json` | Hepatic artery exposure | yes | no | no | 16 | `S18/context_frames/000000` |
| 02:45 | `S18/context/008250.json` | Hepatic artery exposure | yes | no | no | 16 | `S18/context_frames/008250` |
| 04:38 | `S18/context/013900.json` | Hepatic artery exposure, Ligament incision | yes | no | yes | 16 | `S18/context_frames/013900` |
| 05:53 | `S18/context/017650.json` | Ligament incision, Right gastric division | yes | no | no | 16 | `S18/context_frames/017650` |
| 07:08 | `S18/context/021400.json` | Right gastric division | yes | yes | yes | 16 | `S18/context_frames/021400` |
| 09:19 | `S18/context/027950.json` | Right gastric division | yes | yes | yes | 16 | `S18/context_frames/027950` |
| 12:51 | `S18/context/038550.json` | Right gastric division | yes | no | no | 16 | `S18/context_frames/038550` |
| 16:00 | `S18/context/048000.json` | Right gastric division | yes | no | no | 16 | `S18/context_frames/048000` |
| 16:08 | `S18/context/048400.json` | Right gastric division | yes | no | no | 16 | `S18/context_frames/048400` |
| 20:42 | `S18/context/062100.json` | Right gastric division | yes | yes | no | 16 | `S18/context_frames/062100` |
| 21:13 | `S18/context/063650.json` | Right gastric division | yes | yes | no | 16 | `S18/context_frames/063650` |
| 23:15 | `S18/context/069750.json` | Right gastric division | yes | yes | yes | 16 | `S18/context_frames/069750` |
| 25:33 | `S18/context/076650.json` | Right gastric division | yes | no | no | 16 | `S18/context_frames/076650` |
| 25:59 | `S18/context/077950.json` | Right gastric division | yes | yes | no | 16 | `S18/context_frames/077950` |
| 28:43 | `S18/context/086150.json` | Right gastric division | yes | yes | yes | 16 | `S18/context_frames/086150` |
| 31:39 | `S18/context/094950.json` | Common hepatic dissection | yes | no | no | 16 | `S18/context_frames/094950` |
| 40:24 | `S18/context/121200.json` | Common hepatic dissection | yes | no | no | 16 | `S18/context_frames/121200` |
| 42:51 | `S18/context/128550.json` | Common hepatic dissection | yes | no | no | 16 | `S18/context_frames/128550` |
| 43:59 | `S18/context/131950.json` | Common hepatic dissection | yes | no | no | 16 | `S18/context_frames/131950` |
| 44:29 | `S18/context/133450.json` | Common hepatic dissection | yes | yes | yes | 16 | `S18/context_frames/133450` |
| 45:39 | `S18/context/136950.json` | Common hepatic dissection | yes | yes | yes | 16 | `S18/context_frames/136950` |
| 45:58 | `S18/context/137900.json` | Common hepatic dissection | yes | yes | yes | 16 | `S18/context_frames/137900` |
| 49:22 | `S18/context/148100.json` | Common hepatic dissection | yes | no | no | 16 | `S18/context_frames/148100` |
| 51:52 | `S18/context/155600.json` | Coronary vein division | yes | no | no | 16 | `S18/context_frames/155600` |

### S19

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S19/context/000000.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S19/context_frames/000000` |
| 00:53 | `S19/context/002650.json` | Hepatic artery exposure | yes | no | no | 16 | `S19/context_frames/002650` |
| 02:13 | `S19/context/006650.json` | Hepatic artery exposure, Ligament incision | yes | no | no | 16 | `S19/context_frames/006650` |
| 03:30 | `S19/context/010500.json` | Ligament incision | yes | no | no | 16 | `S19/context_frames/010500` |
| 07:15 | `S19/context/021750.json` | Right gastric division | yes | no | no | 16 | `S19/context_frames/021750` |
| 18:37 | `S19/context/055850.json` | Right gastric division | yes | no | no | 16 | `S19/context_frames/055850` |
| 18:51 | `S19/context/056550.json` | Right gastric division | yes | yes | no | 16 | `S19/context_frames/056550` |
| 19:06 | `S19/context/057300.json` | Right gastric division | yes | yes | no | 16 | `S19/context_frames/057300` |
| 19:20 | `S19/context/058000.json` | Right gastric division | yes | yes | no | 16 | `S19/context_frames/058000` |
| 19:31 | `S19/context/058550.json` | Right gastric division | yes | yes | no | 16 | `S19/context_frames/058550` |
| 19:40 | `S19/context/059000.json` | Right gastric division, Hepatic artery dissection | yes | yes | yes | 16 | `S19/context_frames/059000` |
| 19:58 | `S19/context/059900.json` | Right gastric division, Hepatic artery dissection | yes | yes | yes | 16 | `S19/context_frames/059900` |
| 23:24 | `S19/context/070200.json` | Hepatic artery dissection | yes | no | no | 16 | `S19/context_frames/070200` |
| 24:16 | `S19/context/072800.json` | Hepatic artery dissection | yes | no | no | 16 | `S19/context_frames/072800` |
| 24:49 | `S19/context/074450.json` | Hepatic artery dissection | yes | yes | no | 16 | `S19/context_frames/074450` |
| 25:38 | `S19/context/076900.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S19/context_frames/076900` |
| 26:32 | `S19/context/079600.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S19/context_frames/079600` |
| 36:30 | `S19/context/109500.json` | Common hepatic dissection | yes | yes | no | 16 | `S19/context_frames/109500` |
| 36:55 | `S19/context/110750.json` | Common hepatic dissection | yes | no | no | 16 | `S19/context_frames/110750` |
| 37:22 | `S19/context/112100.json` | Common hepatic dissection | yes | no | no | 16 | `S19/context_frames/112100` |
| 37:45 | `S19/context/113250.json` | Common hepatic dissection | yes | yes | yes | 16 | `S19/context_frames/113250` |
| 37:50 | `S19/context/113500.json` | Common hepatic dissection | yes | yes | yes | 16 | `S19/context_frames/113500` |
| 38:27 | `S19/context/115350.json` | Common hepatic dissection | yes | no | no | 16 | `S19/context_frames/115350` |
| 41:13 | `S19/context/123650.json` | Coronary vein division | yes | yes | yes | 16 | `S19/context_frames/123650` |
| 42:08 | `S19/context/126400.json` | Coronary vein division | yes | no | no | 16 | `S19/context_frames/126400` |

### S20

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S20/context/000000.json` | Hepatic artery exposure | yes | no | no | 16 | `S20/context_frames/000000` |
| 01:00 | `S20/context/003000.json` | Hepatic artery exposure | yes | no | no | 16 | `S20/context_frames/003000` |
| 02:01 | `S20/context/006050.json` | Hepatic artery exposure | yes | no | no | 16 | `S20/context_frames/006050` |
| 02:50 | `S20/context/008500.json` | Hepatic artery exposure, Ligament incision | yes | no | no | 16 | `S20/context_frames/008500` |
| 04:52 | `S20/context/014600.json` | Right gastric division | yes | no | no | 16 | `S20/context_frames/014600` |
| 05:05 | `S20/context/015250.json` | Right gastric division | yes | no | no | 16 | `S20/context_frames/015250` |
| 08:14 | `S20/context/024700.json` | Right gastric division | yes | yes | yes | 16 | `S20/context_frames/024700` |
| 09:14 | `S20/context/027700.json` | Right gastric division | yes | yes | yes | 16 | `S20/context_frames/027700` |
| 13:26 | `S20/context/040300.json` | Right gastric division | yes | no | yes | 16 | `S20/context_frames/040300` |
| 16:08 | `S20/context/048400.json` | Right gastric division | yes | yes | yes | 16 | `S20/context_frames/048400` |
| 16:21 | `S20/context/049050.json` | Right gastric division | yes | yes | yes | 16 | `S20/context_frames/049050` |
| 17:00 | `S20/context/051000.json` | Right gastric division | yes | yes | yes | 16 | `S20/context_frames/051000` |
| 17:48 | `S20/context/053400.json` | Right gastric division | yes | yes | yes | 16 | `S20/context_frames/053400` |
| 18:14 | `S20/context/054700.json` | Right gastric division | yes | no | yes | 16 | `S20/context_frames/054700` |
| 18:29 | `S20/context/055450.json` | Right gastric division | yes | no | no | 16 | `S20/context_frames/055450` |
| 18:44 | `S20/context/056200.json` | Right gastric division | yes | no | yes | 16 | `S20/context_frames/056200` |
| 19:44 | `S20/context/059200.json` | Right gastric division, Hepatic artery dissection | yes | yes | yes | 16 | `S20/context_frames/059200` |
| 19:59 | `S20/context/059950.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S20/context_frames/059950` |
| 23:06 | `S20/context/069300.json` | Coronary vein division | yes | yes | yes | 16 | `S20/context_frames/069300` |
| 25:17 | `S20/context/075850.json` | Coronary vein division, Common hepatic dissection | yes | no | no | 16 | `S20/context_frames/075850` |
| 26:15 | `S20/context/078750.json` | Common hepatic dissection | yes | yes | yes | 16 | `S20/context_frames/078750` |
| 26:32 | `S20/context/079600.json` | Common hepatic dissection | yes | yes | yes | 16 | `S20/context_frames/079600` |
| 27:24 | `S20/context/082200.json` | Common hepatic dissection | yes | no | no | 16 | `S20/context_frames/082200` |
| 32:28 | `S20/context/097400.json` | Common hepatic dissection | yes | no | no | 16 | `S20/context_frames/097400` |
| 33:17 | `S20/context/099850.json` | Common hepatic dissection | yes | no | no | 16 | `S20/context_frames/099850` |

### S21

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S21/context/000000.json` | Hepatic artery exposure | yes | no | no | 16 | `S21/context_frames/000000` |
| 09:59 | `S21/context/029950.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S21/context_frames/029950` |
| 11:18 | `S21/context/033900.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S21/context_frames/033900` |
| 11:29 | `S21/context/034450.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S21/context_frames/034450` |
| 12:37 | `S21/context/037850.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S21/context_frames/037850` |
| 15:30 | `S21/context/046500.json` | Hepatic artery exposure | yes | no | no | 16 | `S21/context_frames/046500` |
| 16:04 | `S21/context/048200.json` | Hepatic artery exposure | yes | no | no | 16 | `S21/context_frames/048200` |
| 16:27 | `S21/context/049350.json` | Hepatic artery exposure | no | no | no | 16 | `S21/context_frames/049350` |
| 16:43 | `S21/context/050150.json` | Hepatic artery exposure | no | no | no | 16 | `S21/context_frames/050150` |
| 23:08 | `S21/context/069400.json` | Hepatic artery exposure | yes | no | no | 16 | `S21/context_frames/069400` |
| 23:23 | `S21/context/070150.json` | Hepatic artery exposure | yes | no | no | 16 | `S21/context_frames/070150` |
| 25:46 | `S21/context/077300.json` | Hepatic artery exposure | yes | no | no | 16 | `S21/context_frames/077300` |
| 27:52 | `S21/context/083600.json` | Hepatic artery exposure | yes | no | no | 16 | `S21/context_frames/083600` |
| 28:02 | `S21/context/084100.json` | Hepatic artery exposure | yes | no | no | 16 | `S21/context_frames/084100` |
| 28:48 | `S21/context/086400.json` | Hepatic artery exposure, Right gastric division | yes | no | no | 16 | `S21/context_frames/086400` |
| 29:05 | `S21/context/087250.json` | Hepatic artery exposure, Right gastric division | yes | yes | yes | 16 | `S21/context_frames/087250` |
| 29:27 | `S21/context/088350.json` | Right gastric division | yes | yes | yes | 16 | `S21/context_frames/088350` |
| 32:33 | `S21/context/097650.json` | Right gastric division, Hepatic artery dissection | yes | no | yes | 16 | `S21/context_frames/097650` |
| 34:51 | `S21/context/104550.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S21/context_frames/104550` |
| 44:15 | `S21/context/132750.json` | Common hepatic dissection | yes | yes | yes | 16 | `S21/context_frames/132750` |
| 44:19 | `S21/context/132950.json` | Common hepatic dissection | yes | yes | yes | 16 | `S21/context_frames/132950` |
| 44:28 | `S21/context/133400.json` | Common hepatic dissection | yes | no | no | 16 | `S21/context_frames/133400` |
| 47:21 | `S21/context/142050.json` | Common hepatic dissection | yes | no | no | 16 | `S21/context_frames/142050` |
| 47:33 | `S21/context/142650.json` | Common hepatic dissection | yes | no | no | 16 | `S21/context_frames/142650` |
| 52:07 | `S21/context/156350.json` | Coronary vein division | yes | yes | yes | 16 | `S21/context_frames/156350` |

### S22

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S22/context/000000.json` | Hepatic artery exposure | yes | no | no | 16 | `S22/context_frames/000000` |
| 05:47 | `S22/context/010410.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S22/context_frames/010410` |
| 06:08 | `S22/context/011040.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S22/context_frames/011040` |
| 06:38 | `S22/context/011940.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S22/context_frames/011940` |
| 08:58 | `S22/context/016140.json` | Hepatic artery exposure | yes | no | no | 16 | `S22/context_frames/016140` |
| 09:51 | `S22/context/017730.json` | Hepatic artery exposure | yes | no | no | 16 | `S22/context_frames/017730` |
| 11:04 | `S22/context/019920.json` | Hepatic artery exposure | yes | no | no | 16 | `S22/context_frames/019920` |
| 13:41 | `S22/context/024630.json` | Hepatic artery exposure | yes | no | no | 16 | `S22/context_frames/024630` |
| 15:19 | `S22/context/027570.json` | Hepatic artery exposure | yes | yes | no | 16 | `S22/context_frames/027570` |
| 15:45 | `S22/context/028350.json` | Hepatic artery exposure | yes | yes | no | 16 | `S22/context_frames/028350` |
| 16:15 | `S22/context/029250.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S22/context_frames/029250` |
| 16:58 | `S22/context/030540.json` | Hepatic artery exposure | yes | no | no | 16 | `S22/context_frames/030540` |
| 17:10 | `S22/context/030900.json` | Hepatic artery exposure | yes | no | no | 16 | `S22/context_frames/030900` |
| 18:33 | `S22/context/033390.json` | Right gastric division | yes | yes | yes | 16 | `S22/context_frames/033390` |
| 18:49 | `S22/context/033870.json` | Right gastric division | yes | yes | yes | 16 | `S22/context_frames/033870` |
| 20:23 | `S22/context/036690.json` | Right gastric division, Hepatic artery dissection, Ligament incision | yes | no | no | 16 | `S22/context_frames/036690` |
| 22:00 | `S22/context/039600.json` | Ligament incision, Common hepatic dissection | yes | no | no | 16 | `S22/context_frames/039600` |
| 23:40 | `S22/context/042600.json` | Common hepatic dissection | yes | yes | no | 16 | `S22/context_frames/042600` |
| 25:37 | `S22/context/046110.json` | Common hepatic dissection | yes | no | no | 16 | `S22/context_frames/046110` |
| 27:21 | `S22/context/049230.json` | Common hepatic dissection | yes | no | no | 16 | `S22/context_frames/049230` |
| 29:14 | `S22/context/052620.json` | Coronary vein division | yes | no | no | 16 | `S22/context_frames/052620` |
| 33:25 | `S22/context/060150.json` | Coronary vein division | yes | no | no | 16 | `S22/context_frames/060150` |
| 36:48 | `S22/context/066240.json` | Coronary vein division | yes | no | no | 16 | `S22/context_frames/066240` |
| 37:45 | `S22/context/067950.json` | Coronary vein division | yes | no | no | 16 | `S22/context_frames/067950` |
| 37:53 | `S22/context/068190.json` | Coronary vein division | yes | no | no | 16 | `S22/context_frames/068190` |

### S23

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S23/context/000000.json` | Duodenum transection | yes | no | no | 16 | `S23/context_frames/000000` |
| 03:27 | `S23/context/010350.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S23/context_frames/010350` |
| 04:15 | `S23/context/012750.json` | Hepatic artery exposure | yes | yes | no | 16 | `S23/context_frames/012750` |
| 06:42 | `S23/context/020100.json` | Ligament incision | yes | no | no | 16 | `S23/context_frames/020100` |
| 07:52 | `S23/context/023600.json` | Ligament incision, Right gastric division | yes | no | no | 16 | `S23/context_frames/023600` |
| 09:17 | `S23/context/027850.json` | Right gastric division | yes | yes | yes | 16 | `S23/context_frames/027850` |
| 12:06 | `S23/context/036300.json` | Right gastric division | yes | yes | yes | 16 | `S23/context_frames/036300` |
| 12:45 | `S23/context/038250.json` | Right gastric division | yes | yes | yes | 16 | `S23/context_frames/038250` |
| 17:14 | `S23/context/051700.json` | Right gastric division | yes | yes | yes | 16 | `S23/context_frames/051700` |
| 17:36 | `S23/context/052800.json` | Right gastric division | yes | yes | yes | 16 | `S23/context_frames/052800` |
| 18:29 | `S23/context/055450.json` | Right gastric division | yes | yes | yes | 16 | `S23/context_frames/055450` |
| 18:48 | `S23/context/056400.json` | Right gastric division | yes | yes | yes | 16 | `S23/context_frames/056400` |
| 21:23 | `S23/context/064150.json` | Right gastric division | yes | yes | yes | 16 | `S23/context_frames/064150` |
| 22:54 | `S23/context/068700.json` | Hepatic artery dissection | yes | no | no | 16 | `S23/context_frames/068700` |
| 24:56 | `S23/context/074800.json` | Hepatic artery dissection | yes | yes | no | 16 | `S23/context_frames/074800` |
| 34:16 | `S23/context/102800.json` | Common hepatic dissection, Coronary vein division | yes | yes | yes | 16 | `S23/context_frames/102800` |
| 36:35 | `S23/context/109750.json` | Coronary vein division | yes | yes | yes | 16 | `S23/context_frames/109750` |
| 37:14 | `S23/context/111700.json` | Coronary vein division | yes | yes | yes | 16 | `S23/context_frames/111700` |
| 38:37 | `S23/context/115850.json` | Coronary vein division | yes | yes | yes | 16 | `S23/context_frames/115850` |
| 41:07 | `S23/context/123350.json` | Coronary vein division, Common hepatic dissection | yes | yes | yes | 16 | `S23/context_frames/123350` |
| 41:21 | `S23/context/124050.json` | Coronary vein division, Common hepatic dissection | yes | yes | yes | 16 | `S23/context_frames/124050` |
| 41:30 | `S23/context/124500.json` | Common hepatic dissection | yes | no | yes | 16 | `S23/context_frames/124500` |
| 41:41 | `S23/context/125050.json` | Common hepatic dissection | yes | no | no | 16 | `S23/context_frames/125050` |
| 41:48 | `S23/context/125400.json` | Common hepatic dissection | yes | no | no | 16 | `S23/context_frames/125400` |
| 44:17 | `S23/context/132850.json` | Common hepatic dissection | yes | no | no | 16 | `S23/context_frames/132850` |

### S27

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S27/context/000000.json` | Hepatic artery exposure | yes | yes | no | 16 | `S27/context_frames/000000` |
| 05:48 | `S27/context/017400.json` | Hepatic artery exposure | yes | yes | no | 16 | `S27/context_frames/017400` |
| 08:40 | `S27/context/026000.json` | Hepatic artery exposure | yes | yes | no | 16 | `S27/context_frames/026000` |
| 09:08 | `S27/context/027400.json` | Hepatic artery exposure | yes | yes | no | 16 | `S27/context_frames/027400` |
| 09:15 | `S27/context/027750.json` | Hepatic artery exposure | yes | yes | no | 16 | `S27/context_frames/027750` |
| 09:45 | `S27/context/029250.json` | Hepatic artery exposure | yes | yes | no | 16 | `S27/context_frames/029250` |
| 11:27 | `S27/context/034350.json` | Hepatic artery exposure | yes | yes | no | 16 | `S27/context_frames/034350` |
| 16:22 | `S27/context/049100.json` | Ligament incision | yes | no | no | 16 | `S27/context_frames/049100` |
| 19:13 | `S27/context/057650.json` | Right gastric division | yes | yes | no | 16 | `S27/context_frames/057650` |
| 22:46 | `S27/context/068300.json` | Right gastric division | yes | yes | no | 16 | `S27/context_frames/068300` |
| 23:10 | `S27/context/069500.json` | Right gastric division | yes | yes | yes | 16 | `S27/context_frames/069500` |
| 24:54 | `S27/context/074700.json` | Right gastric division | yes | no | no | 16 | `S27/context_frames/074700` |
| 30:42 | `S27/context/092100.json` | Hepatic artery dissection | yes | no | no | 16 | `S27/context_frames/092100` |
| 30:58 | `S27/context/092900.json` | Hepatic artery dissection | yes | no | no | 16 | `S27/context_frames/092900` |
| 31:26 | `S27/context/094300.json` | Hepatic artery dissection | yes | no | no | 16 | `S27/context_frames/094300` |
| 31:41 | `S27/context/095050.json` | Hepatic artery dissection | yes | no | no | 16 | `S27/context_frames/095050` |
| 34:59 | `S27/context/104950.json` | Hepatic artery dissection | yes | yes | no | 16 | `S27/context_frames/104950` |
| 43:43 | `S27/context/131150.json` | Common hepatic dissection | yes | yes | no | 16 | `S27/context_frames/131150` |
| 43:58 | `S27/context/131900.json` | Common hepatic dissection | yes | yes | no | 16 | `S27/context_frames/131900` |
| 44:17 | `S27/context/132850.json` | Common hepatic dissection | yes | yes | no | 16 | `S27/context_frames/132850` |
| 44:50 | `S27/context/134500.json` | Common hepatic dissection | yes | yes | no | 16 | `S27/context_frames/134500` |
| 47:43 | `S27/context/143150.json` | Common hepatic dissection, Coronary vein division | yes | yes | yes | 16 | `S27/context_frames/143150` |
| 50:26 | `S27/context/151300.json` | Coronary vein division | yes | yes | yes | 16 | `S27/context_frames/151300` |
| 53:39 | `S27/context/160950.json` | Coronary vein division | yes | no | yes | 16 | `S27/context_frames/160950` |
| 53:50 | `S27/context/161500.json` | Coronary vein division | yes | yes | yes | 16 | `S27/context_frames/161500` |

### S28

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S28/context/000000.json` | Hepatic artery exposure | yes | no | no | 16 | `S28/context_frames/000000` |
| 03:56 | `S28/context/011800.json` | Hepatic artery exposure | yes | no | no | 16 | `S28/context_frames/011800` |
| 04:06 | `S28/context/012300.json` | Hepatic artery exposure | yes | no | no | 16 | `S28/context_frames/012300` |
| 04:43 | `S28/context/014150.json` | Hepatic artery exposure | yes | no | no | 16 | `S28/context_frames/014150` |
| 05:22 | `S28/context/016100.json` | Hepatic artery exposure | yes | no | no | 16 | `S28/context_frames/016100` |
| 06:03 | `S28/context/018150.json` | Hepatic artery exposure | yes | no | no | 16 | `S28/context_frames/018150` |
| 06:16 | `S28/context/018800.json` | Hepatic artery exposure | yes | no | no | 16 | `S28/context_frames/018800` |
| 18:19 | `S28/context/054950.json` | Right gastric division | yes | yes | no | 16 | `S28/context_frames/054950` |
| 22:02 | `S28/context/066100.json` | Right gastric division | yes | no | no | 16 | `S28/context_frames/066100` |
| 24:43 | `S28/context/074150.json` | Right gastric division | yes | yes | yes | 16 | `S28/context_frames/074150` |
| 25:13 | `S28/context/075650.json` | Right gastric division | yes | yes | yes | 16 | `S28/context_frames/075650` |
| 28:29 | `S28/context/085450.json` | Right gastric division | yes | yes | yes | 16 | `S28/context_frames/085450` |
| 33:12 | `S28/context/099600.json` | Right gastric division | yes | yes | no | 16 | `S28/context_frames/099600` |
| 33:21 | `S28/context/100050.json` | Right gastric division | yes | yes | yes | 16 | `S28/context_frames/100050` |
| 37:12 | `S28/context/111600.json` | Right gastric division | yes | yes | yes | 16 | `S28/context_frames/111600` |
| 37:27 | `S28/context/112350.json` | Right gastric division | yes | yes | yes | 16 | `S28/context_frames/112350` |
| 51:15 | `S28/context/153750.json` | Hepatic artery dissection | yes | no | no | 16 | `S28/context_frames/153750` |
| 52:40 | `S28/context/158000.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S28/context_frames/158000` |
| 52:59 | `S28/context/158950.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S28/context_frames/158950` |
| 53:07 | `S28/context/159350.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S28/context_frames/159350` |
| 53:16 | `S28/context/159800.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S28/context_frames/159800` |
| 53:25 | `S28/context/160250.json` | Hepatic artery dissection | yes | no | no | 16 | `S28/context_frames/160250` |
| 56:03 | `S28/context/168150.json` | Common hepatic dissection | yes | no | no | 16 | `S28/context_frames/168150` |
| 57:21 | `S28/context/172050.json` | Common hepatic dissection | yes | yes | no | 16 | `S28/context_frames/172050` |
| 59:35 | `S28/context/178750.json` | Common hepatic dissection | yes | yes | no | 16 | `S28/context_frames/178750` |

### S29

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S29/context/000000.json` | — | yes | no | no | 16 | `S29/context_frames/000000` |
| 00:38 | `S29/context/001140.json` | — | yes | no | no | 16 | `S29/context_frames/001140` |
| 00:56 | `S29/context/001680.json` | — | yes | no | no | 16 | `S29/context_frames/001680` |
| 01:43 | `S29/context/003090.json` | — | yes | no | no | 16 | `S29/context_frames/003090` |
| 06:11 | `S29/context/011130.json` | Hepatic artery exposure | yes | no | no | 16 | `S29/context_frames/011130` |
| 09:20 | `S29/context/016800.json` | Hepatic artery exposure, Right gastric division | yes | no | no | 16 | `S29/context_frames/016800` |
| 13:31 | `S29/context/024330.json` | Right gastric division | yes | yes | yes | 16 | `S29/context_frames/024330` |
| 13:40 | `S29/context/024600.json` | Right gastric division | yes | yes | yes | 16 | `S29/context_frames/024600` |
| 15:47 | `S29/context/028410.json` | Right gastric division | yes | yes | no | 16 | `S29/context_frames/028410` |
| 18:43 | `S29/context/033690.json` | Hepatic artery dissection | yes | no | no | 16 | `S29/context_frames/033690` |
| 20:15 | `S29/context/036450.json` | Ligament incision, Common hepatic dissection | yes | yes | yes | 16 | `S29/context_frames/036450` |
| 20:36 | `S29/context/037080.json` | Common hepatic dissection | yes | yes | yes | 16 | `S29/context_frames/037080` |
| 21:57 | `S29/context/039510.json` | Common hepatic dissection | yes | yes | yes | 16 | `S29/context_frames/039510` |
| 25:38 | `S29/context/046140.json` | Common hepatic dissection | yes | no | no | 16 | `S29/context_frames/046140` |
| 26:20 | `S29/context/047400.json` | Common hepatic dissection | yes | yes | yes | 16 | `S29/context_frames/047400` |
| 27:52 | `S29/context/050160.json` | Common hepatic dissection | yes | yes | yes | 16 | `S29/context_frames/050160` |
| 29:36 | `S29/context/053280.json` | Common hepatic dissection | yes | yes | yes | 16 | `S29/context_frames/053280` |
| 31:18 | `S29/context/056340.json` | Common hepatic dissection | yes | no | no | 16 | `S29/context_frames/056340` |
| 32:25 | `S29/context/058350.json` | Common hepatic dissection | yes | yes | yes | 16 | `S29/context_frames/058350` |
| 36:37 | `S29/context/065910.json` | Common hepatic dissection | yes | yes | yes | 16 | `S29/context_frames/065910` |
| 40:17 | `S29/context/072510.json` | Coronary vein division | yes | yes | yes | 16 | `S29/context_frames/072510` |
| 42:47 | `S29/context/077010.json` | Coronary vein division | yes | yes | yes | 16 | `S29/context_frames/077010` |
| 43:38 | `S29/context/078540.json` | Coronary vein division | yes | no | no | 16 | `S29/context_frames/078540` |
| 45:23 | `S29/context/081690.json` | — | yes | no | no | 16 | `S29/context_frames/081690` |
| 46:08 | `S29/context/083040.json` | — | yes | no | no | 16 | `S29/context_frames/083040` |

### S30

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S30/context/000000.json` | Hepatic artery exposure | yes | no | no | 16 | `S30/context_frames/000000` |
| 01:24 | `S30/context/004200.json` | Hepatic artery exposure | yes | yes | no | 16 | `S30/context_frames/004200` |
| 02:31 | `S30/context/007550.json` | Hepatic artery exposure, Ligament incision | yes | no | no | 16 | `S30/context_frames/007550` |
| 02:57 | `S30/context/008850.json` | Hepatic artery exposure, Ligament incision | yes | no | no | 16 | `S30/context_frames/008850` |
| 04:52 | `S30/context/014600.json` | Right gastric division | yes | no | no | 16 | `S30/context_frames/014600` |
| 05:00 | `S30/context/015000.json` | Right gastric division | yes | yes | yes | 16 | `S30/context_frames/015000` |
| 05:52 | `S30/context/017600.json` | Right gastric division | yes | yes | yes | 16 | `S30/context_frames/017600` |
| 06:05 | `S30/context/018250.json` | Right gastric division | yes | yes | yes | 16 | `S30/context_frames/018250` |
| 08:24 | `S30/context/025200.json` | Right gastric division | yes | yes | yes | 16 | `S30/context_frames/025200` |
| 10:35 | `S30/context/031750.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S30/context_frames/031750` |
| 12:52 | `S30/context/038600.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S30/context_frames/038600` |
| 13:00 | `S30/context/039000.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S30/context_frames/039000` |
| 15:03 | `S30/context/045150.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S30/context_frames/045150` |
| 17:00 | `S30/context/051000.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S30/context_frames/051000` |
| 17:48 | `S30/context/053400.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S30/context_frames/053400` |
| 18:29 | `S30/context/055450.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S30/context_frames/055450` |
| 18:54 | `S30/context/056700.json` | Hepatic artery dissection | yes | no | no | 16 | `S30/context_frames/056700` |
| 19:11 | `S30/context/057550.json` | Hepatic artery dissection | yes | no | no | 16 | `S30/context_frames/057550` |
| 20:06 | `S30/context/060300.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S30/context_frames/060300` |
| 21:28 | `S30/context/064400.json` | Hepatic artery dissection | yes | no | no | 16 | `S30/context_frames/064400` |
| 22:23 | `S30/context/067150.json` | Hepatic artery dissection, Coronary vein division | yes | yes | yes | 16 | `S30/context_frames/067150` |
| 22:40 | `S30/context/068000.json` | Coronary vein division | yes | yes | yes | 16 | `S30/context_frames/068000` |
| 23:06 | `S30/context/069300.json` | Coronary vein division | yes | yes | yes | 16 | `S30/context_frames/069300` |
| 26:04 | `S30/context/078200.json` | Common hepatic dissection | yes | yes | yes | 16 | `S30/context_frames/078200` |
| 27:16 | `S30/context/081800.json` | Common hepatic dissection | yes | no | no | 16 | `S30/context_frames/081800` |

### S31

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S31/context/000000.json` | Hepatic artery exposure | yes | no | no | 16 | `S31/context_frames/000000` |
| 00:25 | `S31/context/001250.json` | Hepatic artery exposure | yes | no | no | 16 | `S31/context_frames/001250` |
| 01:28 | `S31/context/004400.json` | Hepatic artery exposure | yes | no | no | 16 | `S31/context_frames/004400` |
| 01:32 | `S31/context/004600.json` | Hepatic artery exposure | yes | no | no | 16 | `S31/context_frames/004600` |
| 01:42 | `S31/context/005100.json` | Hepatic artery exposure | yes | no | no | 16 | `S31/context_frames/005100` |
| 03:17 | `S31/context/009850.json` | Hepatic artery exposure | yes | yes | no | 16 | `S31/context_frames/009850` |
| 04:07 | `S31/context/012350.json` | Hepatic artery exposure | yes | yes | no | 16 | `S31/context_frames/012350` |
| 04:43 | `S31/context/014150.json` | Hepatic artery exposure | yes | no | no | 16 | `S31/context_frames/014150` |
| 05:23 | `S31/context/016150.json` | Hepatic artery exposure | yes | yes | no | 16 | `S31/context_frames/016150` |
| 07:26 | `S31/context/022300.json` | Ligament incision | yes | no | no | 16 | `S31/context_frames/022300` |
| 07:44 | `S31/context/023200.json` | Ligament incision | yes | no | no | 16 | `S31/context_frames/023200` |
| 08:35 | `S31/context/025750.json` | Ligament incision, Common hepatic dissection | yes | no | no | 16 | `S31/context_frames/025750` |
| 09:06 | `S31/context/027300.json` | Common hepatic dissection | yes | yes | no | 16 | `S31/context_frames/027300` |
| 10:29 | `S31/context/031450.json` | Common hepatic dissection | yes | yes | yes | 16 | `S31/context_frames/031450` |
| 10:36 | `S31/context/031800.json` | Common hepatic dissection | yes | yes | yes | 16 | `S31/context_frames/031800` |
| 12:10 | `S31/context/036500.json` | Common hepatic dissection | yes | yes | yes | 16 | `S31/context_frames/036500` |
| 12:55 | `S31/context/038750.json` | Common hepatic dissection | yes | yes | yes | 16 | `S31/context_frames/038750` |
| 13:02 | `S31/context/039100.json` | Common hepatic dissection, Hepatic artery dissection | yes | yes | yes | 16 | `S31/context_frames/039100` |
| 13:43 | `S31/context/041150.json` | Common hepatic dissection, Hepatic artery dissection | yes | yes | yes | 16 | `S31/context_frames/041150` |
| 13:55 | `S31/context/041750.json` | Common hepatic dissection, Hepatic artery dissection | yes | yes | yes | 16 | `S31/context_frames/041750` |
| 14:15 | `S31/context/042750.json` | Hepatic artery dissection | yes | no | no | 16 | `S31/context_frames/042750` |
| 14:45 | `S31/context/044250.json` | Hepatic artery dissection | yes | yes | no | 16 | `S31/context_frames/044250` |
| 15:52 | `S31/context/047600.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S31/context_frames/047600` |
| 16:58 | `S31/context/050900.json` | Hepatic artery dissection | yes | no | no | 16 | `S31/context_frames/050900` |
| 17:20 | `S31/context/052000.json` | — | yes | no | no | 16 | `S31/context_frames/052000` |

### S33

| Center | Context JSON | Phase labels | Action | Intent | Tissue state | Frames | Frame directory |
|---:|---|---|---:|---:|---:|---:|---|
| 00:00 | `S33/context/000000.json` | Duodenum transection, Hepatic artery exposure | yes | no | no | 16 | `S33/context_frames/000000` |
| 02:52 | `S33/context/008600.json` | Hepatic artery exposure | yes | no | no | 16 | `S33/context_frames/008600` |
| 06:27 | `S33/context/019350.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S33/context_frames/019350` |
| 09:41 | `S33/context/029050.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S33/context_frames/029050` |
| 09:45 | `S33/context/029250.json` | Hepatic artery exposure | yes | yes | yes | 16 | `S33/context_frames/029250` |
| 12:21 | `S33/context/037050.json` | Hepatic artery exposure | yes | yes | no | 16 | `S33/context_frames/037050` |
| 12:34 | `S33/context/037700.json` | Hepatic artery exposure | yes | yes | no | 16 | `S33/context_frames/037700` |
| 27:43 | `S33/context/083150.json` | Right gastric division | yes | no | no | 16 | `S33/context_frames/083150` |
| 27:55 | `S33/context/083750.json` | Right gastric division | yes | no | no | 16 | `S33/context_frames/083750` |
| 28:10 | `S33/context/084500.json` | Right gastric division | yes | no | no | 16 | `S33/context_frames/084500` |
| 29:49 | `S33/context/089450.json` | Right gastric division | yes | yes | no | 16 | `S33/context_frames/089450` |
| 32:08 | `S33/context/096400.json` | Right gastric division | yes | yes | yes | 16 | `S33/context_frames/096400` |
| 32:53 | `S33/context/098650.json` | Right gastric division | yes | yes | yes | 16 | `S33/context_frames/098650` |
| 33:08 | `S33/context/099400.json` | Right gastric division | yes | yes | yes | 16 | `S33/context_frames/099400` |
| 33:49 | `S33/context/101450.json` | Right gastric division | yes | no | no | 16 | `S33/context_frames/101450` |
| 33:54 | `S33/context/101700.json` | Right gastric division | yes | yes | yes | 16 | `S33/context_frames/101700` |
| 35:08 | `S33/context/105400.json` | Right gastric division | yes | yes | yes | 16 | `S33/context_frames/105400` |
| 38:50 | `S33/context/116500.json` | Hepatic artery dissection | yes | yes | yes | 16 | `S33/context_frames/116500` |
| 40:21 | `S33/context/121050.json` | Hepatic artery dissection, Common hepatic dissection | yes | no | no | 16 | `S33/context_frames/121050` |
| 42:13 | `S33/context/126650.json` | Common hepatic dissection | yes | yes | no | 16 | `S33/context_frames/126650` |
| 45:38 | `S33/context/136900.json` | Common hepatic dissection | yes | yes | no | 16 | `S33/context_frames/136900` |
| 46:42 | `S33/context/140100.json` | Common hepatic dissection | yes | yes | yes | 16 | `S33/context_frames/140100` |
| 47:58 | `S33/context/143900.json` | Common hepatic dissection | yes | yes | no | 16 | `S33/context_frames/143900` |
| 53:55 | `S33/context/161750.json` | Common hepatic dissection | yes | yes | yes | 16 | `S33/context_frames/161750` |
| 56:20 | `S33/context/169000.json` | Common hepatic dissection | yes | no | no | 16 | `S33/context_frames/169000` |

## Re-run

```bash
conda activate vlm
python scripts/summarize_gastro28.py "/run/media/yuxuanzhang/yuxuazha/Datasets/Gastro28" --output docs/gastro28_annotation_summary.md
```
