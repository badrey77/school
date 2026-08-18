from io import BytesIO

from django.conf import settings
from django.utils.translation import get_language, gettext as _
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

_ARABIC_FONTS_REGISTERED = False


def _registrer_polices_arabes():
    global _ARABIC_FONTS_REGISTERED
    if _ARABIC_FONTS_REGISTERED:
        return
    fonts_dir = settings.BASE_DIR / "static" / "fonts"
    pdfmetrics.registerFont(TTFont("Amiri", fonts_dir / "Amiri-Regular.ttf"))
    pdfmetrics.registerFont(TTFont("Amiri-Bold", fonts_dir / "Amiri-Bold.ttf"))
    _ARABIC_FONTS_REGISTERED = True


def _formater_texte(texte):
    """Reshape + réordonne le texte arabe pour un rendu correct (ReportLab
    ne gère pas nativement la liaison des lettres ni l'algorithme bidi)."""
    if get_language() != "ar":
        return texte
    import arabic_reshaper
    from bidi.algorithm import get_display

    return get_display(arabic_reshaper.reshape(str(texte)))


def generer_bulletin_pdf(bulletin):
    est_arabe = get_language() == "ar"
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()

    if est_arabe:
        _registrer_polices_arabes()
        alignement = TA_RIGHT
        police, police_titre = "Amiri", "Amiri-Bold"
    else:
        alignement = TA_LEFT
        police, police_titre = "Helvetica", "Helvetica-Bold"

    styles["Title"].fontName = police_titre
    styles["Title"].alignment = alignement
    styles["Normal"].fontName = police
    styles["Normal"].alignment = alignement
    styles["Heading2"].fontName = police_titre
    styles["Heading2"].alignment = alignement

    elements = []
    eleve = bulletin["eleve"]
    elements.append(Paragraph(_formater_texte(_("Bulletin scolaire")), styles["Title"]))
    elements.append(Spacer(1, 0.3 * cm))
    elements.append(
        Paragraph(
            _formater_texte(
                _("Élève : %(nom)s %(prenom)s (%(matricule)s)")
                % {"nom": eleve.nom, "prenom": eleve.prenom, "matricule": eleve.matricule}
            ),
            styles["Normal"],
        )
    )
    elements.append(
        Paragraph(
            _formater_texte(_("Classe : %(classe)s") % {"classe": eleve.classe or "—"}),
            styles["Normal"],
        )
    )
    elements.append(
        Paragraph(
            _formater_texte(_("Trimestre : %(trimestre)s") % {"trimestre": bulletin["trimestre"]}),
            styles["Normal"],
        )
    )
    elements.append(Spacer(1, 0.6 * cm))

    entetes = [_("Matière"), _("Moyenne / 20"), _("Coefficient"), _("Nb notes")]
    data = [[_formater_texte(entete) for entete in entetes]]
    for ligne in bulletin["lignes"]:
        data.append(
            [
                _formater_texte(ligne["matiere"].nom),
                f"{ligne['moyenne']:.2f}",
                str(ligne["coefficient"]),
                str(ligne["nb_notes"]),
            ]
        )

    if len(data) == 1:
        data.append([_formater_texte(_("Aucune note enregistrée")), "-", "-", "-"])

    colonnes = [7 * cm, 4 * cm, 3 * cm, 3 * cm]
    if est_arabe:
        data = [list(reversed(ligne)) for ligne in data]
        colonnes = list(reversed(colonnes))

    table = Table(data, colWidths=colonnes)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), police_titre),
                ("FONTNAME", (0, 1), (-1, -1), police),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f4f6")]),
            ]
        )
    )
    elements.append(table)
    elements.append(Spacer(1, 0.8 * cm))

    moyenne = bulletin["moyenne_generale"]
    moyenne_str = f"{moyenne:.2f} / 20" if moyenne is not None else _("Non disponible")
    texte_moyenne = _("Moyenne générale : %(moyenne)s") % {"moyenne": moyenne_str}
    elements.append(
        Paragraph(f"<b>{_formater_texte(texte_moyenne)}</b>", styles["Heading2"])
    )

    doc.build(elements)
    buffer.seek(0)
    return buffer
