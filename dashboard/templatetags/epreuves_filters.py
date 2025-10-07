from django import template
from epreuves.models import Epreuve

register = template.Library()

@register.filter
def get_epreuves_count(classe, period):
    """
    Retourne le nombre d'épreuves pour une classe, semestre et trimestre donnés
    
    Usage dans le template:
    {{ classe|get_epreuves_count:"1:1" }}  -> Semestre 1, Trimestre 1
    {{ classe|get_epreuves_count:"2:3" }}  -> Semestre 2, Trimestre 3
    """
    try:
        semestre, trimestre = period.split(':')
        semestre = int(semestre)
        trimestre = int(trimestre)
        
        count = Epreuve.objects.filter(
            matiere__classe=classe,
            semestre=semestre,
            trimestre=trimestre
        ).count()
        
        return count
    except (ValueError, AttributeError):
        return 0


@register.simple_tag
def epreuves_count_by_period(classe, semestre, trimestre):
    """
    Alternative en tant que simple_tag
    
    Usage dans le template:
    {% epreuves_count_by_period classe 1 1 %}
    """
    try:
        count = Epreuve.objects.filter(
            matiere__classe=classe,
            semestre=semestre,
            trimestre=trimestre
        ).count()
        return count
    except:
        return 0


@register.filter
def pluralize_fr(value, arg="s"):
    """
    Pluralise en français
    
    Usage:
    {{ count }} épreuve{{ count|pluralize_fr }}
    """
    try:
        if int(value) <= 1:
            return ""
        return arg
    except (ValueError, TypeError):
        return ""


@register.filter
def get_niveau_display(classe):
    """
    Retourne 'Collège' ou 'Lycée' selon la classe
    """
    classe_nom = classe.nom.lower()
    
    if any(niveau in classe_nom for niveau in ['6ème', '6eme', '5ème', '5eme', '4ème', '4eme', '3ème', '3eme', 'sixieme', 'cinquieme', 'quatrieme', 'troisieme']):
        return 'Collège'
    else:
        return 'Lycée'


@register.filter
def get_niveau_code(classe):
    """
    Retourne 'college' ou 'lycee' pour les filtres
    """
    classe_nom = classe.nom.lower()
    
    if any(niveau in classe_nom for niveau in ['6ème', '6eme', '5ème', '5eme', '4ème', '4eme', '3ème', '3eme', 'sixieme', 'cinquieme', 'quatrieme', 'troisieme']):
        return 'college'
    else:
        return 'lycee'