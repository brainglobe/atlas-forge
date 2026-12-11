
from brainglobe_template_builder.preprocess import preprocess
from brainglobe_template_builder.utils.preproc_config import PreprocConfig, MaskConfig
from pathlib import Path

if __name__ == "__main__":
    output_dir = Path.home() / "dev/brainglobe/atlas-forge/short-tailed-bat/data"
    config = PreprocConfig(output_dir=output_dir, mask=MaskConfig(), pad_pixels=30)
    preprocess(output_dir/"standardised/standardised_images.csv", config=config)
