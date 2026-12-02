import os
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Dossier où seront enregistrées les pièces d'identité scannées
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # Taille max : 5 Mo

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def accueil():
    return render_template('index.html')

@app.route('/verifier-acces', methods=['POST'])
def verifier_acces():
    nom = request.form.get('nom', '').strip()
    presentation = request.form.get('presentation', '').strip()
    email = request.form.get('email', '').strip()
    filiere = request.form.get('filiere', '').strip()
    matricule = request.form.get('matricule', '').strip().upper()
    fichier = request.files.get('piece_identite')

    if not all([nom, presentation, email, filiere, matricule]) or not fichier:
        return jsonify({'succes': False, 'message': "Tous les champs et la pièce d'identité sont obligatoires."}), 400

    if fichier.filename == '' or not allowed_file(fichier.filename):
        return jsonify({'succes': False, 'message': 'Format invalide (PNG, JPG, WEBP ou PDF uniquement).'}), 400

    extension = fichier.filename.rsplit('.', 1)[1].lower()
    nom_fichier = secure_filename(f"{matricule}_ID.{extension}")
    chemin_sauvegarde = os.path.join(app.config['UPLOAD_FOLDER'], nom_fichier)
    fichier.save(chemin_sauvegarde)

    return jsonify({
        'succes': True,
        'etudiant': {
            'nom': nom,
            'presentation': presentation,
            'email': email,
            'filiere': filiere,
            'matricule': matricule,
            'fichier': nom_fichier
        }
    })

if __name__ == '__main__':
    app.run(debug=True)