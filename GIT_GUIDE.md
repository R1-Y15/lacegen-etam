# 📦 Guide Git - Partage du projet avec ton pote

## ✅ Étape 1 : Préparer le repo Git (FAIT ✅)

Le repo Git est déjà initialisé et le `.gitignore` est configuré.

---

## 🚀 Étape 2 : Ajouter et commiter les fichiers

Dans ton terminal (toujours dans `/Users/erwanyahiaoui/lacegen-etam`) :

```bash
# Ajouter tous les fichiers (sauf ceux dans .gitignore)
git add .

# Faire un commit
git commit -m "Initial commit: LaceGen ETAM avec optimisations rapides"
```

---

## 🌐 Étape 3 : Créer un repo sur GitHub

1. **Va sur GitHub** : https://github.com
2. **Clique sur le "+" en haut à droite** → "New repository"
3. **Nom du repo** : `lacegen-etam` (ou un autre nom)
4. **Visibilité** : Public ou Private (à toi de choisir)
5. **⚠️ NE COCHE PAS** "Initialize with README" (le repo existe déjà)
6. **Clique sur "Create repository"**

GitHub va te donner une URL du style : `https://github.com/TON_USERNAME/lacegen-etam.git`

---

## 📤 Étape 4 : Push sur GitHub

Dans ton terminal, remplace `TON_USERNAME` par ton vrai username GitHub :

```bash
# Ajouter le remote GitHub
git remote add origin https://github.com/TON_USERNAME/lacegen-etam.git

# Push le code
git branch -M main
git push -u origin main
```

Tu devras entrer ton **username GitHub** et un **token d'accès** (pas ton mot de passe).

> **Pour créer un token GitHub** : GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new token → coche "repo" → Generate

---

## 👥 Étape 5 : Ton pote récupère le projet

Ton pote fait simplement :

```bash
git clone https://github.com/TON_USERNAME/lacegen-etam.git
cd lacegen-etam
```

Puis il suit les instructions dans `LANCEMENT.md` :

```bash
./start.sh
```

---

## 📝 Commandes rapides (résumé)

```bash
# 1. Ajouter les fichiers
git add .

# 2. Commiter
git commit -m "Initial commit: LaceGen ETAM optimisé"

# 3. Ajouter le remote (remplace TON_USERNAME)
git remote add origin https://github.com/TON_USERNAME/lacegen-etam.git

# 4. Push
git branch -M main
git push -u origin main
```

---

## ⚠️ Important

Les fichiers suivants sont **AUTOMATIQUEMENT exclus** (pas besoin de les envoyer) :
- `venv/` (environnement Python - recréé)
- `node_modules/` (dépendances Next.js - recréées)
- `outputs/` (images générées)
- `uploads/` (images moodboard)
- Modèles SDXL (téléchargés automatiquement)

Ton pote devra juste :
1. Cloner le repo
2. Lancer `./start.sh` (qui installe tout automatiquement)

---

## 🔄 Si tu modifies le code plus tard

```bash
git add .
git commit -m "Description de ce que tu as changé"
git push
```

Ton pote récupère avec :
```bash
git pull
```

