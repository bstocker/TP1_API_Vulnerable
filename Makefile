# TP1 : commandes utiles (tapez `make` pour l'aide)
PY ?= python3
EX ?=
F ?=
OU ?=
QUI ?=
URL ?=
N ?= 10

.PHONY: aide check preuves voir croiser echantillon api appel essais console registre rattrapage

aide:
	@echo "make check                         vérifie tous les exercices (EX=3 pour un seul)"
	@echo "make preuves                       contrôle que les preuves n'ont pas été modifiées"
	@echo "make voir F=P-04                   affiche une preuve en tableau"
	@echo "make voir F=P-04 OU=role=admin     n'affiche que certaines lignes"
	@echo "make croiser                       rapproche les comptes et le fichier RH"
	@echo "make echantillon N=10              tire 10 comptes au hasard et compte les anomalies"
	@echo "make console                       ouvre la console de supervision comme un inconnu"
	@echo "make appel QUI=intervenant URL=/planning   interroge l'API"
	@echo "make essais                        essaie 20 mauvais mots de passe sur le compte de test"
	@echo "make registre                      produit livrables/registre-constats.md"
	@echo "make rattrapage EX=3               charge la solution des exercices 1 à 3 pour continuer"

check:
	@$(PY) outils/verifier.py $(EX)
preuves:
	@$(PY) outils/preuves.py integrite
voir:
	@$(PY) outils/preuves.py voir "$(F)" "$(OU)"
croiser:
	@$(PY) outils/preuves.py croiser
echantillon:
	@$(PY) outils/preuves.py echantillon $(N)
api:
	@$(PY) outils/appel.py demarrer
appel:
	@$(PY) outils/appel.py appel "$(QUI)" "$(URL)"
essais:
	@$(PY) outils/appel.py essais
console:
	@$(PY) outils/appel.py console
registre:
	@$(PY) outils/registre.py
rattrapage:
	@$(PY) outils/rattrapage.py $(EX)
