import pandas as pd
from tavily import TavilyClient
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import json
import os
from datetime import datetime

# 🔑 CONFIGURATION DES CLÉS
TAVILY_API_KEY = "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"
tavily = TavilyClient(api_key=TAVILY_API_KEY)

# 📧 CONFIGURATION EMAIL (À remplir)
EMAIL_EXPEDITEUR = "Entrer l'email ici"
EMAIL_MOT_DE_PASSE = "tvzootibdnrdeukj" 
EMAIL_DESTINATAIRE = "Entrer l'email ici"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# 📂 FICHIERS DE SUIVI
HISTORIQUE_FILE = "/Users/thegreatest/Downloads/veille_historique_liens.json"

CATEGORIES = {
    "Règlementaire": "actualités normes archivage santé France, RGPD santé, HDS, conservation dossier patient loi 2024",
    "Concurrentiel": "acteurs archivage numérique santé, Iron Mountain Santé, Spark Archives, nouveaux entrants archivage médical",
    "Commercial": "appels d'offres archivage hôpitaux, contrats archivage externalisé santé, marché archivage médical",
    "Technique": "innovation archivage données de santé, IA indexation dossiers médicaux, interopérabilité FHIR archivage"
}

def charger_historique():
    if os.path.exists(HISTORIQUE_FILE):
        with open(HISTORIQUE_FILE, 'r') as f:
            return json.load(f)
    return []

def sauvegarder_historique(historique):
    with open(HISTORIQUE_FILE, 'w') as f:
        json.dump(historique, f)

def generer_resume_ia(url):
    try:
        res_ia = tavily.search(
            query=f"Fais un résumé synthétique en 2 ou 3 phrases, EN FRANÇAIS, de cet article sur l'archivage santé : {url}",
            search_depth="advanced",
            include_answer=True,
            max_results=1
        )
        return res_ia.get('answer', "Résumé non disponible.")
    except:
        return "Erreur lors de la génération du résumé."

def executer_veille_hebdo():
    print(f"🚀 Lancement de la veille Santé - {datetime.now().strftime('%d/%m/%Y')}")
    historique = charger_historique()
    rapport_html = "<h2>Rapport Hebdomadaire de Veille Archivage Santé</h2>"
    nouveaux_articles_trouves = False
    nouvel_historique = historique.copy()

    for cat, query in CATEGORIES.items():
        print(f"🔍 Recherche catégorie : {cat}...")
        # Ajout de topic='news' pour ne récupérer que les actualités fraîches
        results = tavily.search(query=query, search_depth="advanced", topic="news", max_results=5)
        articles = results.get('results', [])
        
        section_content = f"<h3>📂 {cat}</h3><ul>"
        cat_has_new = False

        for art in articles:
            if art['url'] not in historique:
                nouveaux_articles_trouves = True
                cat_has_new = True
                print(f"  ✨ Nouveau : {art['title'][:50]}...")
                
                resume = generer_resume_ia(art['url'])
                section_content += f"<li><b>{art['title']}</b><br><i>Résumé :</i> {resume}<br><a href='{art['url']}'>Lire l'article</a> (Score: {art['score']})</li><br>"
                nouvel_historique.append(art['url'])
        
        section_content += "</ul>"
        if cat_has_new:
            rapport_html += section_content
        else:
            rapport_html += f"<h3>📂 {cat}</h3><p>Aucune nouveauté cette semaine.</p>"

    if nouveaux_articles_trouves:
        envoyer_email(rapport_html)
        sauvegarder_historique(nouvel_historique)
        print("✅ Veille terminée et email envoyé.")
    else:
        print("ℹ️ Rien de nouveau à signaler cette semaine.")

def envoyer_email(contenu_html):
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_EXPEDITEUR
        msg['To'] = EMAIL_DESTINATAIRE
        msg['Subject'] = f"📊 Veille Archivage Santé - {datetime.now().strftime('%d/%m/%Y')}"

        msg.attach(MIMEText(contenu_html, 'html'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_EXPEDITEUR, EMAIL_MOT_DE_PASSE)
        server.send_message(msg)
        server.quit()
    except Exception as e:
        print(f"❌ Erreur lors de l'envoi de l'email : {e}")

if __name__ == "__main__":
    executer_veille_hebdo()
