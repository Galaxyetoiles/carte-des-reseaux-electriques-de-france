# carte-des-reseaux-electriques-de-france

Carte interactive du réseau électrique à haute tension de la France métropolitaine : lignes 400, 225 et 150 kV, liaisons à courant continu, postes, centrales nucléaires et longueurs de circuits par région. Les 34 746 communes apparaissent au fil du zoom et se trouvent par la recherche.

## Voir la carte

La page charge ses données par `fetch`, il faut donc un petit serveur local :

```sh
python3 -m http.server 8000
```

Puis ouvrir http://localhost:8000.

## Fichiers

- `index.html` : la page
- `data.json` : données générées (un enregistrement par ligne)
- `communes.json` : nom, département, population, longitude, latitude de chaque commune
- `centrales.json` : centrales de plus de 1 MW, avec puissance, état et production sur 12 mois
- `d3.min.js` : D3 7.9.0 (licence ISC)
- `outils/telecharger.sh` : télécharge les sources et relance `outils/build.py` (`data.json`), `outils/communes.py` (`communes.json`) et `outils/centrales.py` (`centrales.json`)

La position et l'étiquette des centrales nucléaires sont saisies dans `index.html`.

## Sources

- Tracés et postes : © contributeurs OpenStreetMap, licence ODbL, via [PyPSA-Eur 0.8](https://zenodo.org/records/23896564) et, pour le 150 kV, [cette extraction](https://zenodo.org/records/18712831)
- Longueurs de circuits : [RTE, ODRÉ](https://odre.opendatasoft.com/explore/dataset/longueur-departement-circuit-file-pylone/), Licence Ouverte 2.0
- Centrales : [registre national des installations de production et de stockage](https://odre.opendatasoft.com/explore/dataset/registre-national-installation-production-stockage-electricite-agrege/), ODRÉ, Licence Ouverte 2.0, au 31 octobre 2026 ; quelques positions : powerplantmatching
- Communes et populations : `@etalab/decoupage-administratif` ; positions : GeoNames (CC BY 4.0, via `all-the-cities`), sinon centre du territoire communal
- Fonds de carte : france-geojson, Natural Earth (world-atlas)

## Limites

« En service » est l'état administratif du registre, pas la disponibilité du jour. La plupart des centrales sont placées au centre de leur commune.

Les tracés 45, 63 et 90 kV, le réseau de distribution, les réseaux propres à la Corse, l'outre-mer et la liaison Savoie-Piémont ne sont pas représentés. Les tracés sont simplifiés : ne pas les utiliser pour des travaux près des lignes.
