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
- `postes.json` : postes sources (nom, tension, position approximative) ; `communes.json` et `centrales.json` y renvoient par leur rang
- `d3.min.js` : D3 7.9.0 (licence ISC)
- `outils/telecharger.sh` : télécharge les sources et relance `outils/build.py` (`data.json`), `outils/communes.py` (`communes.json`), `outils/desserte.py` (`postes.json` et liens commune – poste) et `outils/centrales.py` (`centrales.json`)

La position et l'étiquette des centrales nucléaires sont saisies dans `index.html`.

## Sources

- Tracés et postes : © contributeurs OpenStreetMap, licence ODbL, via [PyPSA-Eur 0.8](https://zenodo.org/records/23896564) et, pour le 150 kV, [cette extraction](https://zenodo.org/records/18712831)
- Longueurs de circuits : [RTE, ODRÉ](https://odre.opendatasoft.com/explore/dataset/longueur-departement-circuit-file-pylone/), Licence Ouverte 2.0
- Centrales : [registre national des installations de production et de stockage](https://odre.opendatasoft.com/explore/dataset/registre-national-installation-production-stockage-electricite-agrege/), ODRÉ, Licence Ouverte 2.0, au 31 octobre 2026 ; quelques positions : powerplantmatching
- Communes et populations : `@etalab/decoupage-administratif` ; positions : GeoNames (CC BY 4.0, via `all-the-cities`), sinon centre du territoire communal
- Fonds de carte : france-geojson, Natural Earth (world-atlas)

## Quel poste alimente quelle commune ?

Le lien est constaté quand une installation de la commune, raccordée en HTA ou BT, dépend du poste dans le registre national (21 759 communes). Sinon il est estimé d'après les 5 communes liées les plus proches (12 621 communes, 94 % de réussite sur des communes connues). Une centrale n'alimente jamais une commune en particulier : l'électricité se mélange dans le réseau.

## Limites

« En service » est l'état administratif du registre, pas la disponibilité du jour. La plupart des centrales sont placées au centre de leur commune.

Les tracés 45, 63 et 90 kV, le réseau de distribution, les réseaux propres à la Corse, l'outre-mer et la liaison Savoie-Piémont ne sont pas représentés. Les tracés sont simplifiés : ne pas les utiliser pour des travaux près des lignes.
