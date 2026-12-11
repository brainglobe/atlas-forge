from brainglobe_template_builder.standardise import standardise

from pathlib import Path
if __name__ == "__main__":
    source_csv = Path.home()/"dev/brainglobe/atlas-forge/short-tailed-bat/Carollia_perspicillata.csv"
    output_dir = Path.home()/"dev/brainglobe/atlas-forge/short-tailed-bat/data/"
    output_vox_size = 100
    standardise(source_csv=source_csv, output_dir=output_dir, output_vox_size=output_vox_size)
