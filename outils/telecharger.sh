#!/usr/bin/env bash
# Télécharge les sources puis régénère data.json. Usage : outils/telecharger.sh
set -euo pipefail
racine=$(cd "$(dirname "$0")/.." && pwd)
d=$racine/sources
mkdir -p "$d"/{osm,gb,npm}
get(){ curl -fsSL -o "$1" "$2"; }
raw=https://raw.githubusercontent.com
get "$d/regions.geojson" $raw/gregoiredavid/france-geojson/master/regions-version-simplifiee.geojson
get "$d/dep.geojson" $raw/gregoiredavid/france-geojson/master/departements-version-simplifiee.geojson
get "$d/pp.csv" $raw/PyPSA/powerplantmatching/master/powerplants.csv
get "$d/longueurs.json" https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/longueur-departement-circuit-file-pylone/exports/json
for f in lines links buses; do get "$d/osm/$f.csv" https://zenodo.org/api/records/23896564/files/$f.csv/content; done
for f in lines buses; do get "$d/gb/$f.csv" https://zenodo.org/api/records/18712831/files/$f.csv/content; done
curl -fsSL https://registry.npmjs.org/world-atlas/-/world-atlas-2.0.2.tgz | tar xz -C "$d/npm" package/countries-50m.json
python3 "$racine/outils/build.py" "$d" "$racine/data.json"
