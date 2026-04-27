import pandas as pd
import numpy as np
from .base_strategy import BaseStrategy


class DailyRangeBreakout(BaseStrategy):
    """
    Stratégie de breakout basée sur le range des bougies daily

    Cette stratégie identifie le range (high-low) d'une bougie journalière
    et prend une position lorsque le prix de clôture casse ce range:
    - Signal d'ACHAT (LONG) : quand le prix casse au-dessus du high de la bougie précédente
    - Signal de VENTE (SHORT) : quand le prix casse en dessous du low de la bougie précédente

    Gestion du Risque:
    - Pour un trade LONG (bougie verte): Stop-loss placé au cours d'ouverture de la bougie
      → Si le prix casse en dessous de l'open, le trade est clôturé
    - Pour un trade SHORT (bougie rouge): Stop-loss placé au cours d'ouverture de la bougie
      → Si le prix casse au-dessus de l'open, le trade est clôturé
    """

    def __init__(self,
                 lookback_period=1,
                 use_confirmation=True,
                 min_range_pct=0.5,
                 use_volume_filter=False):
        """
        Initialize Daily Range Breakout Strategy

        Args:
            lookback_period: Nombre de bougies à regarder en arrière (default: 1)
            use_confirmation: Attendre une confirmation de la cassure (default: True)
            min_range_pct: Range minimum en % pour considérer le signal valide (default: 0.5%)
            use_volume_filter: Utiliser un filtre de volume pour confirmer (default: False)
        """
        super().__init__(name="Daily Range Breakout")
        self.lookback_period = lookback_period
        self.use_confirmation = use_confirmation
        self.min_range_pct = min_range_pct
        self.use_volume_filter = use_volume_filter

    def calculate_range(self, df):
        """
        Calcule le range (high - low) de chaque bougie

        Args:
            df: DataFrame avec les données OHLCV

        Returns:
            DataFrame avec colonnes supplémentaires pour le range
        """
        df_copy = df.copy()

        # Range absolu
        df_copy['range'] = df_copy['high'] - df_copy['low']

        # Range en pourcentage du prix
        df_copy['range_pct'] = (df_copy['range'] / df_copy['close']) * 100

        # High et Low de la bougie précédente
        df_copy['prev_high'] = df_copy['high'].shift(self.lookback_period)
        df_copy['prev_low'] = df_copy['low'].shift(self.lookback_period)
        df_copy['prev_close'] = df_copy['close'].shift(self.lookback_period)
        df_copy['prev_range_pct'] = df_copy['range_pct'].shift(self.lookback_period)

        return df_copy

    def detect_breakout(self, df):
        """
        Détecte les cassures du range daily

        Args:
            df: DataFrame avec les données et le range calculé

        Returns:
            DataFrame avec signaux de breakout
        """
        df_copy = df.copy()

        # Initialiser les colonnes de signaux
        df_copy['breakout_type'] = 0  # 1 = bullish, -1 = bearish
        df_copy['breakout_confirmed'] = False

        for i in range(self.lookback_period, len(df_copy)):
            current = df_copy.iloc[i]
            prev = df_copy.iloc[i - self.lookback_period]

            # Vérifier que le range minimum est respecté
            if current['prev_range_pct'] < self.min_range_pct:
                continue

            # BULLISH BREAKOUT: Close actuel > High précédent
            if current['close'] > current['prev_high']:
                df_copy.loc[df_copy.index[i], 'breakout_type'] = 1

                # Confirmation optionnelle: le prix doit rester au-dessus du high
                if self.use_confirmation:
                    if current['low'] > current['prev_high']:
                        df_copy.loc[df_copy.index[i], 'breakout_confirmed'] = True
                else:
                    df_copy.loc[df_copy.index[i], 'breakout_confirmed'] = True

            # BEARISH BREAKOUT: Close actuel < Low précédent
            elif current['close'] < current['prev_low']:
                df_copy.loc[df_copy.index[i], 'breakout_type'] = -1

                # Confirmation optionnelle: le prix doit rester en dessous du low
                if self.use_confirmation:
                    if current['high'] < current['prev_low']:
                        df_copy.loc[df_copy.index[i], 'breakout_confirmed'] = True
                else:
                    df_copy.loc[df_copy.index[i], 'breakout_confirmed'] = True

        return df_copy

    def apply_volume_filter(self, df):
        """
        Filtre les signaux avec un critère de volume

        Args:
            df: DataFrame avec les signaux

        Returns:
            DataFrame avec signaux filtrés
        """
        if not self.use_volume_filter or 'volume' not in df.columns:
            return df

        df_copy = df.copy()

        # Volume moyen sur 20 périodes
        df_copy['avg_volume'] = df_copy['volume'].rolling(window=20).mean()

        # Le volume actuel doit être > volume moyen pour valider le signal
        df_copy['volume_confirmed'] = df_copy['volume'] > df_copy['avg_volume']

        # Invalider les signaux sans confirmation de volume
        df_copy.loc[~df_copy['volume_confirmed'], 'breakout_confirmed'] = False

        return df_copy

    def generate_signals(self, df):
        """
        Génère les signaux de trading basés sur les breakouts

        Args:
            df: DataFrame avec les données OHLCV

        Returns:
            DataFrame avec colonne 'signal' (1 = buy, -1 = sell, 0 = hold)
        """
        # Calculer le range
        df_signals = self.calculate_range(df)

        # Détecter les breakouts
        df_signals = self.detect_breakout(df_signals)

        # Appliquer le filtre de volume si activé
        if self.use_volume_filter:
            df_signals = self.apply_volume_filter(df_signals)

        # Générer les signaux finaux
        df_signals['signal'] = 0

        # Signal d'achat: breakout haussier confirmé
        bullish_breakout = (df_signals['breakout_type'] == 1) & (df_signals['breakout_confirmed'])
        df_signals.loc[bullish_breakout, 'signal'] = 1

        # Signal de vente: breakout baissier confirmé
        bearish_breakout = (df_signals['breakout_type'] == -1) & (df_signals['breakout_confirmed'])
        df_signals.loc[bearish_breakout, 'signal'] = -1

        # Sauvegarder les signaux
        self.signals = df_signals

        return df_signals

    def get_entry_price(self, row, signal_type):
        """
        Détermine le prix d'entrée pour le trade

        Args:
            row: Ligne du DataFrame avec le signal
            signal_type: 1 pour long, -1 pour short

        Returns:
            Prix d'entrée suggéré
        """
        if signal_type == 1:  # Long
            # Entrer au prix de clôture ou au break du high
            return row['close']
        elif signal_type == -1:  # Short
            # Entrer au prix de clôture ou au break du low
            return row['close']
        return None

    def get_stop_loss(self, row, signal_type):
        """
        Détermine le stop-loss pour le trade basé sur le cours d'ouverture

        Règle de gestion du risque:
        - Si la bougie est VERTE (close > open) → Signal LONG → Stop-loss = cours d'ouverture
        - Si la bougie est ROUGE (close < open) → Signal SHORT → Stop-loss = cours d'ouverture
        - Si le prix casse le cours d'ouverture dans le sens opposé, le trade est clôturé

        Args:
            row: Ligne du DataFrame avec le signal
            signal_type: 1 pour long, -1 pour short

        Returns:
            Prix de stop-loss suggéré (cours d'ouverture de la bougie)
        """
        if signal_type == 1:  # Long (bougie verte)
            # Stop-loss = cours d'ouverture de la bougie qui génère le signal
            # Si le prix casse en dessous de l'open, on ferme le trade
            return row['open']
        elif signal_type == -1:  # Short (bougie rouge)
            # Stop-loss = cours d'ouverture de la bougie qui génère le signal
            # Si le prix casse au-dessus de l'open, on ferme le trade
            return row['open']
        return None

    def get_take_profit(self, row, signal_type, risk_reward_ratio=2.0):
        """
        Détermine le take-profit pour le trade

        Args:
            row: Ligne du DataFrame avec le signal
            signal_type: 1 pour long, -1 pour short
            risk_reward_ratio: Ratio risque/récompense (default: 2.0)

        Returns:
            Prix de take-profit suggéré
        """
        entry_price = self.get_entry_price(row, signal_type)
        stop_loss = self.get_stop_loss(row, signal_type)

        if entry_price is None or stop_loss is None:
            return None

        risk = abs(entry_price - stop_loss)
        reward = risk * risk_reward_ratio

        if signal_type == 1:  # Long
            return entry_price + reward
        elif signal_type == -1:  # Short
            return entry_price - reward

        return None

    def get_trading_summary(self):
        """
        Retourne un résumé des signaux générés

        Returns:
            Dictionnaire avec les statistiques des signaux
        """
        if self.signals.empty:
            return {"error": "No signals generated yet"}

        total_signals = len(self.signals[self.signals['signal'] != 0])
        buy_signals = len(self.signals[self.signals['signal'] == 1])
        sell_signals = len(self.signals[self.signals['signal'] == -1])

        return {
            "strategy": self.name,
            "total_signals": total_signals,
            "buy_signals": buy_signals,
            "sell_signals": sell_signals,
            "parameters": {
                "lookback_period": self.lookback_period,
                "use_confirmation": self.use_confirmation,
                "min_range_pct": self.min_range_pct,
                "use_volume_filter": self.use_volume_filter
            }
        }
