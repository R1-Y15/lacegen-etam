# 🚀 Guide d'Optimisation des Performances

## Optimisations Appliquées

### ✅ Réductions de Performance
1. **Résolution réduite** : 1024x1024 au lieu de 2048x2048 (4x plus rapide)
2. **Steps réduits** : 30 au lieu de 50 (40% plus rapide)
3. **Optimisations mémoire** : VAE slicing activé
4. **Attention optimisée** : XFormers si disponible, sinon attention slicing

### ⚡ Améliorations de Vitesse
- **Génération 3-4x plus rapide** avec les nouveaux paramètres par défaut
- **Utilisation mémoire réduite** grâce aux optimisations
- **Modèle chargé une seule fois** et réutilisé (lazy loading)

## Installation de XFormers (Optionnel mais Recommandé)

XFormers peut améliorer les performances de 20-30% supplémentaires :

```bash
# Activer l'environnement virtuel
source venv/bin/activate

# Installer xformers (compatible avec PyTorch 2.1.0)
pip install xformers==0.0.22.post7
```

Note: XFormers sera automatiquement détecté et utilisé si disponible.

## Paramètres Configurables

Vous pouvez maintenant ajuster les paramètres via l'API :

```json
{
  "theme": "Rose",
  "num_inference_steps": 30,  // 20-50, plus élevé = meilleure qualité mais plus lent
  "width": 1024,              // 512-2048, plus grand = plus lent et plus de mémoire
  "height": 1024,             // 512-2048
  "seed": 12345               // Optionnel, pour reproduire un résultat
}
```

### Recommandations
- **Rapide (qualité correcte)** : 1024x1024, 25-30 steps
- **Équilibré** : 1024x1024, 30-35 steps (par défaut)
- **Haute qualité** : 1024x1024, 40-50 steps
- **Ultra qualité** : 2048x2048, 50 steps (TRÈS LENT, nécessite beaucoup de VRAM)

## Résolution des Problèmes de Performance

### Si l'application lag toujours trop :

1. **Réduire encore plus la résolution** :
   - Modifier les valeurs par défaut dans `backend/main.py` : `width: int = 512, height: int = 512`

2. **Réduire les steps** :
   - Modifier dans `backend/main.py` : `num_inference_steps: int = 20`

3. **Vérifier la mémoire GPU** :
   ```bash
   nvidia-smi  # Pour voir l'utilisation GPU
   ```

4. **Forcer CPU offload** (plus lent mais utilise moins de VRAM) :
   - Décommenter dans `backend/generator.py` ligne ~60 :
   ```python
   self.pipeline.enable_model_cpu_offload()
   ```

### Si vous avez des erreurs "Out of Memory" :

1. Réduire la résolution à 512x512
2. Activer CPU offload (décommenter la ligne mentionnée ci-dessus)
3. Utiliser moins de steps (20-25)

## Temps de Génération Estimés

| Résolution | Steps | GPU (RTX 3060) | CPU |
|-----------|-------|----------------|-----|
| 512x512   | 20    | ~10-15s        | ~2-3min |
| 1024x1024 | 30    | ~20-30s        | ~5-10min |
| 2048x2048 | 50    | ~60-120s       | ~20-30min |

*Ces temps sont approximatifs et dépendent de votre matériel*

## Optimisations Futures Possibles

1. **Quantisation INT8** : Réduire la précision du modèle (risque de qualité)
2. **ONNX Runtime** : Conversion pour accélération CPU
3. **TensorRT** : Optimisation NVIDIA (complexe à configurer)
4. **Model pruning** : Réduire la taille du modèle

---

**Note** : Les optimisations actuelles offrent un bon équilibre entre vitesse et qualité. Pour un usage professionnel intensif, envisagez un GPU plus puissant (RTX 3090/4090 ou A100).

