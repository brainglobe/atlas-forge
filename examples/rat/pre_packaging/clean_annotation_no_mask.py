import nibabel as nib
import numpy as np

# ------------------------------------------------------------------
# 1. LOAD TEMPLATE + ANNOTATION (NIfTI)
# ------------------------------------------------------------------
tmpl_img = nib.load("template_sharpen_shapeupdate_orig-asr_aligned.nii.gz")
ann_img = nib.load("manually_corrected2_ants_multilabel_sigma2.nii.gz")

tmpl = tmpl_img.get_fdata()
ann = ann_img.get_fdata()

affine = tmpl_img.affine  # keep affine for saving

print("Loaded volumes:", tmpl.shape, ann.shape)


ann_clean = ann.copy()

to_remove = [41, 42, 45, 504, 119, 120, 121, 85, 162]

for rid in to_remove:
    ann_clean[ann_clean == rid] = 0

print("Removed region IDs:", to_remove)


clean_img = nib.Nifti1Image(
    ann_clean.astype(np.int32),
    affine,
)
nib.save(clean_img, "cleaned_no_mask_manually_corrected2_ants_multilabel_sigma2.nii.gz")

print(
    "Saved cleaned annotation -> "
    "cleaned_no_mask_manually_corrected2_ants_multilabel_sigma2.nii.gz"
)
