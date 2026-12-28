# Guide de durcissement interne : accès SSH aux serveurs

SSH est le service qui permet d'administrer un serveur à distance. Ce guide (critère **PSSI-10**) fixe les réglages
attendus. Il s'inspire des recommandations de l'ANSSI.

| Réglage | Valeur attendue | Pourquoi |
|---|---|---|
| `PermitRootLogin` | `no` | « root » a tous les droits et n'est à personne : on se connecte d'abord avec son compte nominatif |
| `PasswordAuthentication` | `no` | Un mot de passe se devine, une clé non |
| `PubkeyAuthentication` | `yes` | On se connecte avec une clé |
| `PermitEmptyPasswords` | `no` | Aucun compte sans mot de passe |
| `MaxAuthTries` | `3` ou moins | Limite les essais par connexion |
| `X11Forwarding` | `no` | Fonction inutile sur un serveur |
| `LogLevel` | `VERBOSE` | On garde la trace de la clé utilisée |
| `ClientAliveInterval` | `300` ou moins | Ferme les sessions oubliées |
