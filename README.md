# Real-Time Urban Mobility Intelligence

Projet individuel — EFREI M2 DE2 — Intégration et Déploiement Continu.

## 1. Présentation du projet

Ce projet permet de collecter, traiter, stocker et visualiser les données des véhicules Dott à Paris, enrichies avec les données météorologiques d'Open-Meteo.

L'objectif est de suivre la disponibilité estimée des véhicules, leur niveau de batterie, leur autonomie et leur évolution dans le temps.

## 2. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python / Pandas | Pipeline ETL |
| PostgreSQL | Données courantes et indicateurs agrégés |
| Cassandra | Historisation distribuée |
| FastAPI | API REST |
| Streamlit / Plotly | Dashboard métier interactif |
| Pytest | Tests automatisés |
| Docker / Docker Compose | Conteneurisation |
| Jenkins | Intégration continue |
| SonarQube | Analyse de qualité du code |
| Docker Hub | Publication des images |
| Prometheus / cAdvisor | Collecte des métriques techniques |
| Grafana | Supervision technique |

## 3. Architecture

Le pipeline ETL collecte périodiquement les données des API Dott et Open-Meteo.

Les données sont nettoyées, normalisées et enregistrées dans PostgreSQL et Cassandra.

FastAPI expose les données au dashboard Streamlit.

Cassandra fonctionne avec trois nœuds, un facteur de réplication de 3 et un niveau de cohérence QUORUM pour les écritures du pipeline.

Prometheus et Grafana assurent la supervision des conteneurs.

## 4. Sources de données

- Dott GBFS : https://gbfs.api.ridedott.com/public/v2/paris/gbfs.json
- Open-Meteo : https://api.open-meteo.com/v1/forecast

Le pipeline transforme les niveaux de batterie en pourcentages et les autonomies en kilomètres. Il traite également les valeurs manquantes, les doublons et les coordonnées invalides.

La disponibilité est estimée à partir des attributs is_disabled et is_reserved. Elle ne constitue pas une garantie de disponibilité commerciale.

## 5. Installation et lancement

Prérequis : Git, Docker et Docker Compose.

Cloner le projet :

```bash
git clone -b dev https://github.com/Yac-Leb/efrei-real-time-urban-mobility-starter.git
cd efrei-real-time-urban-mobility-starter
```

Créer un fichier .env à partir de .env.example et renseigner les paramètres nécessaires, notamment le mot de passe PostgreSQL.

Démarrer les services :

```bash
docker compose up -d
```

Vérifier le cluster Cassandra :

```bash
docker compose exec cassandra1 nodetool status
```

Une fois les trois nœuds disponibles, initialiser le schéma Cassandra :

```bash
docker compose cp database/cassandra_init.cql cassandra1:/tmp/cassandra_init.cql
docker compose exec cassandra1 cqlsh -f /tmp/cassandra_init.cql
```

Le pipeline ETL effectue une collecte périodique toutes les cinq minutes, hors durée de traitement.

## 6. Interfaces disponibles

| Service | Adresse locale |
|---|---|
| Dashboard Streamlit | http://localhost:8501 |
| Documentation FastAPI | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |
| Jenkins | http://localhost:8080 |
| SonarQube | http://localhost:9000 |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

## 7. API REST

| Endpoint | Description |
|---|---|
| GET /health | Vérification des connexions aux bases |
| GET /vehicles | Liste et filtrage des véhicules |
| GET /metrics | Derniers indicateurs de flotte |
| GET /metrics/history | Historique des indicateurs |
| GET /vehicles/{vehicle_id}/history | Historique d'un véhicule |
| GET /weather | Données météorologiques |

## 8. Tests et qualité du code

Exécution des tests :

```bash
python -m pip install -r requirements.txt
python -m pytest --cov --cov-report=term-missing --cov-report=xml:coverage.xml
```

Résultats obtenus :

- 42 tests réussis.
- Couverture de code : 91,40 %.
- Seuil minimal de couverture : 80 %.
- Quality Gate SonarQube validé.

La couverture concerne principalement le pipeline ETL, les clients API, les connexions aux bases de données et le backend. Le frontend a été vérifié manuellement.

## 9. Intégration continue

Démarrage de Jenkins et SonarQube :

```bash
docker compose -f ci/docker-compose.yml up -d
```

Le pipeline Jenkins réalise les étapes suivantes :

1. Récupération du code depuis GitHub.
2. Installation des dépendances.
3. Exécution des tests automatisés.
4. Génération du rapport de couverture.
5. Analyse SonarQube et vérification du Quality Gate.
6. Construction de l'image Docker.
7. Publication sur Docker Hub.

Une image est identifiée par le hash court du commit Git et également publiée avec le tag latest.

Les identifiants sensibles sont gérés par Jenkins Credentials.

## 10. Monitoring

Démarrage de la supervision :

```bash
docker compose -f monitoring/docker-compose.yml up -d
```

Configurer une source de données Prometheus dans Grafana avec l'adresse :

http://prometheus:9090

Importer le dashboard JSON disponible dans le dossier monitoring.

Les indicateurs techniques permettent de suivre :

- La consommation CPU des conteneurs.
- La consommation mémoire.
- Le nombre de conteneurs Cassandra détectés.

Ce dernier indicateur mesure la présence des conteneurs et non la santé interne du cluster Cassandra.

## 11. Résilience Cassandra

Le cluster Cassandra comporte trois instances distinctes disposant chacune de son propre volume persistant.

Les lectures et écritures avec les niveaux de cohérence ONE, QUORUM et ALL ont été validées lorsque les trois nœuds étaient actifs.

Un scénario d'arrêt d'un nœud a également été testé. Les scénarios complets de convergence et de panne de deux nœuds n'ont pas été finalisés.

## 12. Limites du projet

Le déploiement distant sur AWS et Kubernetes n'a pas été finalisé.

L'application est fonctionnelle dans un environnement local Docker Compose. Le pipeline d'intégration continue et la publication automatique des images Docker sont opérationnels, mais le déploiement continu distant n'est pas réalisé.

Les trois instances Cassandra sont hébergées sur une même machine physique.

## 13. Arrêt des services

```bash
docker compose -f monitoring/docker-compose.yml stop
docker compose -f ci/docker-compose.yml stop
docker compose stop
```

## 14. Liens du projet

- GitHub : https://github.com/Yac-Leb/efrei-real-time-urban-mobility-starter
- Docker Hub : https://hub.docker.com/r/yacinelebkiri/urban-mobility
- Branche de développement : dev
