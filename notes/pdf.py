from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generer_bulletin_pdf(bulletin):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    elements = []

    eleve = bulletin["eleve"]
    elements.append(Paragraph("Bulletin scolaire", styles["Title"]))
    elements.append(Spacer(1, 0.3 * cm))
    elements.append(
        Paragraph(
            f"Élève : {eleve.nom} {eleve.prenom} ({eleve.matricule})", styles["Normal"]
        )
    )
    elements.append(Paragraph(f"Classe : {eleve.classe or '—'}", styles["Normal"]))
    elements.append(
        Paragraph(f"Trimestre : {bulletin['trimestre']}", styles["Normal"])
    )
    elements.append(Spacer(1, 0.6 * cm))

    data = [["Matière", "Moyenne / 20", "Coefficient", "Nb notes"]]
    for ligne in bulletin["lignes"]:
        data.append(
            [
                ligne["matiere"].nom,
                f"{ligne['moyenne']:.2f}",
                str(ligne["coefficient"]),
                str(ligne["nb_notes"]),
            ]
        )

    if len(data) == 1:
        data.append(["Aucune note enregistrée", "-", "-", "-"])

    table = Table(data, colWidths=[7 * cm, 4 * cm, 3 * cm, 3 * cm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f3f4f6")]),
            ]
        )
    )
    elements.append(table)
    elements.append(Spacer(1, 0.8 * cm))

    moyenne = bulletin["moyenne_generale"]
    moyenne_str = f"{moyenne:.2f} / 20" if moyenne is not None else "Non disponible"
    elements.append(Paragraph(f"<b>Moyenne générale : {moyenne_str}</b>", styles["Heading2"]))

    doc.build(elements)
    buffer.seek(0)
    return buffer
