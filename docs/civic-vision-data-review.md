# Vision data review for garbage and drains

Reviewed 16 December 2026 for CVKI’s two manual-only categories. The frozen M1.13 checkpoint still matches the expected size of 6,255,850 bytes and SHA-256 `602160d4851e0d79c34cb23b828bde474fc4c164eaf1a1c2a884cfb372f4bda3`. The candidates below are for a separate model. This review produced no new model metrics.

| Candidate | Relevant evidence | Disposition |
| --- | --- | --- |
| QR4Change v2 | The authors report 712 garbage-dump images and 1,259 negatives. The repository lists CC BY 4.0 and describes a mix of Pune field photos and third-party images. The garbage labels are image-level. | Prioritize for a provenance audit. Trace each admitted image to its source and license and add bounding boxes for visible deposits before training a detector. [Mendeley Data record](https://data.mendeley.com/datasets/zndzygc3p3/2) |
| Civic Issues v3 | The public listing reports 100 images for the bins and dumping version, with 10 images in its test split. The listing displays CC BY 4.0. | Candidate for an annotation pilot after provenance review. Its test split provides too little evidence for a release decision. [Versioned dataset](https://universe.roboflow.com/tanikas-space/civic-issues-nq7sy/dataset/3) |
| pLitterStreet | The publisher provides a CC BY 4.0 dataset with COCO bounding boxes for roadside litter, including `pile`. The data covers locations in Thailand, Vietnam, Sri Lanka, and the Mekong region. | Use the pile annotations as a candidate for a separate garbage prototype. Keep normal bins and isolated litter as distinct labels, and validate independently with Indian street-level photos. [Zenodo dataset](https://zenodo.org/records/8288500) · [Collection and annotation details](https://github.com/gicait/pLitter#-datasets) |
| StreetView-Waste | The overflow task provides 5,149 instance masks. The authors describe a separate data agreement for academic use. | Candidate for a permitted academic benchmark. Review the agreement before using images or derived artifacts outside that scope. [Project repository](https://github.com/DiogoJPaulo/StreetView-Waste) · [WACV paper](https://openaccess.thecvf.com/content/WACV2026/papers/Paulo_StreetView-Waste_A_Multi-Task_Dataset_for_Urban_Waste_Management_WACV_2026_paper.pdf) |
| University of Reading trash-screen blockage | The authors publish a blocked/clear task on fixed-camera trash screens. Their evaluation separates cameras, and the paper links to the archive for the data and weights. | Candidate for a secondary blockage benchmark after verifying the archive’s license terms. Obtain separate ground-level photos of street drains and open channels for CVKI validation. [Paper and data availability](https://iwaponline.com/jh/article/26/4/889/101481/Deep-learning-for-automated-trash-screen-blockage) |
| Road drainage inlet blockage experiments | The authors annotated 1,440 representative frames from controlled scenarios. The data availability statement directs requests to the corresponding author. | Withhold from training pending access and usage rights. Controlled-camera imagery may help evaluate specific blockage appearances. [Study and data availability](https://www.mdpi.com/1424-8220/26/20/6552) |
| Roboflow drain-blockage v1 | The project’s listed classes include `water bottle` and unrelated text. | Exclude from the CVKI drain dataset. [Project labels](https://universe.roboflow.com/gurupinko/drain-blockage-p666k) |

## QR4Change file-level review

The public browser lists `garbage/yes` and `garbage/no`. The file navigator reports 713 entries under `yes` and 1,259 under `no`. The dataset description gives 712 positive images, so one positive-folder entry remains to be reconciled. The 5.67 GB combined archive was outside this sample review. [Version 2 record](https://data.mendeley.com/datasets/zndzygc3p3/2)

One positive and one negative file record both display CC BY 4.0, an upload date, and a SHA-256 checksum. The sampled records do not identify the photographer, source URL, or which collection stream produced the file. Treat the folder labels as image-level labels and request the original source mapping before treating them as field-verified detector data. [Positive file record](https://data.mendeley.com/datasets/zndzygc3p3/2/files/33d79884-572d-466a-a08e-2578c9db9a85) · [Negative file record](https://data.mendeley.com/datasets/zndzygc3p3/2/files/a1130cb0-eae8-4d37-ba82-f6c067ffb15d)

## pLitterStreet annotation audit

Downloaded the 8,764,662-byte annotation archive, matched its published MD5, and recorded SHA-256 `d57e8306a76458e1e20c0dfd3517831ae242b9936cb8b9ee1ebe8542b5daca82`. The audit parsed the two COCO split variants. It did not download the image archive or run inference. [Zenodo archive and license](https://zenodo.org/records/8288500)

| Published variant | Partition | Images | Images with `pile` labels | `pile` boxes |
| --- | --- | ---: | ---: | ---: |
| 10-class | Train | 9,798 | 573 | 926 |
| 10-class | Validation | 1,960 | 120 | 209 |
| 10-class | Test | 1,306 | 85 | 160 |
| 4-class | Train | 12,111 | 993 | 1,467 |
| 4-class | Validation | 1,514 | 132 | 188 |
| 4-class | Test | 1,513 | 122 | 173 |

Exact filenames were disjoint between splits within each variant. Removing trailing frame numbers exposed 128 shared sequence-like prefixes between the 10-class training and test splits and 272 between their 4-class equivalents. These are signs of potential sequence overlap, which requires capture-group verification before using the splits for independent evaluation. The 4-class training annotations also contain one pile box with invalid dimensions. The 10-class variant passed the positive box-dimension and image-reference checks and is the starting candidate for regrouping by capture sequence. Both variants label visible roadside piles. Overflowing bins and independent Indian street photos still require separate evidence.

The local Torch environment reported a CPU build and no available CUDA device. No training run was started during this audit.

## Annotation and evaluation

- Box the visible waste deposit or drain hazard. Record overflow and visible dumped piles as separate garbage subtypes. Record uncovered drains, damaged covers, and visible obstructions as separate drain subtypes. Refer uncertain scenes for review and record ordinary bins, clear drains, and isolated litter as hard negatives where appropriate.
- Preserve the source, license evidence, attribution, content checksum, and capture site or sequence for each admitted image. Keep near duplicates, video sequences, and repeated views of a site together when splitting data.
- Reserve independently sourced Indian street-level photos for the final test, including phone viewpoints, shadows, occlusion, and both target categories. Fix the scoring threshold on training and validation data before inspecting final test results. Report precision, recall, mAP50, and mAP50–95 by category with split sizes and failure examples.

The two categories remain manual in the hosted pilot until license, annotation, and independent evaluation evidence supports a new model release.
