import streamlit as st
import pandas as pd
import pdfplumber
import io, os, re, json
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

st.set_page_config(page_title="BIM CLASH ANALYST", page_icon="🏗️", layout="wide")
st.title("🏗️ BIM CLASH ANALYST")
st.caption("Assistant d'analyse des conflits BIM — multi-projets | Excel & PDF")

ALIASES = {
 "ID":["id","identifiant","clash id","id clash","n° clash","numero clash"],
 "TYPE IFC (A)":["type ifc (a)","type ifc a","ifc type a","type a","categorie ifc a"],
 "NOM A":["nom a","element a","élément a","objet a","name a"],
 "TYPE IFC (B)":["type ifc (b)","type ifc b","ifc type b","type b","categorie ifc b"],
 "NOM B":["nom b","element b","élément b","objet b","name b"],
 "QUANTITÉ":["quantité","quantite","quantity","nombre"],
 "VOLUME":["volume","volume intersection","intersection volume"],
 "SURFACE":["surface","surface intersection","intersection area"],
 "IMAGE":["image","illustration","capture"],
 "GRAVITÉ":["gravité","gravite","severity","priorité","priorite"],
 "ACTION CORRECTIVE":["action corrective","correction","solution","action","corrective action"]
}
REQUIRED=["ID","TYPE IFC (A)","NOM A","TYPE IFC (B)","NOM B"]
OPTIONAL=["QUANTITÉ","VOLUME","SURFACE","IMAGE","GRAVITÉ","ACTION CORRECTIVE"]

def norm(x):
    return re.sub(r"\s+"," ",str(x).strip().lower().replace("_"," "))

def map_columns(df):
    lookup={norm(c):c for c in df.columns}
    mapping={}
    for target, names in ALIASES.items():
        for n in [target]+names:
            if norm(n) in lookup:
                mapping[target]=lookup[norm(n)]; break
    return mapping

def read_upload(upload):
    name=upload.name.lower()
    if name.endswith((".xlsx",".xlsm")):
        xls=pd.ExcelFile(upload)
        candidates=[]
        for sheet in xls.sheet_names:
            d=pd.read_excel(xls,sheet_name=sheet)
            if not d.empty:
                m=map_columns(d)
                candidates.append((len(m),sheet,d,m))
        if not candidates: raise ValueError("Aucune feuille exploitable.")
        _,sheet,df,m=max(candidates,key=lambda x:x[0])
        return df,m,f"Feuille Excel : {sheet}"
    if name.endswith(".xls"):
        raise ValueError("Le format .xls ancien n'est pas pris en charge dans ce prototype. Enregistre le fichier en .xlsx.")
    if name.endswith(".pdf"):
        pages=[]
        with pdfplumber.open(upload) as pdf:
            for p in pdf.pages:
                for table in (p.extract_tables() or []):
                    if table and len(table)>1:
                        pages.append(pd.DataFrame(table[1:],columns=table[0]))
        if not pages: raise ValueError("Aucun tableau détecté dans le PDF. Un PDF scanné nécessite une étape OCR qui n'est pas encore intégrée.")
        best=max(pages,key=lambda d:len(map_columns(d)))
        m=map_columns(best)
        return best,m,"Tableau extrait du PDF"
    raise ValueError("Format non pris en charge. Utilise .xlsx ou PDF numérique.")

def clean_data(df,m):
    out=pd.DataFrame()
    for col in ALIASES:
        if col in m: out[col]=df[m[col]]
        else: out[col]=None
    out=out.dropna(how="all",subset=["ID","NOM A","NOM B"])
    for c in ["ID","TYPE IFC (A)","NOM A","TYPE IFC (B)","NOM B","GRAVITÉ","ACTION CORRECTIVE"]:
        out[c]=out[c].apply(lambda x: "" if pd.isna(x) else str(x).strip())
    for c in ["QUANTITÉ","VOLUME","SURFACE"]:
        out[c]=pd.to_numeric(out[c],errors="coerce")
    return out.reset_index(drop=True)

def classify_gravity(x):
    s=norm(x)
    if any(k in s for k in ["critique","critical"]): return "Critique"
    if any(k in s for k in ["majeur","major","high"]): return "Majeur"
    if any(k in s for k in ["mineur","minor","low"]): return "Mineur"
    return "À vérifier"

def heuristic_action(r):
    a=norm(r.get("TYPE IFC (A)","")); b=norm(r.get("TYPE IFC (B)",""))
    na=str(r.get("NOM A","")); nb=str(r.get("NOM B",""))
    structural=("beam","column","slab","footing","member","poutre","poteau","dalle","fondation")
    net=("pipe","duct","cable","conduit","distribution","flow","réseau","reseau")
    astruct=any(x in a for x in structural); bstruct=any(x in b for x in structural)
    anet=any(x in a for x in net); bnet=any(x in b for x in net)
    if (astruct and bnet) or (bstruct and anet):
        return ("Étudier le déplacement ou la réorganisation du réseau en conflit, après vérification des pentes, diamètres, réservations, accès de maintenance et contraintes de passage. "
                "Ne pas modifier l'élément structurel sans étude et validation formelle de l'ingénieur structure. "
                "HYPOTHÈSE IA – VALIDATION REQUISE")
    if anet and bnet:
        return ("Étudier une réorganisation coordonnée des cheminements des deux réseaux, en vérifiant les pentes, rayons de courbure, distances de sécurité, accessibilité et maintenance. "
                "HYPOTHÈSE IA – VALIDATION REQUISE")
    if "wall" in a or "wall" in b or "mur" in a or "mur" in b:
        return ("Vérifier si un ajustement local du réseau ou une réservation est techniquement possible, après contrôle de la nature du mur, de sa fonction, des exigences incendie/acoustiques et des réseaux intégrés. "
                "Aucune réservation ne doit être exécutée sans validation de la discipline responsable. HYPOTHÈSE IA – VALIDATION REQUISE")
    return ("Données insuffisantes pour déterminer une solution précise. Faire examiner la géométrie, la fonction et les contraintes des deux éléments par les coordinateurs des disciplines concernées. "
            "PROPOSITION CORRECTIVE NON DÉTERMINABLE AVEC LES DONNÉES DISPONIBLES")

def estimate_duration(r):
    action=str(r.get("ACTION PROPOSÉE / RETENUE", r.get("ACTION CORRECTIVE","")))
    if not action or "non déterminable" in norm(action): return "À estimer"
    a=norm(r.get("TYPE IFC (A)","")); b=norm(r.get("TYPE IFC (B)",""))
    disciplines=set(re.findall(r"\b(arc|strc?|me[p]?|mep)\b",norm(str(r.get("ID","")))))
    vol=r.get("VOLUME")
    qty=r.get("QUANTITÉ")
    structural=any(x in a+" "+b for x in ["beam","column","slab","poutre","poteau","dalle"])
    network=any(x in a+" "+b for x in ["pipe","duct","cable","conduit"])
    if structural: return "10 jours ou plus"
    if len(disciplines)>=2 or (pd.notna(qty) and qty>5): return "5 jours"
    if network: return "2 jours" if pd.isna(vol) or vol<100000 else "3 jours"
    return "1 jour" if pd.isna(vol) or vol<10000 else "3 jours"

def build_outputs(df, project):
    data=df.copy()
    data["GRAVITÉ NORMALISÉE"]=data["GRAVITÉ"].apply(classify_gravity)
    data["ACTION PROPOSÉE / RETENUE"]=data.apply(lambda r: r["ACTION CORRECTIVE"] if str(r["ACTION CORRECTIVE"]).strip() else heuristic_action(r),axis=1)
    data["ORIGINE ACTION"]=data["ACTION CORRECTIVE"].apply(lambda x:"Action renseignée dans le registre" if str(x).strip() else "Hypothèse IA – validation requise")
    data["DURÉE ESTIMÉE"]=data.apply(estimate_duration,axis=1)
    grav=[]
    for g in ["Critique","Majeur","Mineur","À vérifier"]:
        ids=data.loc[data["GRAVITÉ NORMALISÉE"]==g,"ID"].tolist()
        grav.append({"GRAVITÉ":g,"IDENTIFIANTS DES CLASHS":" ; ".join(ids),"NOMBRE DE CLASHS":len(ids)})
    schedule=pd.DataFrame({"ID":data["ID"]})
    for d in ["1 jour","2 jours","3 jours","5 jours","10 jours ou plus","À estimer"]:
        schedule[d]=data["DURÉE ESTIMÉE"].apply(lambda x:"☒" if x==d else "☐")
    return data,pd.DataFrame(grav),schedule

def excel_bytes(details,gravity,schedule):
    wb=Workbook(); ws=wb.active; ws.title="Analyse détaillée"
    for title,df in [("Analyse détaillée",details),("Gravité",gravity),("Planning",schedule)]:
        sh=wb[title] if title in wb.sheetnames else wb.create_sheet(title)
        sh.append(list(df.columns))
        for row in df.itertuples(index=False,name=None): sh.append([None if pd.isna(v) else v for v in row])
        for c in sh[1]:
            c.font=Font(bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="24415E")
        sh.freeze_panes="A2"; sh.auto_filter.ref=sh.dimensions
        for col in sh.columns:
            letter=get_column_letter(col[0].column)
            sh.column_dimensions[letter].width=min(55,max(14,max(len(str(x.value or "")) for x in col)+2))
    if "Sheet" in wb.sheetnames: del wb["Sheet"]
    b=io.BytesIO(); wb.save(b); return b.getvalue()

with st.sidebar:
    st.subheader("Paramètres du projet")
    project=st.text_input("Nom du projet",placeholder="Nom du projet analysé")
    context=st.text_area("Contexte / contraintes particulières (facultatif)",height=120)
    st.caption("Les données de chaque analyse sont traitées indépendamment. Aucun contexte SNOWDON n'est imposé.")

upload=st.file_uploader("Déposer un registre de conflits (.xlsx ou PDF numérique)",type=["xlsx","xlsm","xls","pdf"])
if upload:
    try:
        raw,mapping,source=read_upload(upload)
        st.info(source)
        missing=[c for c in REQUIRED if c not in mapping]
        if missing:
            st.error("Colonnes indispensables non reconnues : "+", ".join(missing))
            st.write("Colonnes détectées :",list(raw.columns))
            st.stop()
        df=clean_data(raw,mapping)
        if df.empty: st.error("Aucun conflit exploitable trouvé."); st.stop()
        st.success(f"{len(df)} conflit(s) chargé(s).")
        with st.expander("Aperçu du registre extrait",expanded=True): st.dataframe(df,use_container_width=True)
        details,gravity,schedule=build_outputs(df,project or "Projet non renseigné")
        st.subheader("Synthèse")
        c1,c2,c3=st.columns(3)
        c1.metric("Conflits analysés",len(details))
        c2.metric("Actions à valider",int((details["ORIGINE ACTION"]!="Action renseignée dans le registre").sum()))
        c3.metric("Durées à estimer",int((details["DURÉE ESTIMÉE"]=="À estimer").sum()))
        st.subheader("1 — Regroupement par gravité"); st.dataframe(gravity,use_container_width=True)
        st.subheader("2 — Planning estimatif"); st.dataframe(schedule,use_container_width=True)
        st.subheader("3 — Analyse détaillée"); st.dataframe(details,use_container_width=True)
        report=f"""# Rapport d'analyse BIM Clash\n\n**Projet :** {project or 'Non renseigné'}  \n**Fichier :** {upload.name}  \n**Date :** {datetime.now().strftime('%d/%m/%Y %H:%M')}  \n**Conflits analysés :** {len(details)}\n\n## Périmètre et limites\nAnalyse fondée sur les données extraites du registre fourni. Les propositions IA sont des hypothèses à valider par les coordinateurs compétents. La détection géométrique reste du ressort de l'outil BIM de coordination.\n\n## Répartition par gravité\n{gravity.to_markdown(index=False)}\n\n## Actions correctives\n{details[['ID','ACTION PROPOSÉE / RETENUE','ORIGINE ACTION']].to_markdown(index=False)}\n\n## Estimation indicative des durées\n{schedule.to_markdown(index=False)}\n\n## Réserves\nLes durées sont indicatives. Le volume d'intersection ne détermine pas seul le temps de correction. Toute intervention structurelle exige l'étude et la validation de l'ingénieur structure. Les éléments illisibles ou absents doivent être vérifiés par les experts.\n"""
        st.download_button("Télécharger le rapport Markdown",report.encode("utf-8"),"rapport_analyse_bim.md","text/markdown")
        st.download_button("Télécharger les trois livrables Excel",excel_bytes(details,gravity,schedule),"livrables_bim_clash.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    except Exception as e:
        st.error(f"Impossible d'analyser le fichier : {e}")
else:
    st.markdown("### Fonctionnement\n1. Déposez le registre Excel ou PDF.\n2. Vérifiez l'aperçu des données extraites.\n3. Consultez les regroupements, propositions correctives et durées.\n4. Téléchargez les livrables.\n\n**Important :** ce prototype applique des règles déterministes et des propositions prudentes. La connexion d'un modèle de langage pour une analyse contextuelle approfondie et l'OCR des PDF scannés constituent les prochaines améliorations.")
