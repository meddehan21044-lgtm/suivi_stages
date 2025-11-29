from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

app.config['SECRET_KEY'] = 'secretkey123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///stages.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Crée le dossier uploads s'il n'existe pas
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)

# --- Table Stage ---
class Stage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100))
    prenom = db.Column(db.String(100))
    filiere = db.Column(db.String(100))
    id_etudiant = db.Column(db.String(50))
    entreprise = db.Column(db.String(100))
    adresse = db.Column(db.String(200))
    poste = db.Column(db.String(100))
    titre_stage = db.Column(db.String(200))
    tuteur = db.Column(db.String(100))
    debut = db.Column(db.String(20))
    fin = db.Column(db.String(20))
    statut = db.Column(db.String(20), default='En attente')
    photo = db.Column(db.String(200))
    rapport = db.Column(db.String(200))

# --- Créer la base de données ---
with app.app_context():
    db.create_all()

# --- Route étudiant ---
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Récupération des données du formulaire
        nom = request.form.get('nom')
        prenom = request.form.get('prenom')
        filiere = request.form.get('filiere')
        id_etudiant = request.form.get('id_etudiant')
        entreprise = request.form.get('entreprise')
        adresse = request.form.get('adresse')
        poste = request.form.get('poste')
        titre_stage = request.form.get('titre_stage')
        tuteur = request.form.get('tuteur')
        debut = request.form.get('debut')
        fin = request.form.get('fin')

        # Upload photo
        photo_file = request.files.get('photo')
        photo_filename = None
        if photo_file and photo_file.filename != '':
            photo_filename = photo_file.filename
            photo_file.save(os.path.join(app.config['UPLOAD_FOLDER'], photo_filename))

        # Upload rapport PDF
        rapport_file = request.files.get('rapport')
        rapport_filename = None
        if rapport_file and rapport_file.filename != '':
            rapport_filename = rapport_file.filename
            rapport_file.save(os.path.join(app.config['UPLOAD_FOLDER'], rapport_filename))

        # Ajouter à la base
        stage = Stage(
            nom=nom,
            prenom=prenom,
            filiere=filiere,
            id_etudiant=id_etudiant,
            entreprise=entreprise,
            adresse=adresse,
            poste=poste,
            titre_stage=titre_stage,
            tuteur=tuteur,
            debut=debut,
            fin=fin,
            photo=photo_filename,
            rapport=rapport_filename
        )
        db.session.add(stage)
        db.session.commit()

        flash("Stage soumis avec succès !", "success")
        return redirect(url_for('index'))

    return render_template('index.html')

# --- Route admin ---
@app.route('/admin')
def admin():
    stages = Stage.query.all()
    return render_template('admin.html', stages=stages)

# --- Route pour mettre à jour le statut ---
@app.route('/update_status/<int:stage_id>/<status>')
def update_status(stage_id, status):
    stage = Stage.query.get_or_404(stage_id)
    stage.statut = status
    db.session.commit()
    return redirect('/admin')

# --- Lancer Flask ---
if __name__ == '__main__':
    app.run(debug=True)
