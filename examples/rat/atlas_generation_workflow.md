# Atlas generation workflow

1. **Template generation:** Build the SWC female rat template using `brainglobe-template-builder` (SLURM wrapper + template builder script).
2. **Template registration:** Register the WHS SD template to the SWC female rat template → WHS SD template in SWC female rat template space + transforms.
3. **Annotation registration:** Apply the transforms to the WHS SD annotations → WHS SD annotations in SWC female rat template space.
4. **Manual correction:** Correct anatomical boundaries where the registration was inaccurate → manually corrected annotations + additional transforms, where applicable.
5. **Annotation cleaning:** Remove annotations that have no corresponding anatomical structures in the SWC female rat template → cleaned, manually corrected annotations.
6. **Atlas packaging:** Package the atlas using `brainglobe-atlasapi` (SWC female rat template + cleaned annotations + `labels.ilf`).


Scripts and data: `/ceph/_projects/rat_atlas/publication/paper/data/atlas_generation_workflow`


To publish:

- [x] template generation script and wrapper
- [x] transforms (in [CCF translator](https://github.com/brainglobe/brainglobe-ccf-translator/commit/501c8f3))
- [x] annotation cleaning script
- [x] final template + annotations (already on GIN)
- [x] packaging  script (already in brainglobe-atlasapi)
