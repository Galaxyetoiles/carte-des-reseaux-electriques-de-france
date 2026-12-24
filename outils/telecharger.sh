#!/usr/bin/env bash
# Télécharge les sources puis régénère les fichiers .json de la page. Usage : outils/telecharger.sh
set -euo pipefail
racine=$(cd "$(dirname "$0")/.." && pwd)
d=$racine/sources
mkdir -p "$d"/{osm,gb,npm,decoupage}
get(){ curl -fsSL -o "$1" "$2"; }
raw=https://raw.githubusercontent.com
get "$d/regions.geojson" $raw/gregoiredavid/france-geojson/master/regions-version-simplifiee.geojson
get "$d/dep.geojson" $raw/gregoiredavid/france-geojson/master/departements-version-simplifiee.geojson
get "$d/pp.csv" $raw/PyPSA/powerplantmatching/master/powerplants.csv
get "$d/longueurs.json" https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/longueur-departement-circuit-file-pylone/exports/json
champs=nominstallation,codeinseecommune,commune,codedepartement,regime,filiere,technologie,combustible,puismaxinstallee,energieannuelleglissanteinjectee,datemiseenservice_date,gestionnaire,postesource,tensionraccordement,codeeicresourceobject
odre=https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets
registre=$odre/registre-national-installation-production-stockage-electricite-agrege/exports/json
get "$d/postes-rte.json" $odre/postes-electriques-rte/exports/json
liens=postesource,codeinseecommune,tensionraccordement
get "$d/postes-communes.json" "$registre?select=$liens,count(*)%20as%20n&where=postesource%20is%20not%20null%20and%20codeinseecommune%20is%20not%20null&group_by=$liens"
get "$d/registre.json" "$registre?select=$champs&where=puismaxinstallee%3E%3D1000"
for f in lines links buses; do get "$d/osm/$f.csv" https://zenodo.org/api/records/23896564/files/$f.csv/content; done
for f in lines buses; do get "$d/gb/$f.csv" https://zenodo.org/api/records/18712831/files/$f.csv/content; done
curl -fsSL https://registry.npmjs.org/world-atlas/-/world-atlas-2.0.2.tgz | tar xz -C "$d/npm" package/countries-50m.json
get "$d/communes.geojson" $raw/gregoiredavid/france-geojson/master/communes.geojson
curl -fsSL https://registry.npmjs.org/@etalab/decoupage-administratif/-/decoupage-administratif-6.1.0.tgz | tar xz -C "$d/decoupage" --strip-components=2 package/data/communes.json
curl -fsSL https://registry.npmjs.org/all-the-cities/-/all-the-cities-3.1.0.tgz | tar xz -C "$d" --strip-components=1 package/cities.pbf
python3 "$racine/outils/build.py" "$d" "$racine/data.json"
python3 "$racine/outils/communes.py" "$d" "$racine/communes.json"
python3 "$racine/outils/desserte.py" "$d" "$racine/communes.json" "$racine/postes.json"
python3 "$racine/outils/centrales.py" "$d" "$racine/centrales.json"
