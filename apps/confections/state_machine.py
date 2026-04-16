"""
Machine à état pour le cycle de vie des Commandes.
Chaque statut ne peut transitionner que vers les statuts autorisés ci-dessous.
"""

# Transitions autorisées: {statut_source: [statuts_possibles]}
TRANSITIONS_AUTORISEES = {
    'EN_COURS':       ['ATTENTE_TISSU', 'ANNULE'],
    'ATTENTE_TISSU':  ['COUPE', 'ANNULE'],
    'COUPE':          ['BRODERIE', 'PIQUAGE', 'ANNULE'],
    'BRODERIE':       ['PIQUAGE', 'ANNULE'],
    'PIQUAGE':        ['FINITION', 'ANNULE'],
    'FINITION':       ['ESSAYAGE', 'PRET'],
    'ESSAYAGE':       ['PRET', 'FINITION'],  # Retour possible si retouche
    'PRET':           ['LIVRAISON'],
    'LIVRAISON':      ['TERMINE'],
    'TERMINE':        [],
    'ANNULE':         [],
}


def peut_transitionner(statut_actuel: str, nouveau_statut: str) -> bool:
    """Vérifie si la transition est légale."""
    return nouveau_statut in TRANSITIONS_AUTORISEES.get(statut_actuel, [])


class TransitionInvalideError(Exception):
    """Levée si on tente une transition interdite."""
    def __init__(self, statut_actuel, nouveau_statut):
        self.message = (
            f"Transition interdite: '{statut_actuel}' → '{nouveau_statut}'. "
            f"Transitions autorisées : {TRANSITIONS_AUTORISEES.get(statut_actuel, [])}"
        )
        super().__init__(self.message)
