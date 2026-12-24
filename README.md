# carte-des-reseaux-electriques-de-france

Carte interactive du réseau électrique à haute tension de la France métropolitaine : lignes 400, 225 et 150 kV, liaisons à courant continu, postes, centrales nucléaires et longueurs de circuits par région.

## Voir la carte

La page charge `data.json`, il faut donc un petit serveur local :

```sh
python3 -m http.server 8000
```

Puis ouvrir http://localhost:8000.

## Fichiers

- `index.html` : la page
- `data.json` : données générées (un enregistrement par ligne)
- `d3.min.js` : D3 7.9.0 (licence ISC)
- `outils/telecharger.sh` : télécharge les sources et relance `outils/build.py`, qui écrit `data.json`

Les centrales nucléaires sont saisies directement dans `index.html`.

## Sources

- Tracés et postes : © contributeurs OpenStreetMap, licence ODbL, via [PyPSA-Eur 0.8](https://zenodo.org/records/23896564) et, pour le 150 kV, [cette extraction](https://zenodo.org/records/18712831)
- Longueurs de circuits : [RTE, ODRÉ](https://odre.opendatasoft.com/explore/dataset/longueur-departement-circuit-file-pylone/), Licence Ouverte 2.0
- Centrales : powerplantmatching
- Fonds de carte : france-geojson, Natural Earth (world-atlas)

## Limites

Les tracés 45, 63 et 90 kV, le réseau de distribution, les réseaux propres à la Corse, l'outre-mer et la liaison Savoie-Piémont ne sont pas représentés. Les tracés sont simplifiés : ne pas les utiliser pour des travaux près des lignes.
