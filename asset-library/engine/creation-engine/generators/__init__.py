"""Python that makes the shapes and cloths of the assets. Generators of assets that rest lie in unintegrated and can still be used from here."""
from pathlib import Path
RESTING=Path(__file__).resolve().parents[3]/'unintegrated/creation-engine'
if (RESTING/'generators').is_dir():__path__.append(str(RESTING/'generators'))
