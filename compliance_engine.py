"""
Classification de risque et génération de documents de conformité EU AI Act.
Basé sur Règlement (UE) 2024/1689 (AI Act) — Annexe III.
"""

HIGH_RISK_SECTORS = [
    "santé", "médical", "diagnostic", "ressources humaines", "recrutement",
    "crédit", "banque", "finance", "éducation", "justice", "police",
    "infrastructure critique", "migration", "biométrie"
]

PROHIBITED_USES = [
    "scoring social", "manipulation subliminale", "surveillance de masse",
    "reconnaissance émotionnelle lieu public", "profilage racial"
]

def classify_risk(data: dict) -> str:
    sector  = data.get("sector", "").lower()
    use_case = data.get("use_case", "").lower()
    affects_people = data.get("affects_people", False)
    automated_decision = data.get("automated_decision", False)

    for p in PROHIBITED_USES:
        if p in use_case:
            return "inacceptable"

    for s in HIGH_RISK_SECTORS:
        if s in sector or s in use_case:
            if affects_people or automated_decision:
                return "haut_risque"

    if automated_decision and affects_people:
        return "risque_limité"

    return "risque_minimal"

RISK_LABELS = {
    "inacceptable":  "🚫 Risque INACCEPTABLE",
    "haut_risque":   "🔴 Haut Risque",
    "risque_limité": "🟡 Risque Limité",
    "risque_minimal":"🟢 Risque Minimal",
}

CHECKLIST_MAP = {
    "inacceptable": [
        {"id":1, "text":"⛔ Ce système est INTERDIT par l'AI Act (Art. 5). Il ne peut pas être mis sur le marché européen.", "mandatory": True},
        {"id":2, "text":"Consulter immédiatement un juriste spécialisé en droit de l'IA.", "mandatory": True},
    ],
    "haut_risque": [
        {"id":1,  "text":"Établir un système de gestion des risques documenté (Art. 9)", "mandatory": True},
        {"id":2,  "text":"Mettre en place une gouvernance des données d'entraînement (Art. 10)", "mandatory": True},
        {"id":3,  "text":"Rédiger la documentation technique complète (Art. 11 + Annexe IV)", "mandatory": True},
        {"id":4,  "text":"Créer une notice d'utilisation pour les déployeurs (Art. 13)", "mandatory": True},
        {"id":5,  "text":"Mettre en œuvre un contrôle humain effectif (Art. 14)", "mandatory": True},
        {"id":6,  "text":"Garantir exactitude, robustesse et cybersécurité (Art. 15)", "mandatory": True},
        {"id":7,  "text":"S'inscrire dans la base de données UE (Art. 71)", "mandatory": True},
        {"id":8,  "text":"Obtenir le marquage CE avant commercialisation (Art. 48)", "mandatory": True},
        {"id":9,  "text":"Tenir un registre de journalisation automatique (Art. 12)", "mandatory": True},
        {"id":10, "text":"Désigner un responsable conformité IA interne", "mandatory": False},
    ],
    "risque_limité": [
        {"id":1, "text":"Obligation de transparence : informer les utilisateurs qu'ils interagissent avec une IA (Art. 50)", "mandatory": True},
        {"id":2, "text":"Marquer tout contenu généré par IA (deepfake, texte) (Art. 50)", "mandatory": True},
        {"id":3, "text":"Documenter les capacités et limitations du système", "mandatory": False},
    ],
    "risque_minimal": [
        {"id":1, "text":"Aucune obligation réglementaire spécifique obligatoire sous l'AI Act", "mandatory": False},
        {"id":2, "text":"Recommandé : suivre les codes de conduite volontaires de l'UE", "mandatory": False},
        {"id":3, "text":"Recommandé : documenter le système pour traçabilité interne", "mandatory": False},
    ],
}

def generate_checklist(risk_level: str, data: dict) -> dict:
    return {
        "label":    RISK_LABELS.get(risk_level, risk_level),
        "items":    CHECKLIST_MAP.get(risk_level, []),
        "deadline": "2 août 2026" if risk_level == "haut_risque" else "N/A",
    }

def generate_pdf_report(data: dict, risk_level: str) -> bytes:
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        import io, datetime

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4,
                                leftMargin=2*cm, rightMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)
        styles = getSampleStyleSheet()
        story  = []

        BLUE  = colors.HexColor("#1a56db")
        RED   = colors.HexColor("#e02424")
        GREEN = colors.HexColor("#057a55")
        GRAY  = colors.HexColor("#6b7280")

        title_style = ParagraphStyle("Title", parent=styles["Title"],
                                     textColor=BLUE, fontSize=22, spaceAfter=6)
        h2_style    = ParagraphStyle("H2", parent=styles["Heading2"],
                                     textColor=BLUE, fontSize=14, spaceBefore=14, spaceAfter=4)
        body_style  = ParagraphStyle("Body", parent=styles["Normal"],
                                     fontSize=10, leading=14, spaceAfter=4)
        meta_style  = ParagraphStyle("Meta", parent=styles["Normal"],
                                     fontSize=9, textColor=GRAY)

        risk_colors = {"haut_risque": RED, "risque_limité": colors.orange,
                       "risque_minimal": GREEN, "inacceptable": colors.black}
        risk_color  = risk_colors.get(risk_level, BLUE)

        # Header
        story.append(Paragraph("ComplyAI — Rapport de Conformité EU AI Act", title_style))
        story.append(Paragraph(f"Généré le {datetime.date.today().strftime('%d/%m/%Y')} | Règlement (UE) 2024/1689", meta_style))
        story.append(HRFlowable(width="100%", thickness=2, color=BLUE, spaceAfter=12))

        # Project info
        story.append(Paragraph("Informations du projet", h2_style))
        info_data = [
            ["Nom du projet",   data.get("project_name", "—")],
            ["Secteur",         data.get("sector", "—")],
            ["Cas d'usage",     data.get("use_case", "—")],
            ["Décision auto.",  "Oui" if data.get("automated_decision") else "Non"],
            ["Impact humain",   "Oui" if data.get("affects_people") else "Non"],
        ]
        t = Table(info_data, colWidths=[5*cm, 12*cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#f3f4f6")),
            ("FONTNAME",   (0,0), (0,-1), "Helvetica-Bold"),
            ("FONTSIZE",   (0,0), (-1,-1), 10),
            ("GRID",       (0,0), (-1,-1), 0.5, colors.HexColor("#d1d5db")),
            ("PADDING",    (0,0), (-1,-1), 6),
        ]))
        story.append(t)
        story.append(Spacer(1, 12))

        # Risk level
        story.append(Paragraph("Niveau de risque", h2_style))
        rl = RISK_LABELS.get(risk_level, risk_level)
        risk_style = ParagraphStyle("Risk", parent=styles["Normal"],
                                    fontSize=16, textColor=risk_color,
                                    fontName="Helvetica-Bold", spaceAfter=6)
        story.append(Paragraph(rl, risk_style))
        if risk_level == "haut_risque":
            story.append(Paragraph("⚠️ Deadline de conformité obligatoire : <b>2 août 2026</b>", body_style))
        story.append(Spacer(1, 8))

        # Checklist
        story.append(Paragraph("Checklist de conformité", h2_style))
        checklist = generate_checklist(risk_level, data)
        for item in checklist["items"]:
            bullet = "●" if item["mandatory"] else "○"
            label  = " [OBLIGATOIRE]" if item["mandatory"] else " [Recommandé]"
            story.append(Paragraph(f"{bullet} {item['text']}<font color='gray' size='8'>{label}</font>",
                                   body_style))

        story.append(Spacer(1, 14))
        story.append(HRFlowable(width="100%", thickness=1, color=GRAY))
        story.append(Spacer(1, 6))
        footer = ParagraphStyle("Footer", parent=styles["Normal"], fontSize=8, textColor=GRAY)
        story.append(Paragraph("ComplyAI — Ce rapport est fourni à titre informatif. "
                                "Il ne constitue pas un avis juridique.", footer))

        doc.build(story)
        return buf.getvalue()

    except ImportError:
       return b"%PDF - reportlab non installe. Installez avec: pip install reportlab"
