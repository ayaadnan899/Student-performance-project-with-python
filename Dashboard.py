
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from click import style

# ===============================
# AUTHENTIFICATION SIMPLE
# ===============================
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.role = None

def login():
    st.sidebar.subheader("🔐 Connexion")

    username = st.sidebar.text_input("Utilisateur")
    password = st.sidebar.text_input("Mot de passe", type="password")
    role = st.sidebar.selectbox("Rôle", ["Admin", "Prof"])

    if st.sidebar.button("Se connecter"):
        if (username == "admin" and password == "admin123") or \
           (username == "prof" and password == "prof123"):
            st.session_state.authenticated = True
            st.session_state.role = role
            st.success("Connexion réussie")
        else:
            st.error("Identifiants incorrects")

if not st.session_state.authenticated:
    login()
    st.stop()

# ===============================
# CONFIGURATION GÉNÉRALE
# ===============================
st.set_page_config(
    page_title="Dashboard Scolarité",
    page_icon="🎓",
    layout="wide"
)

# ===============================
# STYLE SIMPLE (CSS)
# ===============================

st.markdown("""
<style>

/* Background général */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0a1f44, #102a56);
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #081a36;
}

/* Titres */
h1, h2, h3, h4 {
    color: #ffffff;
}

/* Texte normal */
p, label, span {
    color: #e6ecf5;
}

/* Cartes métriques */
.metric-box {
    background-color: #ffffff;
    padding: 15px;
    border-radius: 12px;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.3);
    text-align: center;
}

/* Tableaux */
[data-testid="stDataFrame"] {
    background-color: white;
    border-radius: 10px;
}

/* Boutons */
.stButton > button {
    background-color: #1e90ff;
    color: white;
    border-radius: 8px;
    border: none;
}

.stButton > button:hover {
    background-color: #187bcd;
}

/* Selectbox & slider */
[data-baseweb="select"] > div {
    background-color: white;
}

</style>
""", unsafe_allow_html=True)

# ===============================
# CHARGEMENT DES DONNÉES
# ===============================
@st.cache_data
def load_data():
    return pd.read_csv(r'C:\Users\hp\Desktop\student_perf\student-mat.csv', sep=";")

df = load_data()
df['Success'] = (df['G3'] >= 10).astype(int)

# ===============================
# SIDEBAR (MENU)
# ===============================
st.sidebar.title("📌 Menu")

page = st.sidebar.radio(
    "Navigation",
    [
        "📊 Vue Générale",
        "🔍 Filtres & Recherche",
        "📈 Statistiques",
        "🏆 Classement",
        "📱 Scan Présence",
        "➕ Ajouter Étudiant",
        "📄 Données",
        "📤 Upload Documents"
    ]
)
st.sidebar.success(f"Connecté en tant que {st.session_state.role}")

if st.sidebar.button("🔓 Déconnexion"):
    st.session_state.authenticated = False
    st.experimental_rerun()
if page == "📱 Scan Présence" and st.session_state.role == "Prof":
        st.warning("⛔ Accès réservé à l'Admin")
        st.stop()
if page == "➕ Ajouter Étudiant" and st.session_state.role != "Admin":
    st.warning("⛔ Accès réservé à l'Admin")
    st.stop()
# ===============================
# FILTRES GLOBAUX
# ===============================
st.sidebar.subheader("🎯 Filtres")

age_range = st.sidebar.slider("Âge", 15, 22, (15, 22))
sex_filter = st.sidebar.multiselect("Sexe", df['sex'].unique(), default=df['sex'].unique())

filtered_df = df[
    (df['age'].between(age_range[0], age_range[1])) &
    (df['sex'].isin(sex_filter))
]

# ===============================
# PAGE 1 : VUE GÉNÉRALE
# ===============================
if page == "📊 Vue Générale":
    st.title("🎓 Dashboard Performance Scolaire")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("👨‍🎓 Étudiants", filtered_df.shape[0])

    with col2:
        st.metric("✅ Taux de réussite",
                  f"{filtered_df['Success'].mean()*100:.2f}%")

    with col3:
        st.metric("📉 Absences moyennes",
                  f"{filtered_df['absences'].mean():.1f}")

    st.divider()

    st.subheader("📦 Absences vs Réussite")
    fig, ax = plt.subplots()
    filtered_df.boxplot(column="absences", by="Success", ax=ax)
    ax.set_title("")
    ax.set_xlabel("Réussite (0 = Échec, 1 = Succès)")
    ax.set_ylabel("Absences")
    st.pyplot(fig)

# ===============================
# PAGE 2 : FILTRES & RECHERCHE
# ===============================
elif page == "🔍 Filtres & Recherche":
    st.title("🔍 Recherche Étudiant")

    min_note = st.slider("Note minimale G3", 0, 20, 10)
    success_only = st.checkbox("Afficher seulement les réussites")

    search_df = filtered_df[filtered_df['G3'] >= min_note]

    if success_only:
        search_df = search_df[search_df['Success'] == 1]

    st.write(f"📌 Résultats : {search_df.shape[0]} étudiants")
    st.dataframe(search_df)

# ===============================
# PAGE 3 : STATISTIQUES & GRAPHES
# ===============================
elif page == "📈 Statistiques":
    st.title("📈 Analyse Statistique")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 Répartition des notes G3")
        fig1, ax1 = plt.subplots()
        ax1.hist(filtered_df['G3'], bins=10)
        ax1.set_xlabel("Note finale G3")
        ax1.set_ylabel("Nombre d'étudiants")
        st.pyplot(fig1)

    with col2:
        st.subheader("⚖️ Réussite par sexe")
        fig2, ax2 = plt.subplots()
        filtered_df.groupby("sex")["Success"].mean().plot(kind="bar", ax=ax2)
        ax2.set_ylabel("Taux de réussite")
        st.pyplot(fig2)

# ===============================
# PAGE 4 : DONNÉES
# ===============================
elif page == "📄 Données":
    st.title("📄 Données complet")
    st.dataframe(filtered_df)

    st.download_button(
        label="⬇️ Télécharger les données filtrées",
        data=filtered_df.to_csv(index=False),
        file_name="students_filtered.csv",
        mime="text/csv"
    )
# ===============================
# PAGE 5 : CLASSEMENT
# ===============================
elif page == "🏆 Classement":
    st.title("🏆 Classement des Meilleurs Étudiants")

    st.info("Classement basé sur la note finale G3")

    top_n = st.slider("Nombre d'étudiants à afficher", 5, 30, 10)

    ranking_df = filtered_df.sort_values(by="G3", ascending=False).head(top_n)

    ranking_df = ranking_df.reset_index(drop=True)
    ranking_df.index = ranking_df.index + 1

    st.dataframe(ranking_df[['sex', 'age', 'G1', 'G2', 'G3', 'absences']])

    # Graphique Top étudiants
    st.subheader("📊 Top étudiants (G3)")
    fig, ax = plt.subplots()
    ax.bar(ranking_df.index, ranking_df['G3'])
    ax.set_xlabel("Classement")
    ax.set_ylabel("Note G3")
    st.pyplot(fig)
# ===============================
# PAGE 6 : SCAN PRÉSENCE
# ===============================
elif page == "📱 Scan Présence":
    st.title("📱 Scan de Présence (Simulation QR / Badge)")

    st.warning("Simulation pédagogique – pas de vrai QR")

    # Créer un ID étudiant simulé
    df['student_id'] = df.index + 1000

    student_ids = df['student_id'].tolist()

    scanned_id = st.selectbox("Scanner le badge / QR (ID Étudiant)", student_ids)

    student = df[df['student_id'] == scanned_id].iloc[0]

    st.success("✅ Présence enregistrée")

    st.markdown(f"""
    **🎓 Étudiant**
    - ID : `{scanned_id}`
    - Sexe : `{student['sex']}`
    - Âge : `{student['age']}`
    - Note finale : `{student['G3']}`
    """)

    # Historique des présences (simulation)
    if "presence_log" not in st.session_state:
        st.session_state.presence_log = []

    if st.button("📥 Enregistrer la présence"):
        st.session_state.presence_log.append({
            "ID": scanned_id,
            "Sexe": student['sex'],
            "Age": student['age'],
            "G3": student['G3']
        })

    if st.session_state.presence_log:
        st.subheader("📋 Historique des présences")
        st.dataframe(pd.DataFrame(st.session_state.presence_log))


# ===============================
# PAGE 7 : UPLOAD DOCUMENTS
# ===============================
elif page == "📤 Upload Documents":
    st.title("📤 Upload des documents scannés")

    st.info("Importer des fichiers scannés (présence, justificatifs, etc.)")

    uploaded_file = st.file_uploader(
        "Choisir un fichier",
        type=["pdf", "png", "jpg", "jpeg"]
    )

    if uploaded_file is not None:
        st.success("✅ Fichier importé avec succès")

        st.write("📄 Informations du fichier")
        st.write(f"Nom : {uploaded_file.name}")
        st.write(f"Taille : {uploaded_file.size / 1024:.2f} KB")

        if uploaded_file.type.startswith("image"):
            st.image(uploaded_file, caption="Aperçu du document")
        else:
            st.write("📎 Document PDF prêt à être archivé")
# ===============================
# PAGE 8 : AJOUTER ÉTUDIANT
# ===============================
elif page == "➕ Ajouter Étudiant":
    st.title("➕ Ajouter un nouvel étudiant")

    st.info("Les informations seront ajoutées au dataset officiel")

    with st.form("add_student_form"):
        col1, col2, col3 = st.columns(3)

        with col1:
            sex = st.selectbox("Sexe", ["M", "F"])
            age = st.number_input("Âge", min_value=15, max_value=22, value=18)

        with col2:
            studytime = st.number_input("Temps d'étude", 1, 4, 2)
            absences = st.number_input("Absences", 0, 100, 0)

        with col3:
            G1 = st.number_input("Note G1", 0, 20, 10)
            G2 = st.number_input("Note G2", 0, 20, 10)
            G3 = st.number_input("Note finale G3", 0, 20, 10)

        submit = st.form_submit_button("💾 Enregistrer étudiant")

    if submit:
        new_student = {
            "school": "GP",
            "sex": sex,
            "age": age,
            "studytime": studytime,
            "failures": 0,
            "absences": absences,
            "G1": G1,
            "G2": G2,
            "G3": G3
        }

        # Ajouter au DataFrame
        df = pd.concat([df, pd.DataFrame([new_student])], ignore_index=True)

        # Sauvegarde dans le CSV
        df.to_csv(
            r'C:\Users\hp\Desktop\student_perf\student-mat.csv',
            sep=";",
            index=False
        )

        st.success("✅ Étudiant ajouté avec succès")
        st.balloons()

        st.subheader("📋 Étudiant ajouté")
        st.dataframe(pd.DataFrame([new_student]))
