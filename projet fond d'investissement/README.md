# Lallier Invest - Site Web Fond d'Investissement

Site web professionnel pour un fond d'investissement spécialisé dans la **gestion passive** pour particuliers.

## Description

Lallier Invest est un fond d'investissement qui propose une approche simple et efficace de l'investissement grâce à la gestion passive (investissement indiciel via ETF).

### Caractéristiques principales

- 💼 **Gestion Passive** : Investissement dans des fonds indiciels (ETF) pour répliquer les performances des marchés
- 📊 **Frais Réduits** : Seulement 0.5% de frais annuels vs 2-3% pour la gestion active
- 🌍 **Diversification** : Exposition à plus de 5000 entreprises dans 40 pays
- 📈 **Performance** : Rendement moyen de 8.2% par an
- 💰 **Accessible** : Investissement minimum de seulement 100€

## Structure du Site

Le site comprend les sections suivantes :

1. **Hero Section** : Présentation attractive avec statistiques clés
2. **Gestion Passive** : Explication du concept et comparaison avec la gestion active
3. **Avantages** : Les 6 avantages principaux de Lallier Invest
4. **Services** : 3 portefeuilles adaptés à différents profils de risque
5. **Performance** : Historique de performance sur 5 ans
6. **Contact** : Formulaire de demande d'évaluation gratuite

## Portefeuilles Proposés

### 1. Portefeuille Prudent (0.4% / an)
- 30% Actions / 70% Obligations
- Risque faible
- Rendement cible: 4-6% par an

### 2. Portefeuille Équilibré (0.5% / an) ⭐ Recommandé
- 60% Actions / 40% Obligations
- Risque modéré
- Rendement cible: 6-8% par an

### 3. Portefeuille Dynamique (0.6% / an)
- 90% Actions / 10% Obligations
- Risque élevé
- Rendement cible: 8-12% par an

## Technologies Utilisées

- HTML5
- CSS3 (Grid, Flexbox, Animations)
- JavaScript (Vanilla)
- jQuery 3.6.0

## Installation et Utilisation

### Option 1: Ouvrir directement
```bash
cd "projet fond d'investissement"
open index.html  # macOS
# ou
start index.html  # Windows
```

### Option 2: Serveur local
```bash
cd "projet fond d'investissement"
python -m http.server 8000
# Puis ouvrir: http://localhost:8000
```

## Structure des Fichiers

```
projet fond d'investissement/
│
├── index.html              # Page principale
├── README.md              # Ce fichier
│
├── styles/
│   ├── main.css          # Styles principaux
│   └── navigation.css    # Styles de navigation
│
├── js/
│   ├── jquery-3.6.0.min.js  # jQuery
│   ├── burger.js            # Menu burger responsive
│   └── animations.js        # Animations au scroll
│
└── images/                # Dossier pour les images
```

## Fonctionnalités

### Design
- ✅ Design moderne et professionnel
- ✅ Palette de couleurs financière (bleu marine, vert, blanc)
- ✅ Animations fluides au scroll
- ✅ Hover effects sur les cartes
- ✅ Responsive design (mobile, tablette, desktop)

### Navigation
- ✅ Menu sticky qui reste visible au scroll
- ✅ Menu burger responsive pour mobile
- ✅ Smooth scroll vers les sections
- ✅ Effet de transition sur les liens

### Interactions
- ✅ Formulaire de contact interactif
- ✅ Animations de compteurs sur les statistiques
- ✅ Effet parallax sur le hero
- ✅ Cards avec effet de lift au hover

### Responsive
- ✅ Desktop (1200px+)
- ✅ Tablette (768px - 1200px)
- ✅ Mobile (< 768px)

## Personnalisation

### Couleurs
Les couleurs principales sont définies dans `styles/main.css` :
```css
:root {
  --primary-blue: #1e3a5f;
  --secondary-blue: #2c5282;
  --accent-green: #38a169;
  --light-gray: #f7fafc;
  --dark-gray: #2d3748;
}
```

### Contenus
- Modifier les textes directement dans `index.html`
- Ajuster les statistiques dans la section hero
- Personnaliser les prix des portefeuilles
- Adapter les performances historiques

### Images
Placez vos images dans le dossier `images/` et mettez à jour les références dans le HTML.

## À Faire (Améliorations Futures)

- [ ] Ajouter un graphique interactif pour la performance
- [ ] Intégrer un calculateur de rendement
- [ ] Ajouter des témoignages clients
- [ ] Créer une FAQ
- [ ] Connecter le formulaire à un backend
- [ ] Ajouter Google Analytics
- [ ] Optimiser les images
- [ ] Ajouter des animations plus complexes

## Mentions Légales

Ce site est un template. Avant de l'utiliser en production :

1. ⚠️ Obtenir l'agrément AMF (Autorité des Marchés Financiers)
2. ⚠️ Ajouter les mentions légales complètes
3. ⚠️ Mettre en place une politique RGPD
4. ⚠️ Sécuriser le formulaire de contact
5. ⚠️ Vérifier la conformité avec la réglementation financière

## Contact

Pour toute question sur ce template, contactez-nous.

---

**© 2024 Lallier Invest - Site Template**
