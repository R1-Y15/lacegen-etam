# 🚀 LaceGen ETAM - Instructions de lancement

## ✅ Lancement ultra-simple (RECOMMANDÉ)

Un seul script lance **tout** (backend + frontend) :

```bash
cd /Users/erwanyahiaoui/lacegen-etam
./start.sh
```

Puis va sur : **http://localhost:3000/generator**

Pour arrêter : `Ctrl + C` dans le terminal

---

## 📝 Paramètres optimisés par défaut (RAPIDE)

Pour **éviter que ça prenne des heures**, j'ai optimisé :

- **Taille** : 512x512px (au lieu de 2048x2048)
- **Steps** : 10 (au lieu de 50)
- **Mode rapide** : post-processing minimal
- **Nombre d'images** : 1 par défaut

⚠️ **Temps estimé** : ~2-5 minutes par image sur CPU (au lieu de 30min+)

---

## ⚙️ Pour changer les paramètres

Tu peux créer un fichier `.env` à la racine du projet :

```env
# Modèle
LACEGEN_MODEL_PATH=stabilityai/stable-diffusion-xl-base-1.0
LACEGEN_DEVICE=cpu              # ou "cuda" si tu as un GPU NVIDIA

# Paramètres rapides (déjà optimisés)
LACEGEN_DEFAULT_WIDTH=512       # 256-1024
LACEGEN_DEFAULT_HEIGHT=512      # 256-1024
LACEGEN_DEFAULT_STEPS=10        # 5-50 (plus = plus lent)
LACEGEN_FAST_MODE=true          # "true" = rapide, "false" = qualité max

# Dossiers
LACEGEN_OUTPUTS_DIR=./outputs
LACEGEN_MOODBOARD_DIR=./uploads/moodboard
```

---

## 🔧 Lancement manuel (si besoin)

### Backend seulement :
```bash
cd /Users/erwanyahiaoui/lacegen-etam
source venv/bin/activate
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend seulement :
```bash
cd /Users/erwanyahiaoui/lacegen-etam/lace-motif/lace-motif-generator
NEXT_PUBLIC_API_URL="http://localhost:8000" npm run dev
```

---

## 🎯 Interface

- **Accueil** : http://localhost:3000
- **Générateur** : http://localhost:3000/generator
- **Backend API** : http://localhost:8000
- **Health check** : http://localhost:8000/health

---

## ⚡ Pour aller encore plus vite

1. **Réduire les steps** : Dans l'interface, mets **5-10 steps** max
2. **1 seule image** : Ne génère qu'1 image à la fois
3. **Taille 512px** : Garde 512x512 (déjà le défaut)
4. **Mode rapide activé** : Déjà activé par défaut (`LACEGEN_FAST_MODE=true`)

---

## 📊 Comparaison avant/après

| Paramètre | Avant | Après (optimisé) |
|-----------|-------|------------------|
| Taille    | 2048x2048 | **512x512** |
| Steps     | 50 | **10** |
| Temps CPU | ~30-60min | **~2-5min** |
| Mode      | Full quality | **Fast mode** |

---

## ❓ Problèmes ?

- **Backend ne démarre pas** : Vérifie que le port 8000 est libre
- **Frontend ne démarre pas** : Vérifie que le port 3000 est libre
- **Trop lent** : Réduis steps à 5-10, taille à 512, 1 seule image
- **Erreur modèle** : Le modèle se télécharge automatiquement au premier lancement (~7GB)
