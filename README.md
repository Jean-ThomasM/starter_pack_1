Simplon - Data Engineer ARA-HDF 2025/2027 - Jean-Thomas Miquelot
14/10/2025
Starter stack pour Data Engineers - Partie 1

Ce script corresponds à la partie 2 du brief "Starter stack pour Data Engineers - Partie 1"

Ce qu'il fait :
- importe les données demandées sous forme de dataframes pandas
- les nettoie, les filtre
- les joint dans un df global
- crée les csv journaliers et les exportes
- crée un df aggrégé par jour/ville/channel
- exporte le df global ainsi que le df aggregé vers une bdd sqlite3

Si j'avais eu plus de temps, j'aurais travaillé sur :
- la gestion des dtypes (notamment les dates) dans les df
- la création d'une bdd plus robuste avec des dtype spécifiques pour chaque colonne
- la gestion des erreurs, si il y a la moindre erreur, le script plante.
- la gestion des chemins de fichiers avec pathlib

