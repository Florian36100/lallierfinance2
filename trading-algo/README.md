# Algorithme de Trading Crypto - Daily Range Breakout

Algorithme de trading automatique pour les crypto-monnaies basé sur une stratégie de **breakout du range des bougies daily**.

## Description de la Stratégie

La stratégie **Daily Range Breakout** identifie le range (plage) d'une bougie journalière et prend une position lorsque le prix casse ce range:

- **Signal d'ACHAT (LONG)** : Quand le prix de clôture casse au-dessus du high de la bougie précédente
- **Signal de VENTE (SHORT)** : Quand le prix de clôture casse en dessous du low de la bougie précédente

### Principe de Fonctionnement

1. **Identification du Range** : Pour chaque bougie, on identifie le high et le low
2. **Détection de Cassure** : On surveille si le prix de clôture de la bougie suivante casse le range
3. **Confirmation** : On attend une confirmation (le prix reste de l'autre côté du range)
4. **Gestion du Risque** : Application de stop-loss et take-profit automatiques

### Gestion du Risque (Stop-Loss Dynamique)

La stratégie utilise une **règle de stop-loss intelligente** basée sur le cours d'ouverture de la bougie:

- **Pour un trade LONG (bougie verte)** :
  - Entry : Prix de clôture qui casse le high précédent
  - Stop-loss : **Cours d'ouverture** de la bougie qui génère le signal
  - ❌ Si le prix casse **en dessous** de l'open → Trade clôturé

- **Pour un trade SHORT (bougie rouge)** :
  - Entry : Prix de clôture qui casse le low précédent
  - Stop-loss : **Cours d'ouverture** de la bougie qui génère le signal
  - ❌ Si le prix casse **au-dessus** de l'open → Trade clôturé

**Exemple** :
```
Bougie du jour: Open=30,000 | High=30,800 | Low=30,200 | Close=30,700
Bougie précédente: High=30,500

→ Close (30,700) > Prev High (30,500) ✅ Signal LONG
→ Entry = 30,700
→ Stop-Loss = 30,000 (cours d'ouverture)
→ Si le prix descend sous 30,000 → Position fermée
```

Cette approche protège contre les faux breakouts et limite les pertes.

### Avantages de cette Stratégie

- ✅ Simple et facile à comprendre
- ✅ Fonctionne bien dans les marchés tendanciels
- ✅ Signaux clairs et objectifs
- ✅ Gestion du risque intégrée

## Installation

### 1. Cloner le projet

```bash
cd trading-algo
```

### 2. Créer un environnement virtuel

```bash
python -m venv venv
source venv/bin/activate  # Sur macOS/Linux
# ou
venv\Scripts\activate  # Sur Windows
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configuration

Copier le fichier `.env.example` vers `.env` et configurer vos paramètres:

```bash
cp .env.example .env
```

Éditer le fichier `.env`:

```env
# Exchange Configuration
EXCHANGE=binance
API_KEY=votre_cle_api  # Optionnel pour le backtest
API_SECRET=votre_secret_api  # Optionnel pour le backtest

# Trading Configuration
SYMBOL=BTC/USDT
TIMEFRAME=1d
INITIAL_CAPITAL=10000

# Risk Management
MAX_POSITION_SIZE=0.1
STOP_LOSS_PERCENT=2.0
TAKE_PROFIT_PERCENT=5.0
```

## Utilisation

### Lancer le Backtest

Pour tester la stratégie sur des données historiques:

```bash
python main.py
```

Le script va:
1. Télécharger les données historiques depuis Binance
2. Appliquer la stratégie de Daily Range Breakout
3. Exécuter le backtest
4. Afficher les résultats et graphiques

### Résultats du Backtest

Après l'exécution, vous verrez:

- **Métriques de performance** : Retour total, win rate, profit factor, etc.
- **Courbe d'équité** : Graphique montrant l'évolution du capital
- **Signaux de trading** : Graphique avec les points d'entrée/sortie
- **Liste des trades** : Détails de chaque trade exécuté

Les fichiers générés:
- `data/equity_curve.png` - Courbe d'équité
- `data/price_signals.png` - Prix avec signaux
- `data/trades.csv` - Liste de tous les trades
- `data/BTC_USDT_1d.csv` - Données historiques

## Structure du Projet

```
trading-algo/
│
├── config.py                 # Configuration globale
├── main.py                   # Script principal
├── requirements.txt          # Dépendances Python
├── .env.example             # Exemple de configuration
│
├── strategies/              # Stratégies de trading
│   ├── __init__.py
│   ├── base_strategy.py     # Classe de base
│   └── daily_range_breakout.py  # Stratégie Daily Range Breakout
│
├── backtesting/            # Moteur de backtesting
│   ├── __init__.py
│   └── backtest.py         # Classe Backtest
│
├── indicators/             # Indicateurs techniques
│   ├── __init__.py
│   └── indicators.py       # RSI, MACD, Bollinger, etc.
│
├── utils/                  # Utilitaires
│   ├── __init__.py
│   └── data_fetcher.py    # Téléchargement de données
│
└── data/                   # Données et résultats
    ├── *.csv              # Données historiques
    └── *.png              # Graphiques
```

## Paramètres de la Stratégie

### Dans `strategies/daily_range_breakout.py`

```python
strategy = DailyRangeBreakout(
    lookback_period=1,        # Nombre de bougies à regarder en arrière
    use_confirmation=True,     # Attendre confirmation de la cassure
    min_range_pct=0.5,        # Range minimum en % (0.5%)
    use_volume_filter=False   # Utiliser un filtre de volume
)
```

### Dans `config.py`

- `INITIAL_CAPITAL` : Capital de départ
- `STOP_LOSS_PERCENT` : Stop-loss en %
- `TAKE_PROFIT_PERCENT` : Take-profit en %
- `BACKTEST_START_DATE` : Date de début du backtest
- `BACKTEST_END_DATE` : Date de fin du backtest

## Personnalisation

### Modifier la Stratégie

Vous pouvez créer votre propre stratégie en héritant de `BaseStrategy`:

```python
from strategies.base_strategy import BaseStrategy

class MaStrategiePersonnalisee(BaseStrategy):
    def __init__(self):
        super().__init__(name="Ma Stratégie")

    def generate_signals(self, df):
        # Votre logique ici
        df['signal'] = 0
        # ...
        return df
```

### Ajouter des Indicateurs

Les indicateurs techniques sont dans `indicators/indicators.py`. Vous pouvez en ajouter:

```python
@staticmethod
def calculate_stochastic(df, period=14):
    # Votre code ici
    pass
```

## Tests et Optimisation

### Tester sur Différentes Périodes

Modifier dans `config.py`:

```python
BACKTEST_START_DATE = '2022-01-01'
BACKTEST_END_DATE = '2023-12-31'
```

### Tester Différents Symboles

```python
SYMBOL = 'ETH/USDT'  # Ethereum
SYMBOL = 'BNB/USDT'  # Binance Coin
```

### Optimiser les Paramètres

Vous pouvez créer un script d'optimisation pour tester différentes combinaisons de paramètres:

```python
for sl in [1.0, 2.0, 3.0]:
    for tp in [3.0, 5.0, 7.0]:
        # Exécuter backtest avec ces paramètres
        # Comparer les résultats
```

## Métriques de Performance

Le backtest calcule automatiquement:

- **Total Return** : Retour total en $ et %
- **Win Rate** : Pourcentage de trades gagnants
- **Profit Factor** : Ratio profits/pertes
- **Max Drawdown** : Perte maximale depuis le pic
- **Sharpe Ratio** : Ratio de Sharpe (rendement ajusté au risque)
- **Average Win/Loss** : Gains et pertes moyens par trade

## Avertissements

⚠️ **IMPORTANT** :
- Cet algorithme est fourni à des fins éducatives
- Le trading de crypto-monnaies comporte des risques importants
- Les performances passées ne garantissent pas les résultats futurs
- Testez toujours sur un compte démo avant d'utiliser de l'argent réel
- Ne tradez que l'argent que vous pouvez vous permettre de perdre

## Prochaines Étapes

Pour aller plus loin:

1. **Trading en temps réel** : Connecter l'algorithme à l'API Binance pour trader en live
2. **Notifications** : Ajouter des alertes par email/Telegram pour les signaux
3. **Machine Learning** : Utiliser ML pour optimiser les paramètres
4. **Multi-timeframe** : Combiner plusieurs périodes pour plus de précision
5. **Paper Trading** : Tester en simulation avant le trading réel

## Support

Pour toute question ou suggestion:
- Créer une issue sur GitHub
- Consulter la documentation de ccxt: https://docs.ccxt.com/
- Documentation TA: https://technical-analysis-library-in-python.readthedocs.io/

## Licence

Ce projet est fourni "tel quel" sans garantie d'aucune sorte.

---

**Bon trading ! 📈**
