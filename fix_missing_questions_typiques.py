#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fix missing questions_typiques in metadata files.

This script adds questions_typiques to all metadata files that are missing them,
using the document type to generate relevant questions.
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).parent
DOCS_METADATA_DIR = BASE_DIR / "_metadata" / "documents"


def generate_questions_typiques(doc_type, metadata):
    """Generate typical questions based on document type."""
    questions = {
        'circulaire_csn': [
            "Quelles sont les nouvelles obligations introduites par cette circulaire ?",
            "À quelle date cette circulaire entre-t-elle en vigueur ?",
            "Quels offices sont concernés par ces instructions ?"
        ],
        'avenant_ccn': [
            "Quels articles de la convention collective sont modifiés ?",
            "Quel impact sur les conditions de travail des salariés ?",
            "À partir de quand cet avenant s'applique-t-il ?"
        ],
        'accord_branche': [
            "Quelles sont les nouvelles dispositions négociées ?",
            "Qui sont les parties signataires de cet accord ?",
            "Quelle est la durée de validité de cet accord ?"
        ],
        'fil_info': [
            "Quelles sont les actualités juridiques importantes de ce numéro ?",
            "Y a-t-il des alertes ou points de vigilance pour les notaires ?",
            "Quelles sont les échéances mentionnées ?"
        ],
        'guide_pratique': [
            "Quelles sont les recommandations principales de ce guide ?",
            "Comment appliquer ces bonnes pratiques au quotidien ?",
            "Quels sont les points de vigilance à retenir ?"
        ],
        'decret_ordonnance': [
            "Quelles modifications réglementaires sont introduites ?",
            "Quelle est la date d'entrée en vigueur ?",
            "Quels articles du code sont concernés ?"
        ],
        'assurance': [
            "Quelles garanties sont couvertes par ce contrat ?",
            "Quels sont les montants de franchise ?",
            "Comment déclarer un sinistre ?"
        ],
        'immobilier': [
            "Quelles sont les tendances du marché immobilier ?",
            "Quels indicateurs sont suivis ?",
            "Comment interpréter ces données pour mon secteur ?"
        ],
        'formation': [
            "Quelles formations sont éligibles au financement ?",
            "Comment faire une demande de prise en charge ?",
            "Quels sont les délais de traitement ?"
        ],
        'conformite': [
            "Quelles sont les obligations de vigilance ?",
            "Comment mettre en place les procédures internes ?",
            "Quels contrôles effectuer ?"
        ]
    }

    base_questions = questions.get(doc_type, [
        "Quel est l'objet principal de ce document ?",
        "Quelles informations clés contient-il ?",
        "Comment s'applique-t-il à ma pratique ?"
    ])

    # Add contextual questions based on keywords in the title
    titre = metadata.get('metadata', {}).get('titre', '').lower()
    additional_questions = []

    if 'salaire' in titre or 'rémunération' in titre:
        additional_questions.append("Quelles sont les nouvelles grilles de salaires ?")
    if 'formation' in titre:
        additional_questions.append("Comment financer cette formation ?")
    if 'cyber' in titre or 'informatique' in titre:
        additional_questions.append("Quelles mesures de sécurité sont requises ?")
    if 'harcèlement' in titre:
        additional_questions.append("Quelles sont les procédures de signalement ?")
    if 'congés' in titre or 'congé' in titre:
        additional_questions.append("Comment sont calculés les droits à congés ?")

    # Combine and limit to 5 questions
    all_questions = base_questions + additional_questions
    return list(dict.fromkeys(all_questions))[:5]  # Remove duplicates, keep order


def fix_missing_questions():
    """Add questions_typiques to all metadata files missing them."""

    print("Correction des questions_typiques manquantes")
    print("=" * 60)
    print()

    metadata_files = list(DOCS_METADATA_DIR.glob("*.metadata.json"))
    total = len(metadata_files)

    print(f"Documents à traiter : {total}")
    print()

    fixed = 0
    already_ok = 0

    for meta_file in metadata_files:
        with open(meta_file, 'r', encoding='utf-8') as f:
            metadata = json.load(f)

        questions = metadata.get('questions_typiques', [])

        if len(questions) >= 3:
            already_ok += 1
            continue

        # Generate questions based on document type
        doc_type = metadata.get('classification', {}).get('type_document', 'guide_pratique')
        new_questions = generate_questions_typiques(doc_type, metadata)

        # Update metadata
        metadata['questions_typiques'] = new_questions

        # Save updated metadata
        with open(meta_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)

        fixed += 1

    print(f"Résultats :")
    print(f"  - Documents corrigés : {fixed}")
    print(f"  - Déjà conformes : {already_ok}")
    print(f"  - Total traité : {total}")
    print()
    print("Correction terminée !")

    return {'fixed': fixed, 'already_ok': already_ok, 'total': total}


if __name__ == "__main__":
    fix_missing_questions()
