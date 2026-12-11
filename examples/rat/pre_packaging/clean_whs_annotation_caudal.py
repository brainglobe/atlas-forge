"""Clean registered WHS annotations in SWC template space.

Run from the directory containing TEMPLATE and ANNOTATION.
Requires NumPy, SciPy and NiBabel. Inputs must already share a voxel grid.
Mask distances and Gaussian sigma are expressed in voxels.
"""

import nibabel as nib
import numpy as np
from scipy import ndimage as ndi

# =====================================================================
# 1. INPUTS AND PARAMETERS
# =====================================================================
TEMPLATE = 'template_sharpen_shapeupdate_orig-asr_aligned.nii.gz'
ANNOTATION = 'manually_corrected2_ants_multilabel_sigma2.nii.gz'

# Intensity-based tissue detection and constrained expansion.
THRESHOLD = 0.40
SECONDARY_THRESHOLD = 0.25
TISSUE_PADDING = 2

# Smooth both binary masks independently; optional envelope expansion.
SMOOTH_SIGMA = 3
ENVELOPE_PADDING = 0

# Clip only the caudal portion (zero-based axis 0 index).
CLIP_START = 685

# Protected IDs bypass the tissue mask, but NOT the anatomical envelope.
PROTECTED_IDS = [33, 5, 4, 125, 159]

# These IDs are removed globally, including outside the clipping zone.
TO_REMOVE = [41, 42, 45, 504, 119, 120, 85, 162]

# Encode all adjustable parameters in output filenames.
suffix = (f'th{THRESHOLD:.2f}_sec{SECONDARY_THRESHOLD:.2f}_'
          f'tpad{TISSUE_PADDING}_sig{SMOOTH_SIGMA:g}_epad{ENVELOPE_PADDING}_'
          f'start{CLIP_START}_prot' + '-'.join(map(str, PROTECTED_IDS))
          + '_rm' + '-'.join(map(str, TO_REMOVE)))

# =====================================================================
# 2. HELPER FUNCTIONS
# =====================================================================
def save_mask(mask, prefix):
    """Save a binary mask as uint8 in template spatial coordinates."""
    path = f'{prefix}_{suffix}.nii.gz'
    nib.save(nib.Nifti1Image(mask.astype(np.uint8), tmpl_img.affine), path)
    print('Saved:', path, flush=True)


def smooth(mask):
    """Gaussian-smooth a binary mask and re-threshold at 0.5.

    This modifies mask boundaries, not the anatomical label IDs.
    A non-positive sigma disables smoothing.
    """
    if SMOOTH_SIGMA <= 0:
        return mask.copy()
    values = ndi.gaussian_filter(mask.astype(np.float32), SMOOTH_SIGMA,
                                 mode='constant', cval=0.0)
    return values >= 0.5

# =====================================================================
# 3. LOAD INPUT VOLUMES
# =====================================================================
tmpl_img = nib.load(TEMPLATE)
ann_img = nib.load(ANNOTATION)
# Float32 limits memory consumption; load the annotation later.
tmpl = tmpl_img.get_fdata(dtype=np.float32, caching='unchanged')
print('Loaded volumes:', tmpl.shape, ann_img.shape, flush=True)

# =====================================================================
# 4. BUILD THE INTENSITY-BASED TISSUE MASK
# =====================================================================
# 4a. Threshold and keep the largest 3D connected component.
# SciPy's default connectivity is face connectivity (6 neighbours in 3D).
core = tmpl > THRESHOLD
components, count = ndi.label(core)
if count == 0:
    raise RuntimeError('No tissue components found.')
sizes = np.bincount(components.ravel())
sizes[0] = 0  # Ignore background.
core = components == sizes.argmax()
del components, sizes

# 4b. Fill enclosed 3D cavities. Cavities connected to the exterior
# may remain unfilled. No morphological closing/opening is performed.
core = ndi.binary_fill_holes(core)

# 4c. Expand only into adjacent voxels above the secondary threshold.
# Existing core voxels are retained, even if below this threshold.
if TISSUE_PADDING > 0:
    core = ndi.binary_dilation(core, iterations=TISSUE_PADDING,
                               mask=tmpl > SECONDARY_THRESHOLD)
del tmpl

# 4d. Smooth the tissue boundary. Keep the unsmoothed core for section-wise
# envelope construction; the two masks are derived independently.
tissue = smooth(core)
print('Tissue mask complete.', flush=True)

# =====================================================================
# 5. BUILD THE ANATOMICAL PROTECTION ENVELOPE
# =====================================================================
# Fill enclosed holes in each 2D slice along all three axes.
# Union the results: a voxel enclosed in ANY orientation is included.
# Always fill slices of the same core, not the progressively filled union.
envelope = core.copy()
for axis in range(3):
    source = np.moveaxis(core, axis, 0)
    target = np.moveaxis(envelope, axis, 0)
    for i in range(source.shape[0]):
        target[i] |= ndi.binary_fill_holes(source[i])
    print(f'Envelope: completed axis {axis}', flush=True)
    del source, target
del core

# Smooth the envelope, then optionally add unrestricted padding.
# With ENVELOPE_PADDING = 0, no additional outer margin is applied.
envelope = smooth(envelope)
if ENVELOPE_PADDING > 0:
    envelope = ndi.binary_dilation(envelope, iterations=ENVELOPE_PADDING)

save_mask(tissue, 'tissue_mask')
save_mask(envelope, 'protection_mask')

# =====================================================================
# 6. COMBINE MASKS WITH LABEL-SPECIFIC PROTECTION
# =====================================================================
# Ordinary labels require BOTH masks. Protected labels require only
# the envelope. No label outside the envelope can survive clipping.
# Assumes the registered annotation contains integer region IDs.
ann = np.array(ann_img.dataobj, dtype=np.int32, copy=True)
final_mask = tissue & envelope
del tissue
for rid in PROTECTED_IDS:
    final_mask |= (ann == rid) & envelope
del envelope
save_mask(final_mask, 'clean_mask')

# =====================================================================
# 7. CLIP CAUDAL ANNOTATIONS
# =====================================================================
# Slicing creates a view of ann; assignment updates the original array.
# Only axis 0 indices >= CLIP_START are clipped. No labels are generated.
caudal = ann[CLIP_START:]
caudal[~final_mask[CLIP_START:]] = 0
del caudal, final_mask

# =====================================================================
# 8. REMOVE UNWANTED REGION IDS GLOBALLY
# =====================================================================
# Explicit removal takes precedence over protection, everywhere.
for rid in TO_REMOVE:
    ann[ann == rid] = 0
print('Removed IDs:', TO_REMOVE, flush=True)

# =====================================================================
# 9. SAVE CLEANED ANNOTATION
# =====================================================================
output = f'cleaned_caudal_mask_{suffix}_' + ANNOTATION
nib.save(nib.Nifti1Image(ann, tmpl_img.affine), output)
print('Saved:', output, flush=True)
